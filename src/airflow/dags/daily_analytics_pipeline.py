"""
Airflow DAG for Daily Analytics Processing
Runs batch analytics jobs on historical data stored in Postgres.
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
import logging

# Configure logging
logger = logging.getLogger("AirflowCommercePipeline")

default_args = {
    'owner': 'dataengineer',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'daily_analytics_pipeline',
    default_args=default_args,
    description='Daily batch analytics processing for Enterprise Commerce',
    schedule_interval='@daily',
    catchup=False,
    tags=['enterprise', 'analytics', 'batch'],
)

def compute_daily_sales(**context):
    """Compute daily sales metrics from raw transactions"""
    execution_date = context['ds']
    logger.info(f"Computing daily sales for {execution_date}")
    pg_hook = PostgresHook(postgres_conn_id='postgres_default')
    
    query = f"""
    INSERT INTO analytics.daily_sales (date, total_transactions, total_revenue, avg_order_value, unique_customers)
    SELECT 
        DATE(created_at) as date,
        COUNT(*) as total_transactions,
        SUM(total_amount) as total_revenue,
        AVG(total_amount) as avg_order_value,
        COUNT(DISTINCT user_id) as unique_customers
    FROM raw.transactions
    WHERE DATE(created_at) = '{execution_date}'
    GROUP BY DATE(created_at)
    ON CONFLICT (date) DO UPDATE SET
        total_transactions = EXCLUDED.total_transactions,
        total_revenue = EXCLUDED.total_revenue,
        avg_order_value = EXCLUDED.avg_order_value,
        unique_customers = EXCLUDED.unique_customers;
    """
    pg_hook.run(query)

def compute_product_performance(**context):
    """Compute product performance metrics"""
    execution_date = context['ds']
    pg_hook = PostgresHook(postgres_conn_id='postgres_default')
    
    query = f"""
    INSERT INTO analytics.product_performance (product_id, date, total_sales, revenue)
    SELECT 
        product_id,
        DATE(created_at) as date,
        SUM(quantity) as total_sales,
        SUM(total_amount) as revenue
    FROM raw.transactions
    WHERE DATE(created_at) = '{execution_date}'
    GROUP BY product_id, DATE(created_at)
    ON CONFLICT (product_id, date) DO UPDATE SET
        total_sales = EXCLUDED.total_sales,
        revenue = EXCLUDED.revenue;
    """
    pg_hook.run(query)

def segment_customers(**context):
    """Segment customers based on RFM (Recency, Frequency, Monetary) behavior"""
    pg_hook = PostgresHook(postgres_conn_id='postgres_default')
    
    query = """
    INSERT INTO analytics.customer_segments (user_id, segment, total_purchases, total_spent, avg_order_value, last_purchase_date)
    SELECT 
        user_id,
        CASE 
            WHEN total_spent > 1000 AND total_purchases > 10 THEN 'VIP'
            WHEN total_spent > 500 AND total_purchases > 5 THEN 'Regular'
            WHEN total_purchases <= 2 THEN 'New'
            ELSE 'At-Risk'
        END as segment,
        total_purchases,
        total_spent,
        avg_order_value,
        last_purchase_date
    FROM (
        SELECT 
            user_id,
            COUNT(*) as total_purchases,
            SUM(total_amount) as total_spent,
            AVG(total_amount) as avg_order_value,
            MAX(created_at) as last_purchase_date
        FROM raw.transactions
        WHERE status = 'completed'
        GROUP BY user_id
    ) customer_stats
    ON CONFLICT (user_id) DO UPDATE SET
        segment = EXCLUDED.segment,
        total_purchases = EXCLUDED.total_purchases,
        total_spent = EXCLUDED.total_spent,
        avg_order_value = EXCLUDED.avg_order_value,
        last_purchase_date = EXCLUDED.last_purchase_date;
    """
    pg_hook.run(query)

def refresh_analytics_views(**context):
    """Refresh materialized views for the dashboard"""
    pg_hook = PostgresHook(postgres_conn_id='postgres_default')
    pg_hook.run("REFRESH MATERIALIZED VIEW analytics.realtime_metrics;")

# Define tasks
t1 = PythonOperator(task_id='compute_daily_sales', python_callable=compute_daily_sales, dag=dag)
t2 = PythonOperator(task_id='product_performance', python_callable=compute_product_performance, dag=dag)
t3 = PythonOperator(task_id='segment_customers', python_callable=segment_customers, dag=dag)
t4 = PythonOperator(task_id='refresh_views', python_callable=refresh_analytics_views, dag=dag)

# Define dependency graph
[t1, t2] >> t3 >> t4
