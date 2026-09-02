"""
Model evaluation utilities.
Calculates metrics and generates evaluation reports.
"""

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)
from typing import Dict, Any, Tuple


class ModelEvaluator:
    """Evaluates model performance."""
    
    @staticmethod
    def calculate_metrics(y_true, y_pred, y_pred_proba=None) -> Dict[str, float]:
        """
        Calculate evaluation metrics.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_pred_proba: Predicted probabilities (optional, for ROC-AUC)
            
        Returns:
            Dictionary with metrics
        """
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, zero_division=0),
            'recall': recall_score(y_true, y_pred, zero_division=0),
            'f1_score': f1_score(y_true, y_pred, zero_division=0),
        }
        
        # ROC-AUC (for binary classification)
        if y_pred_proba is not None:
            try:
                metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba[:, 1])
            except:
                metrics['roc_auc'] = 0.0
        
        return metrics
    
    @staticmethod
    def get_confusion_matrix(y_true, y_pred) -> Dict[str, Any]:
        """
        Get confusion matrix.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            
        Returns:
            Dictionary with confusion matrix
        """
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        
        return {
            'true_negatives': int(tn),
            'false_positives': int(fp),
            'false_negatives': int(fn),
            'true_positives': int(tp),
        }
    
    @staticmethod
    def print_evaluation_report(
        y_true,
        y_pred,
        y_pred_proba=None,
        test_size: int = 0,
        train_size: int = 0
    ) -> None:
        """
        Print detailed evaluation report.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_pred_proba: Predicted probabilities
            test_size: Number of test records
            train_size: Number of training records
        """
        metrics = ModelEvaluator.calculate_metrics(y_true, y_pred, y_pred_proba)
        cm = ModelEvaluator.get_confusion_matrix(y_true, y_pred)
        
        print("\n" + "="*60)
        print("MODEL EVALUATION REPORT")
        print("="*60)
        
        print(f"\nDataset:")
        print(f"  Training records: {train_size:,}")
        print(f"  Test records: {test_size:,}")
        
        print(f"\nMetrics:")
        print(f"  Accuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
        print(f"  Precision: {metrics['precision']:.4f} ({metrics['precision']*100:.2f}%)")
        print(f"  Recall:    {metrics['recall']:.4f} ({metrics['recall']*100:.2f}%)")
        print(f"  F1 Score:  {metrics['f1_score']:.4f}")
        print(f"  ROC-AUC:   {metrics.get('roc_auc', 0):.4f}")
        
        print(f"\nConfusion Matrix:")
        print(f"                    Actual")
        print(f"                 0          1")
        print(f"Predicted 0  {cm['true_negatives']:6d}    {cm['false_negatives']:6d}")
        print(f"Predicted 1  {cm['false_positives']:6d}    {cm['true_positives']:6d}")
        
        print("\n" + "="*60)
        
        return metrics
