"""
Command-line tool to analyze failed payments and create recovery cases.

Usage:
    python -m app.ml.analyze
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.database.database import SessionLocal, init_db
from app.ml.model_utils import ModelManager
from app.services.recovery_analysis_service import RecoveryAnalysisService


def analyze_revenue():
    """Analyze failed payments and display recovery opportunity summary."""
    # Ensure stdout handles unicode/emojis gracefully
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    print("\n" + "=" * 60)
    print("REVIVE REVENUE RECOVERY ANALYSIS")
    print("=" * 60)

    # 1. Check if model exists
    if not ModelManager.model_exists():
        print("\n❌ Error: ML model not trained.")
        print("Please run 'python -m app.ml.train' first before analyzing revenue.")
        sys.exit(1)

    print("\n🤖 Loading ML model...")
    info = ModelManager.get_model_info()
    print(f"✓ Model: {info.get('model')} (v{info.get('version')})")
    print(f"✓ Accuracy: {info.get('accuracy', 0)*100:.2f}%, F1-Score: {info.get('f1_score', 0):.4f}")

    # 2. Database session
    init_db()
    db = SessionLocal()

    try:
        # 3. Analyze failed payments & create/update recovery cases
        print("\n🔍 Analyzing failed payments...")
        summary = RecoveryAnalysisService.analyze_failed_payments(db)

        print(f"\n✓ Analysis Complete!")
        print(f"  Payments Analyzed:       {summary['payments_analyzed']:,}")
        print(f"  Recovery Cases Created:  {summary['recovery_cases_created']:,}")

        # 4. Fetch overall revenue summary from database
        rev_summary = RecoveryAnalysisService.get_revenue_summary(db)

        print("\n" + "=" * 60)
        print("REVENUE & RISK SUMMARY")
        print("=" * 60)
        print(f"\n  Total Cases Active:      {rev_summary['number_of_cases']:,}")
        print(f"  Total Revenue at Risk:   ₹{rev_summary['total_revenue_at_risk']:,.2f}")
        print(f"  Expected Recovery Value: ₹{rev_summary['expected_recovery']:,.2f}")

        if rev_summary['total_revenue_at_risk'] > 0:
            recovery_pct = (rev_summary['expected_recovery'] / rev_summary['total_revenue_at_risk']) * 100
            print(f"  Recovery Rate Expectation: {recovery_pct:.1f}%")

        print("\nBreakdown by Risk Level:")
        cases_by_risk = rev_summary.get('cases_by_risk', {})
        print(f"  HIGH Risk Cases:   {cases_by_risk.get('HIGH', 0):5d}  | Expected Revenue: ₹{rev_summary['high_risk_revenue']:,.2f}")
        print(f"  MEDIUM Risk Cases: {cases_by_risk.get('MEDIUM', 0):5d}  | Expected Revenue: ₹{rev_summary['medium_risk_revenue']:,.2f}")
        print(f"  LOW Risk Cases:    {cases_by_risk.get('LOW', 0):5d}  | Expected Revenue: ₹{rev_summary['low_risk_revenue']:,.2f}")

        print("\n" + "=" * 60)
        print("✅ REVENUE ANALYSIS COMPLETE")
        print("=" * 60 + "\n")

    finally:
        db.close()


if __name__ == "__main__":
    analyze_revenue()
