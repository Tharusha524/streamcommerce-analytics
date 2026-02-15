"""
Data Quality Validation Utility
Utility to ensure data integrity using Great Expectations patterns
"""
import pandas as pd
import logging
import os
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("QualityChecks")

class DataValidator:
    """Validate data against expected schemas and business rules"""
    
    def __init__(self):
        self.validation_results = []
        
    def validate_transactions(self, df: pd.DataFrame):
        """Perform quality checks on transaction data"""
        logger.info(f"Validating {len(df)} transactions...")
        
        checks = []
        
        # 1. Null value check
        null_count = df['transaction_id'].isnull().sum()
        checks.append({
            "check": "No Null Transaction IDs",
            "passed": null_count == 0,
            "details": f"Found {null_count} null IDs"
        })
        
        # 2. Value range check
        negative_prices = (df['unit_price'] < 0).sum()
        checks.append({
            "check": "Positive Unit Prices",
            "passed": negative_prices == 0,
            "details": f"Found {negative_prices} negative prices"
        })
        
        # 3. Data type check
        is_numeric = pd.api.types.is_numeric_dtype(df['total_amount'])
        checks.append({
            "check": "Total Amount is Numeric",
            "passed": is_numeric,
            "details": "Column type: " + str(df['total_amount'].dtype)
        })
        
        # 4. Consistency check
        mismatched_totals = (abs(df['total_amount'] - (df['unit_price'] * df['quantity'])) > 0.01).sum()
        checks.append({
            "check": "Total Amount Calculation Consistency",
            "passed": mismatched_totals == 0,
            "details": f"Found {mismatched_totals} calculation mismatches"
        })
        
        self.validation_results.extend(checks)
        return checks
    
    def get_summary_report(self):
        """Generate a summary of all validation results"""
        passed = sum(1 for c in self.validation_results if c["passed"])
        total = len(self.validation_results)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_checks": total,
            "passed": passed,
            "failed": total - passed,
            "success_rate": f"{(passed/total)*100:.2f}%" if total > 0 else "0%"
        }

if __name__ == "__main__":
    # Example usage
    validator = DataValidator()
    
    # Mock data
    data = {
        'transaction_id': ['TX1', 'TX2', None],
        'unit_price': [10.0, -5.0, 20.0],
        'quantity': [2, 1, 3],
        'total_amount': [20.0, -5.0, 60.0]
    }
    df = pd.DataFrame(data)
    
    results = validator.validate_transactions(df)
    for r in results:
        status = "✅" if r["passed"] else "❌"
        print(f"{status} {r['check']}: {r['details']}")
    
    print("\nSummary Report:")
    print(validator.get_summary_report())
