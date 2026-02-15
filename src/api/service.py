"""
FastAPI Service for Serving Analytics & ML Predictions
"""
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
from sqlalchemy import create_engine
import os
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ApiService")

app = FastAPI(
    title="StreamCommerce Enterprise API",
    description="Serving real-time analytics and ML predictions",
    version="1.0.0"
)

# Database connection
DB_USER = os.getenv("POSTGRES_USER", "dataengineer")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "secure_password_123")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "ecommerce_analytics")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

# Models
class RealtimeMetric(BaseModel):
    hour: datetime
    transaction_count: int
    revenue: float
    avg_order_value: float
    unique_customers: int

class PredictionResponse(BaseModel):
    user_id: str
    churn_probability: float
    segment: Optional[str]
    last_updated: datetime

@app.get("/")
async def root():
    return {"message": "Welcome to StreamCommerce Enterprise API", "status": "online"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/metrics/realtime", response_model=List[RealtimeMetric])
async def get_realtime_metrics(limit: int = 24):
    """Fetch real-time metrics from the materialized view"""
    try:
        query = f"SELECT * FROM analytics.realtime_metrics LIMIT {limit}"
        df = pd.read_sql(query, engine)
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error fetching metrics: {e}")
        raise HTTPException(status_code=500, detail="Database error")

@app.get("/predictions/churn/{user_id}", response_model=PredictionResponse)
async def get_churn_prediction(user_id: str):
    """Fetch churn prediction for a specific user"""
    try:
        query = f"SELECT * FROM ml.customer_features WHERE user_id = '{user_id}'"
        df = pd.read_sql(query, engine)
        
        if df.empty:
            raise HTTPException(status_code=404, detail="User features not found")
            
        row = df.iloc[0]
        return {
            "user_id": row["user_id"],
            "churn_probability": row["churn_probability"],
            "segment": "Unknown", # Would join with segments table in prod
            "last_updated": row["updated_at"]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching prediction: {e}")
        raise HTTPException(status_code=500, detail="Database error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
