"""
StreamCommerce Analytics — Airflow DAG
======================================
Orchestrates the batch processing jobs.
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Ensure the 'src' directory is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.batch_processor import (
    aggregate_daily_sales,
    update_product_performance,
    segment_customers,
    update_geographic_sales,
    update_payment_analytics,
    run_demand_forecast,
    run_funnel_analysis
)

default_args = {
    'owner': 'streamcommerce',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'streamcommerce_batch_analytics',
    default_args=default_args,
    description='End-to-end batch processing pipeline',
    schedule_interval=timedelta(hours=1),
    catchup=False,
    tags=['analytics', 'ecommerce'],
) as dag:

    t1 = PythonOperator(
        task_id='aggregate_sales',
        python_callable=aggregate_daily_sales,
    )

    t2 = PythonOperator(
        task_id='product_performance',
        python_callable=update_product_performance,
    )

    t3 = PythonOperator(
        task_id='customer_segmentation',
        python_callable=segment_customers,
    )

    t4 = PythonOperator(
        task_id='geographic_sales',
        python_callable=update_geographic_sales,
    )

    t5 = PythonOperator(
        task_id='payment_analytics',
        python_callable=update_payment_analytics,
    )

    t6 = PythonOperator(
        task_id='demand_forecasting',
        python_callable=run_demand_forecast,
    )

    t7 = PythonOperator(
        task_id='conversion_funnel',
        python_callable=run_funnel_analysis,
    )

    # Dependency Graph: Sales must run before forecasting and funnel
    t1 >> [t2, t3, t4, t5] >> t6 >> t7
