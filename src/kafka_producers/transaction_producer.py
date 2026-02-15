"""
Kafka Producer for E-Commerce Transactions
Streams transaction data to Kafka topic
"""
import json
import time
import os
import logging
from typing import Dict
from kafka import KafkaProducer
from kafka.errors import KafkaError
from datetime import datetime

import sys
# Add parent dir to path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from data_generators.ecommerce_data_generator import EcommerceDataGenerator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TransactionProducer:
    """Kafka producer for transaction events"""
    
    def __init__(self, bootstrap_servers: str = '127.0.0.1:9093', topic: str = 'transactions'):
        """Initialize Kafka producer"""
        self.topic = topic
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None,
            acks='all',
            retries=3,
            max_in_flight_requests_per_connection=1
        )
        self.data_generator = EcommerceDataGenerator()
        logger.info(f"Transaction producer initialized. Topic: {topic}")
    
    def send_transaction(self, transaction: Dict) -> None:
        """Send transaction to Kafka topic"""
        try:
            future = self.producer.send(
                self.topic,
                key=transaction['transaction_id'],
                value=transaction
            )
            
            # Block for 'synchronous' sends
            record_metadata = future.get(timeout=10)
            logger.info(
                f"Sent transaction {transaction['transaction_id']} to "
                f"partition {record_metadata.partition} at offset {record_metadata.offset}"
            )
            
            # If fraud detected, send to fraud alerts topic
            if transaction.get('is_fraud', False):
                fraud_alert = self.data_generator.generate_fraud_alert(transaction)
                self.send_fraud_alert(fraud_alert)
                
        except KafkaError as e:
            logger.error(f"Failed to send transaction: {e}")
    
    def send_fraud_alert(self, alert: Dict) -> None:
        """Send fraud alert to dedicated topic"""
        try:
            future = self.producer.send('fraud_alerts', value=alert)
            future.get(timeout=10)
            logger.warning(f"FRAUD ALERT: {alert['alert_id']} - Severity: {alert['severity']} - Score: {alert['risk_score']}")
        except KafkaError as e:
            logger.error(f"Failed to send fraud alert: {e}")
    
    def stream_transactions(self, transactions_per_second: int = 10, duration_seconds: int = None):
        """
        Stream transactions continuously
        
        Args:
            transactions_per_second: Rate of transaction generation
            duration_seconds: Duration to run (None for infinite)
        """
        logger.info(f"Starting transaction stream at {transactions_per_second} TPS")
        
        start_time = time.time()
        count = 0
        
        try:
            while True:
                # Generate and send transaction
                transaction = self.data_generator.generate_transaction()
                self.send_transaction(transaction)
                count += 1
                
                # Sleep to maintain desired rate
                time.sleep(1 / transactions_per_second)
                
                # Log stats every 100 transactions
                if count % 100 == 0:
                    elapsed = time.time() - start_time
                    actual_tps = count / elapsed
                    logger.info(f"Sent {count} transactions. Actual TPS: {actual_tps:.2f}")
                
                # Check duration
                if duration_seconds and (time.time() - start_time) >= duration_seconds:
                    break
                    
        except KeyboardInterrupt:
            logger.info("Stopping transaction stream...")
        finally:
            self.close()
    
    def close(self):
        """Close producer connection"""
        self.producer.flush()
        self.producer.close()
        logger.info("Transaction producer closed")


class ClickstreamProducer:
    """Kafka producer for clickstream events"""
    
    def __init__(self, bootstrap_servers: str = 'localhost:9093', topic: str = 'clickstream'):
        self.topic = topic
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            acks='all'
        )
        self.data_generator = EcommerceDataGenerator()
        logger.info(f"Clickstream producer initialized. Topic: {topic}")
    
    def stream_events(self, events_per_second: int = 50):
        """Stream clickstream events"""
        logger.info(f"Starting clickstream at {events_per_second} events/sec")
        
        count = 0
        try:
            while True:
                event = self.data_generator.generate_clickstream_event()
                self.producer.send(self.topic, value=event)
                count += 1
                
                if count % 500 == 0:
                    logger.info(f"Sent {count} clickstream events")
                
                time.sleep(1 / events_per_second)
                
        except KeyboardInterrupt:
            logger.info("Stopping clickstream...")
        finally:
            self.producer.close()


# Main execution
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='E-Commerce Data Producers')
    parser.add_argument('--type', choices=['transactions', 'clickstream', 'both'], 
                       default='transactions', help='Type of data to produce')
    parser.add_argument('--tps', type=int, default=10, 
                       help='Transactions per second')
    parser.add_argument('--broker', default='localhost:9093', 
                       help='Kafka broker address')
    
    args = parser.parse_args()
    
    if args.type == 'transactions' or args.type == 'both':
        producer = TransactionProducer(bootstrap_servers=args.broker)
        producer.stream_transactions(transactions_per_second=args.tps)
    
    if args.type == 'clickstream':
        producer = ClickstreamProducer(bootstrap_servers=args.broker)
        producer.stream_events(events_per_second=args.tps * 5)
