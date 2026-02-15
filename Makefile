.PHONY: help setup start stop logs clean test producer spark-job dashboard

help:
	@echo "E-Commerce Analytics Platform - Available Commands"
	@echo "=================================================="
	@echo "make setup          - Initial project setup"
	@echo "make start          - Start all services (Docker)"
	@echo "make stop           - Stop all services"
	@echo "make logs           - View logs"
	@echo "make clean          - Clean up containers and volumes"
	@echo "make test           - Run tests"
	@echo "make producer       - Start data producers (Kafka)"
	@echo "make spark-job      - Submit Spark streaming job"
	@echo "make api            - Start FastAPI serving layer"
	@echo "make dashboard      - Start Streamlit UI"
	@echo "make validate       - Run data quality checks"

setup:
	@echo "Setting up project..."
	python -m venv venv
	./venv/Scripts/activate && pip install -r requirements.txt
	@echo "Setup complete!"

api:
	@echo "Starting FastAPI service..."
	./venv/Scripts/activate && python src/api/service.py

dashboard:
	@echo "Starting Streamlit dashboard..."
	./venv/Scripts/activate && streamlit run dashboard/app.py

validate:
	@echo "Running data quality validations..."
	./venv/Scripts/activate && python src/utils/quality_checks.py

start:
	@echo "Starting all services..."
	docker-compose up -d
	@echo "Waiting for services to be ready..."

stop:
	@echo "Stopping all services..."
	docker-compose down

logs:
	docker-compose logs -f

clean:
	@echo "Cleaning up..."
	docker-compose down -v
	rm -rf logs/*
	rm -rf data/raw/*

test:
	@echo "Running tests..."
	./venv/Scripts/activate && pytest tests/ -v

producer:
	@echo "Starting transaction producer..."
	./venv/Scripts/activate && python src/kafka_producers/transaction_producer.py --tps 10

spark-job:
	@echo "Submitting Spark streaming job..."
	docker exec spark-master spark-submit \
		--master spark://spark-master:7077 \
		--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0,org.postgresql:postgresql:42.6.0 \
		/opt/bitnami/spark/src/spark_jobs/transaction_stream_processor.py
