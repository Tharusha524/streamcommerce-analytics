"""
Customer Churn Prediction Model
Uses Scikit-Learn to predict which customers are likely to stop buying.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import joblib
import logging
import os
from datetime import datetime
from sqlalchemy import create_engine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ChurnPredictor")

class ChurnPredictor:
    """Enterprise-grade ML model for churn prediction"""
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.feature_columns = [
            'recency_days', 'frequency', 'monetary_total', 
            'monetary_avg', 'monetary_std', 'avg_days_between_purchases'
        ]
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer features from raw transaction history"""
        today = datetime.now()
        
        features = df.groupby('user_id').agg({
            'created_at': lambda x: (today - pd.to_datetime(x).max()).days,
            'transaction_id': 'count',
            'total_amount': ['sum', 'mean', 'std']
        }).reset_index()
        
        features.columns = ['user_id', 'recency_days', 'frequency', 
                           'monetary_total', 'monetary_avg', 'monetary_std']
        
        features['monetary_std'].fillna(0, inplace=True)
        features['avg_days_between_purchases'] = features['recency_days'] / features['frequency']
        
        # Define churn target (1 if no purchase in > 30 days, else 0)
        # In production, this would be based on historical snapshots
        features['churned'] = (features['recency_days'] > 30).astype(int)
        
        return features
    
    def train(self, df: pd.DataFrame):
        """Train and evaluate the model"""
        logger.info("Engineering features for training...")
        features_df = self.prepare_features(df)
        
        X = features_df[self.feature_columns]
        y = features_df['churned']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        logger.info(f"Training RandomForest on {len(X_train)} samples...")
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        logger.info(f"Training Complete. ROC-AUC: {roc_auc_score(y_test, self.model.predict_proba(X_test)[:, 1]):.4f}")
        return self.model
    
    def save_model(self, path: str = 'data/models/churn_model.pkl'):
        """Persist model for inference"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.model, path)
        logger.info(f"Model saved to {path}")

if __name__ == "__main__":
    # Example training run using the DB connection
    DB_URL = os.getenv("DATABASE_URL", "postgresql://dataengineer:secure_password_123@localhost:5432/ecommerce_analytics")
    engine = create_engine(DB_URL)
    
    try:
        query = "SELECT * FROM raw.transactions WHERE status = 'completed'"
        df = pd.read_sql(query, engine)
        
        if not df.empty:
            predictor = ChurnPredictor()
            predictor.train(df)
            predictor.save_model()
        else:
            logger.warning("No data found for training.")
    except Exception as e:
        logger.error(f"Failed to run training: {e}")
