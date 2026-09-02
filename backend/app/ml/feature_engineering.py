"""
Feature engineering pipeline for payment recovery prediction.
Transforms raw payment and customer data into ML features.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline


class FeatureEngineer:
    """
    Handles feature engineering for recovery prediction.
    Ensures no data leakage by using only information available at prediction time.
    """
    
    # Numeric features
    NUMERIC_FEATURES = [
        'amount',
        'retry_count',
        'days_overdue',
        'lifetime_value',
        'total_payments',
        'successful_payments',
        'previous_success_rate',
    ]
    
    # Categorical features
    CATEGORICAL_FEATURES = [
        'failure_reason',
        'payment_method',
        'customer_type',
    ]
    
    # All features (in order)
    ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    
    @staticmethod
    def create_derived_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Create derived features from base payment and customer data.
        
        Args:
            df: DataFrame with payment and customer data
            
        Returns:
            DataFrame with additional derived features
        """
        df = df.copy()
        
        # 1. Payment reliability features
        df['customer_payment_reliability'] = (
            df['successful_payments'] / df['total_payments'].replace(0, 1)
        ).clip(0, 1)
        
        # 2. High-value customer indicator
        df['is_high_value_customer'] = (df['lifetime_value'] > df['lifetime_value'].quantile(0.75)).astype(int)
        
        # 3. Amount relative to lifetime value
        df['amount_relative_to_ltv'] = (
            df['amount'] / (df['lifetime_value'].replace(0, 1))
        ).clip(0, 100)  # Cap at reasonable value
        
        # 4. Recent failure indicator
        df['is_recent_failure'] = (df['days_overdue'] <= 7).astype(int)
        
        # 5. Has previous success
        df['has_previous_success'] = (df['successful_payments'] > 0).astype(int)
        
        # 6. High retry count
        df['high_retry_count'] = (df['retry_count'] >= 2).astype(int)
        
        # 7. Amount bracket
        df['is_high_amount'] = (df['amount'] > df['amount'].quantile(0.75)).astype(int)
        
        return df
    
    @staticmethod
    def create_preprocessing_pipeline() -> ColumnTransformer:
        """
        Create sklearn preprocessing pipeline for features.
        Handles both numeric and categorical features.
        
        Returns:
            ColumnTransformer with preprocessing steps
        """
        # Numeric transformer (scale features)
        numeric_transformer = Pipeline(steps=[
            ('scaler', StandardScaler())
        ])
        
        # Categorical transformer (one-hot encode)
        categorical_transformer = Pipeline(steps=[
            ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
        ])
        
        # Combine transformers
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, FeatureEngineer.NUMERIC_FEATURES),
                ('cat', categorical_transformer, FeatureEngineer.CATEGORICAL_FEATURES)
            ]
        )
        
        return preprocessor
    
    @staticmethod
    def prepare_data_for_training(df: pd.DataFrame, target_col: str = 'recovered') -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare data for model training.
        
        Args:
            df: Raw DataFrame with payment and customer data
            target_col: Name of target column
            
        Returns:
            Tuple of (features DataFrame, target Series)
        """
        # Remove rows with missing target
        df_clean = df[df[target_col].notna()].copy()
        
        # Create derived features
        df_features = FeatureEngineer.create_derived_features(df_clean)
        
        # Select features and target
        X = df_features[FeatureEngineer.ALL_FEATURES]
        y = df_features[target_col]
        
        return X, y
    
    @staticmethod
    def get_feature_names_after_preprocessing(preprocessor) -> List[str]:
        """
        Get feature names after preprocessing (one-hot encoding, etc).
        
        Args:
            preprocessor: Fitted ColumnTransformer
            
        Returns:
            List of feature names
        """
        feature_names = []
        
        # Add numeric features
        feature_names.extend(FeatureEngineer.NUMERIC_FEATURES)
        
        # Add categorical features (one-hot encoded)
        cat_encoder = preprocessor.named_transformers_['cat']['onehot']
        cat_features = cat_encoder.get_feature_names_out(FeatureEngineer.CATEGORICAL_FEATURES)
        feature_names.extend(cat_features)
        
        return feature_names
