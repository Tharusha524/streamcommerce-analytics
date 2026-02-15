"""
E-Commerce Data Generator
Generates realistic e-commerce data using Faker
"""
import random
import uuid
from datetime import datetime, timedelta
from typing import Dict, List
import json

from faker import Faker

fake = Faker()

# Product catalog
PRODUCT_CATALOG = [
    {"id": f"PROD{str(i).zfill(4)}", "name": fake.catch_phrase(), "category": random.choice([
        "Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Toys"
    ]), "price": round(random.uniform(10, 500), 2)} 
    for i in range(1, 101)
]

CATEGORIES = list(set([p["category"] for p in PRODUCT_CATALOG]))

class EcommerceDataGenerator:
    """Generate realistic e-commerce data"""
    
    def __init__(self, seed: int = 42):
        """Initialize generator with seed for reproducibility"""
        Faker.seed(seed)
        random.seed(seed)
        self.fake = Faker()
        self.users = self._generate_users(1000)
        
    def _generate_users(self, count: int) -> List[Dict]:
        """Generate user profiles"""
        users = []
        for i in range(count):
            users.append({
                "user_id": f"USER{str(i).zfill(5)}",
                "name": self.fake.name(),
                "email": self.fake.email(),
                "join_date": self.fake.date_between(start_date='-2y', end_date='today').isoformat(),
                "segment": random.choice(["VIP", "Regular", "New", "At-Risk"])
            })
        return users
    
    def generate_transaction(self) -> Dict:
        """Generate a single transaction"""
        user = random.choice(self.users)
        product = random.choice(PRODUCT_CATALOG)
        quantity = random.randint(1, 5)
        
        # Simulate fraud (1% of transactions)
        is_fraud = random.random() < 0.01
        
        transaction = {
            "transaction_id": str(uuid.uuid4()),
            "user_id": user["user_id"],
            "product_id": product["id"],
            "product_name": product["name"],
            "category": product["category"],
            "quantity": quantity,
            "unit_price": product["price"],
            "total_amount": round(product["price"] * quantity, 2),
            "payment_method": random.choice(["Credit Card", "Debit Card", "PayPal", "Bank Transfer"]),
            "status": "suspicious" if is_fraud else random.choice(["completed", "completed", "completed", "pending"]),
            "country": self.fake.country(),
            "created_at": datetime.now().isoformat(),
            "is_fraud": is_fraud
        }
        
        return transaction
    
    def generate_clickstream_event(self) -> Dict:
        """Generate clickstream event"""
        user = random.choice(self.users)
        product = random.choice(PRODUCT_CATALOG)
        
        event_types = ["page_view", "product_view", "add_to_cart", "remove_from_cart", "checkout_start"]
        
        event = {
            "event_id": str(uuid.uuid4()),
            "user_id": user["user_id"],
            "session_id": str(uuid.uuid4()),
            "event_type": random.choice(event_types),
            "page_url": f"/product/{product['id']}",
            "product_id": product["id"],
            "timestamp": datetime.now().isoformat(),
            "device_type": random.choice(["mobile", "desktop", "tablet"]),
            "browser": random.choice(["Chrome", "Firefox", "Safari", "Edge"])
        }
        
        return event
    
    def generate_inventory_update(self) -> Dict:
        """Generate inventory update"""
        product = random.choice(PRODUCT_CATALOG)
        
        inventory = {
            "product_id": product["id"],
            "product_name": product["name"],
            "category": product["category"],
            "current_stock": random.randint(0, 1000),
            "reorder_level": random.randint(50, 200),
            "unit_cost": round(product["price"] * 0.6, 2),
            "last_updated": datetime.now().isoformat()
        }
        
        return inventory
    
    def generate_fraud_alert(self, transaction: Dict) -> Dict:
        """Generate fraud alert for suspicious transaction"""
        rules = [
            "Unusually high transaction amount",
            "Multiple transactions in short time",
            "Transaction from suspicious location",
            "Payment method mismatch",
            "Unusual purchase pattern"
        ]
        
        risk_score = round(random.uniform(0.7, 0.99), 2)
        severity = "CRITICAL" if risk_score > 0.9 else "HIGH"
        
        alert = {
            "alert_id": str(uuid.uuid4()),
            "transaction_id": transaction["transaction_id"],
            "user_id": transaction["user_id"],
            "severity": severity,
            "risk_score": risk_score,
            "rule": random.choice(rules),
            "created_at": datetime.now().isoformat()
        }
        
        return alert
