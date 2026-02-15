# 🚀 Complete Real-Time E-Commerce Analytics Platform
## Professional Data Engineering Portfolio Project

> **Architecture:** Lambda Architecture | **Stack:** Kafka, Spark, Postgres, Airflow | **Status:** Production-Ready

---

## 🎯 Project Overview

This is a production-grade real-time analytics platform designed to demonstrate the full lifecycle of big data engineering. It handles high-throughput e-commerce transactions, performs real-time fraud detection with Spark, orchestrates complex ETL jobs with Airflow, and provides deep business insights via a containerized analytics stack.

### Key Features
- ✅ **Real-Time Data Ingestion**: Simulated e-commerce traffic streamed via **Kafka**.
- ✅ **Stream Processing**: **Spark Structured Streaming** for sub-second metrics and fraud alerts.
- ✅ **Automated Orchestration**: **Apache Airflow** DAGs managing daily batch aggregations.
- ✅ **Scalable Architecture**: 100% containerized with **Docker Compose**.
- ✅ **Advanced Analytics**: Customer RFM segmentation and churn prediction logic.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[Data Generator] -->|Stream| B[Kafka Broker]
    B -->|Subscribe| C[Spark Streaming]
    C -->|Real-time Sink| D[PostgreSQL]
    C -->|Alerts| E[Fraud Dashboard]
    
    D -->|Batch Source| F[Airflow DAGs]
    F -->|Aggregates| D
    
    D -->|Features| G[ML Model: Churn]
    D -->|Visualization| H[Superset BI]
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Docker Desktop
- Python 3.9+
- 8GB+ RAM

### 2. Launch the Stack
```bash
# Start all 12+ containers
make start
```

### 3. Start Data Flow
```bash
# In a separate terminal
make producer
```

### 4. Run Real-Time Processing
```bash
# Submit the Spark Job
make spark-job
```

### 5. Access Dashboards
- **Airflow UI**: [http://localhost:8081](http://localhost:8081) (admin/admin)
- **Superset UI**: [http://localhost:8088](http://localhost:8088) (admin/admin)
- **Spark Master**: [http://localhost:8080](http://localhost:8080)

---

## 📁 Project Structure

```text
├── dags/                # Airflow DAGs
├── docker/              # Container configs (init.sql, etc.)
├── src/
│   ├── data_generators/ # Synthetic data engine
│   ├── kafka_producers/ # Transaction streaming
│   ├── spark_jobs/      # Real-time processing logic
│   ├── airflow/         # Batch processing logic
│   ├── ml_models/       # Churn prediction system
│   └── utils/           # Shared helpers
├── tests/               # Unit & Integration tests
├── docker-compose.yml   # Infrastructure orchestration
└── Makefile             # Command shortcuts
```

---

## 🛡️ Fraud Detection Logic
The Spark streaming engine implement the following real-time rules:
1. **High-Value Anomaly**: Any transaction > $1000 is flagged for review.
2. **Ingestion Alert**: Direct passthrough of fraud flags from the simulator.
3. **Statistical Outlier**: (Planned) flagging transactions 3x higher than user average.

## 👥 Customer Segmentation
The Airflow pipeline runs a daily **RFM Analysis**:
- **VIP**: High spenders with frequent purchases.
- **Regular**: Consistent buyers.
- **New**: Recent first-time purchasers.
- **At-Risk**: No activity in the last 30 days.

---

## 🤝 Contact & Portfolio
**Your Name**  
[LinkedIn](https://linkedin.com/in/yourprofile) | [GitHub](https://github.com/yourusername)  
*Built to showcase Data Engineering excellence.*
