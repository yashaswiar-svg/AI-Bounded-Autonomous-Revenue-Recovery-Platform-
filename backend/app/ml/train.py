"""
Model training script for REVIVE AI.
Trains a Random Forest classifier to predict payment recovery.

Usage:
    python -m app.ml.train
"""

import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sqlalchemy.orm import Session

from app.database.database import SessionLocal, engine, init_db
from app.database.base import Base
from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.models.recovery_action import RecoveryAction
from app.models.audit_log import AuditLog
from app.models.promise_to_pay import PromiseToPay
from app.ml.feature_engineering import FeatureEngineer
from app.ml.evaluate import ModelEvaluator
from app.ml.model_utils import ModelManager, MODEL_VERSION


def load_training_data() -> pd.DataFrame:
    """
    Load payment and customer data from database.
    
    Returns:
        DataFrame with payment and customer features
    """
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        # Query payments with customer info
        query = db.query(
            Payment.id,
            Payment.payment_id,
            Payment.customer_id,
            Payment.amount,
            Payment.currency,
            Payment.payment_method,
            Payment.failure_reason,
            Payment.retry_count,
            Payment.days_overdue,
            Payment.status,
            Customer.lifetime_value,
            Customer.total_payments,
            Customer.successful_payments,
            Customer.previous_success_rate,
            Customer.customer_type,
            Customer.opted_out,
        ).join(Customer, Payment.customer_id == Customer.customer_id)
        
        data = []
        for row in query.all():
            data.append({
                'payment_id': row.payment_id,
                'customer_id': row.customer_id,
                'amount': row.amount,
                'payment_method': row.payment_method,
                'failure_reason': row.failure_reason,
                'retry_count': row.retry_count,
                'days_overdue': row.days_overdue,
                'status': row.status,
                'lifetime_value': row.lifetime_value,
                'total_payments': row.total_payments,
                'successful_payments': row.successful_payments,
                'previous_success_rate': row.previous_success_rate,
                'customer_type': row.customer_type,
                'opted_out': row.opted_out,
            })
        
        df = pd.DataFrame(data)
        return df
    
    finally:
        db.close()


