"""
Spark Structured Streaming Job for Real-Time Transaction Processing
"""
import os
import logging
from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, current_timestamp, to_timestamp, window, count, sum, avg, countDistinct, lit
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType, BooleanType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TransactionStreamProcessor")

class TransactionStreamProcessor:
    """Process transaction streams with Spark Structured Streaming"""
    
    def __init__(self, app_name: str = "TransactionStreamProcessor"):
        """Initialize Spark session"""
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.jars.packages", 
                   "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0,"
                   "org.postgresql:postgresql:42.6.0") \
            .getOrCreate()
        
        self.spark.sparkContext.setLogLevel("WARN")
        logger.info("Spark session initialized")
    
    def define_transaction_schema(self) -> StructType:
        """Define schema for transaction data"""
        return StructType([
            StructField("transaction_id", StringType(), False),
            StructField("user_id", StringType(), False),
            StructField("product_id", StringType(), False),
            StructField("product_name", StringType(), True),
            StructField("category", StringType(), True),
            StructField("quantity", IntegerType(), False),
            StructField("unit_price", DoubleType(), False),
            StructField("total_amount", DoubleType(), False),
            StructField("payment_method", StringType(), True),
            StructField("status", StringType(), True),
            StructField("country", StringType(), True),
            StructField("created_at", StringType(), False),
            StructField("is_fraud", BooleanType(), True)
        ])
    
    def read_kafka_stream(self, topic: str, bootstrap_servers: str = "kafka:9092"):
        """Read stream from Kafka topic"""
        df = self.spark \
            .readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", bootstrap_servers) \
            .option("subscribe", topic) \
            .option("startingOffsets", "latest") \
            .load()
        
        logger.info(f"Reading from Kafka topic: {topic}")
        return df
    
    def process_transactions(self, df):
        """Process transaction stream"""
        schema = self.define_transaction_schema()
        
        # Parse JSON
        transactions = df.select(
            from_json(col("value").cast("string"), schema).alias("data")
        ).select("data.*")
        
        # Add processing timestamp
        transactions = transactions.withColumn(
            "processing_time", 
            current_timestamp()
        )
        
        # Convert created_at to timestamp
        transactions = transactions.withColumn(
            "created_at_ts",
            to_timestamp(col("created_at"))
        )
        
        return transactions
    
    def compute_realtime_metrics(self, transactions):
        """Compute real-time aggregations"""
        # Aggregate by 1-minute windows
        metrics = transactions \
            .withWatermark("created_at_ts", "1 minute") \
            .groupBy(
                window(col("created_at_ts"), "1 minute"),
                col("category")
            ) \
            .agg(
                count("*").alias("transaction_count"),
                sum("total_amount").alias("total_revenue"),
                avg("total_amount").alias("avg_order_value"),
                countDistinct("user_id").alias("unique_customers")
            )
        
        return metrics
    
    def detect_fraud(self, transactions):
        """Simple fraud detection rules for real-time alerting"""
        from pyspark.sql.functions import expr, when
        fraud_transactions = transactions.filter(
            (col("total_amount") > 1000) |  # High value anomaly
            (col("is_fraud") == True)       # Flagged by ingestion engine
        ).select(
            expr("uuid()").alias("alert_id"),
            col("transaction_id"),
            col("user_id"),
            when(col("total_amount") > 2000, "CRITICAL").otherwise("HIGH").alias("severity"),
            lit(0.85).alias("risk_score").cast("decimal(5,2)"),
            lit("Anomalous activity detected").alias("rule"),
            col("created_at_ts").alias("created_at")
        )
        
        return fraud_transactions
    
    def write_to_postgres(self, df, table_name: str, mode: str = "append", checkpoint: str = "/tmp/checkpoint"):
        """Write micro-batch to PostgreSQL"""
        jdbc_url = "jdbc:postgresql://postgres:5432/ecommerce_analytics"
        connection_properties = {
            "user": "dataengineer",
            "password": "secure_password_123",
            "driver": "org.postgresql.Driver"
        }
        
        query = df.writeStream \
            .foreachBatch(
                lambda batch_df, batch_id: batch_df.write.jdbc(
                    url=jdbc_url,
                    table=table_name,
                    mode=mode,
                    properties=connection_properties
                )
            ) \
            .option("checkpointLocation", os.path.join(checkpoint, table_name.replace(".", "_"))) \
            .outputMode("append") \
            .start()
        
        logger.info(f"Writing stream to PostgreSQL table: {table_name}")
        return query
    
    def write_to_console(self, df, output_mode: str = "append"):
        """Write stream to console for debugging"""
        query = df.writeStream \
            .outputMode(output_mode) \
            .format("console") \
            .option("truncate", "false") \
            .start()
        
        return query
    
    def run_pipeline(self):
        """Run the complete streaming pipeline"""
        logger.info("Starting transaction streaming pipeline")
        
        # Read from Kafka
        raw_stream = self.read_kafka_stream("transactions")
        
        # Process transactions
        transactions = self.process_transactions(raw_stream)
        
        # 1. Write raw transactions to PostgreSQL (Match init.sql columns)
        transactions_to_save = transactions.select(
            "transaction_id", "user_id", "product_id", "product_name", 
            "category", "quantity", "unit_price", "total_amount", 
            "payment_method", "status", "country",
            col("created_at_ts").alias("created_at")
        )
        
        raw_query = self.write_to_postgres(
            transactions_to_save, 
            "raw.transactions",
            checkpoint="/tmp/checkpoint_raw"
        )
        
        # 2. Detect and Write Fraud Alerts
        fraud_alerts = self.detect_fraud(transactions)
        fraud_query = self.write_to_postgres(
            fraud_alerts,
            "raw.fraud_alerts",
            checkpoint="/tmp/checkpoint_fraud"
        )
        
        # Wait for termination
        logger.info("Pipeline running. Monitoring 'transactions' topic...")
        self.spark.streams.awaitAnyTermination()

if __name__ == "__main__":
    processor = TransactionStreamProcessor()
    processor.run_pipeline()
