# 🌬️ Airflow on Windows: Setup Guide

Since you are on Windows, Apache Airflow requires a bit of extra setup to run correctly. 

### Step 1: Install Airflow
Run this in your terminal:
```bash
pip install "apache-airflow[celery]==2.7.2" --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.7.2/constraints-3.11.txt"
```

### Step 2: Initialize Airflow (Standalone Mode)
Airflow usually requires a database and a webserver. For local development on Windows, use the **Standalone** command:
```bash
# Set the AIRFLOW_HOME to your project directory
$env:AIRFLOW_HOME = "e:\streamcommerce-analytics"

# Initialize Airflow
airflow standalone
```

### Step 3: Access the UI
1. Once it starts, it will give you a **username** (admin) and a **password** in the terminal.
2. Go to: **http://localhost:8080**
3. Login and look for the DAG named: `streamcommerce_batch_analytics`.

### Step 4: Turn it On
- Toggle the "Active" switch on the DAG.
- You can manually trigger it to see the graph run!

---
> [!WARNING]
> **Windows Limitation**: If Airflow gives errors about the `resource` or `pwd` modules, it is because Airflow is designed for Linux. In that case, I recommend running it inside **WSL (Windows Subsystem for Linux)**.