def create_target_variable(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create synthetic recovery target variable based on realistic business logic.
    NOT randomly assigned - derived from features to avoid data leakage.
    
    Recovery likelihood factors:
    - High success rate customers -> more likely to recover
    - High-value amounts -> higher priority, more recovery efforts
    - Recent failures -> more likely to recover with retry
    - Network errors -> more likely to succeed with retry
    - Insufficient funds -> lower likelihood but possible with time
    - Card expired -> likely to recover if customer updates card
    
    Args:
        df: DataFrame with payment features
        
    Returns:
        DataFrame with 'recovered' target column
    """
    df = df.copy()
    
    # Filter to failed payments only (can't recover if already succeeded)
    df = df[df['status'] == 'FAILED'].copy()
    
    # Initialize recovered column
    df['recovered'] = 0
    
    # Probability depends on multiple factors
    recovery_prob = pd.Series(0.0, index=df.index)
    
    # Factor 1: Previous success rate (strong signal)
    # High success rate customers are likely to succeed again after retry
    recovery_prob += df['previous_success_rate'] * 0.35
    
    # Factor 2: Failure reason
    # Different failure reasons have different recovery potential
    reason_recovery = {
        'INSUFFICIENT_FUNDS': 0.45,      # Often temporary
        'CARD_EXPIRED': 0.60,            # Recoverable with card update
        'BANK_DECLINED': 0.35,           # Often requires investigation
        'NETWORK_ERROR': 0.75,           # Likely to succeed on retry
        'MANDATE_FAILURE': 0.50,         # Recoverable with mandate re-auth
        'CHECKOUT_ABANDONMENT': 0.55,    # Often accidental, customer willing
        'OTHER': 0.30,                   # Unknown issues
    }
    for reason, prob in reason_recovery.items():
        recovery_prob[df['failure_reason'] == reason] += prob * 0.30
    
    # Factor 3: Amount (high-value customers get more recovery efforts)
    high_value_amount = df['amount'] > df['amount'].quantile(0.75)
    recovery_prob[high_value_amount] += 0.15
    
    # Factor 4: Days overdue (recent failures more likely to recover)
    recent = df['days_overdue'] <= 7
    recovery_prob[recent] += 0.10
    
    # Factor 5: Retry count (some retry attempts succeed)
    recovery_prob += np.minimum(df['retry_count'] * 0.05, 0.15)
    
    # Factor 6: Lifetime value (loyal customers prioritized)
    high_ltv = df['lifetime_value'] > df['lifetime_value'].quantile(0.75)
    recovery_prob[high_ltv] += 0.10
    
    # Factor 7: Opted out customers less likely to recover
    recovery_prob[df['opted_out']] -= 0.30
    
    # Clip probabilities to [0, 1]
    recovery_prob = recovery_prob.clip(0, 1)
    
    # Stochastic assignment based on probability
    # Use seed for reproducibility
    np.random.seed(42)
    df['recovered'] = (np.random.random(len(df)) < recovery_prob).astype(int)
    
    return df


def validate_data(df: pd.DataFrame) -> bool:
    """
    Validate data quality before training.
    
    Args:
        df: DataFrame to validate
        
    Returns:
        True if validation passes
    """
    print("\n" + "="*60)
    print("DATA VALIDATION")
    print("="*60)
    
    print(f"\nRows: {len(df):,}")
    print(f"Missing values: {df.isnull().sum().sum()}")
    print(f"Duplicate payment_ids: {df['payment_id'].duplicated().sum()}")
    print(f"Invalid amounts: {(df['amount'] <= 0).sum()}")
    
    # Check target balance
    if 'recovered' in df.columns:
        target_counts = df['recovered'].value_counts()
        print(f"\nTarget balance:")
        print(f"  Not recovered (0): {target_counts.get(0, 0):,} ({target_counts.get(0, 0)/len(df)*100:.1f}%)")
        print(f"  Recovered (1): {target_counts.get(1, 0):,} ({target_counts.get(1, 0)/len(df)*100:.1f}%)")
    
    # Validation checks
    if df.isnull().sum().sum() > 0:
        print("\n⚠️  Warning: Missing values detected")
        return False
    
    if df['payment_id'].duplicated().sum() > 0:
        print("\n⚠️  Warning: Duplicate payment_ids detected")
        return False
    
    if (df['amount'] <= 0).sum() > 0:
        print("\n⚠️  Warning: Invalid amounts detected")
        return False
    
    print("\n✓ Data validation passed.")
    return True


def train_model():
    """Main training function."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    print("\n" + "="*60)
    print("REVIVE ML TRAINING")
    print("="*60)
    
    # Load data
    print("\n📊 Loading data from database...")
    df = load_training_data()
    print(f"✓ Loaded {len(df):,} payments")
    
    # Create target variable
    print("\n🎯 Creating recovery target variable...")
    df = create_target_variable(df)
    print(f"✓ Created 'recovered' target")
    
    # Validate data
    if not validate_data(df):
        print("\n❌ Data validation failed. Exiting.")
        return
    
    # Prepare features
    print("\n🔧 Preparing features...")
    X, y = FeatureEngineer.prepare_data_for_training(df)
    print(f"✓ Created {len(X.columns)} features from {len(FeatureEngineer.ALL_FEATURES)} base features")
    
    # Train/test split
    print("\n📋 Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )
    print(f"✓ Training: {len(X_train):,} records")
    print(f"✓ Testing: {len(X_test):,} records")
    
    # Create preprocessing pipeline
    print("\n🔨 Creating preprocessing pipeline...")
    preprocessor = FeatureEngineer.create_preprocessing_pipeline()
    print("✓ Preprocessing pipeline created")
    
    # Create model pipeline
    print("\n🤖 Training Random Forest model...")
    model_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('model', RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=10,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=-1,
            verbose=0
        ))
    ])
    
    # Train
    model_pipeline.fit(X_train, y_train)
    print("✓ Model training complete")
    
    # Evaluate
    print("\n📊 Evaluating model...")
    y_pred = model_pipeline.predict(X_test)
    y_pred_proba = model_pipeline.predict_proba(X_test)
    
    metrics = ModelEvaluator.print_evaluation_report(
        y_test, y_pred, y_pred_proba,
        test_size=len(X_test),
        train_size=len(X_train)
    )
    
    # Cross-validation
    print("\n📈 Running cross-validation (5-fold)...")
    cv_scores = cross_val_score(
        model_pipeline, X, y, cv=5, scoring='f1'
    )
    print(f"Cross-validation F1 scores: {cv_scores}")
    print(f"Mean CV F1: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    
    # Feature importance
    print("\n🔍 Feature importance:")
    model = model_pipeline.named_steps['model']
    preprocessor_fit = model_pipeline.named_steps['preprocessor']
    
    feature_names = FeatureEngineer.get_feature_names_after_preprocessing(preprocessor_fit)
    importances = model.feature_importances_
    
    # Get top 10
    top_indices = np.argsort(importances)[-10:][::-1]
    for idx in top_indices:
        print(f"  {feature_names[idx]:<35} {importances[idx]:.4f}")
    
    # Prepare metadata
    metadata = {
        'model_type': 'RandomForestClassifier',
        'training_date': datetime.now().isoformat(),
        'training_records': len(X_train),
        'test_records': len(X_test),
        'feature_names': feature_names,
        'target': 'recovered',
        'accuracy': float(metrics['accuracy']),
        'precision': float(metrics['precision']),
        'recall': float(metrics['recall']),
        'f1_score': float(metrics['f1_score']),
        'roc_auc': float(metrics.get('roc_auc', 0)),
        'cv_f1_mean': float(cv_scores.mean()),
        'cv_f1_std': float(cv_scores.std()),
    }
    
    # Save model
    print("\n💾 Saving model...")
    ModelManager.save_model(model_pipeline, preprocessor_fit, metadata)
    
    print("\n" + "="*60)
    print("✅ MODEL TRAINING COMPLETE")
    print("="*60 + "\n")


if __name__ == "__main__":
    train_model()
