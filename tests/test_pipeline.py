"""
StreamCommerce Analytics — Pipeline Tests
===========================================
Unit and integration tests for all pipeline components.

Run:
    python -m pytest tests/test_pipeline.py -v
"""

import sys
import os
import sqlite3
import json
import pytest
from datetime import datetime

# Add project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_generator import (
    generate_transaction,
    generate_customer_event,
    generate_inventory_update,
    PRODUCTS, LOCATIONS, PAYMENT_METHODS, EVENT_TYPES, DEVICE_TYPES, BROWSERS,
)
from src.database_setup import create_database


# ── Fixtures ─────────────────────────────────────────────────

@pytest.fixture(scope="session")
def test_db(tmp_path_factory):
    """Create a temporary test database."""
    db_path = str(tmp_path_factory.mktemp("db") / "test.db")
    create_database(db_path)
    return db_path


# ═══════════════════════════════════════════════════════════
# TRANSACTION TESTS
# ═══════════════════════════════════════════════════════════

class TestTransactionGeneration:

    def test_required_fields(self):
        txn = generate_transaction()
        for field in ["transaction_id", "customer_id", "product_id", "product_name",
                       "category", "quantity", "unit_price", "total_amount",
                       "payment_method", "transaction_timestamp", "country", "city"]:
            assert field in txn, f"Missing: {field}"

    def test_uuid_format(self):
        txn = generate_transaction()
        assert len(txn["transaction_id"]) == 36
        assert txn["transaction_id"].count("-") == 4

    def test_customer_id_format(self):
        txn = generate_transaction()
        assert txn["customer_id"].startswith("CUST")
        assert 1000 <= int(txn["customer_id"][4:]) <= 9999

    def test_product_in_catalog(self):
        txn = generate_transaction()
        ids = [p["id"] for p in PRODUCTS]
        assert txn["product_id"] in ids

    def test_quantity_range(self):
        for _ in range(100):
            assert 1 <= generate_transaction()["quantity"] <= 5

    def test_price_in_product_range(self):
        txn = generate_transaction()
        product = next(p for p in PRODUCTS if p["id"] == txn["product_id"])
        assert product["min_price"] <= txn["unit_price"] <= product["max_price"]

    def test_total_amount_calculation(self):
        txn = generate_transaction()
        assert txn["total_amount"] == round(txn["quantity"] * txn["unit_price"], 2)

    def test_valid_payment_method(self):
        txn = generate_transaction()
        assert txn["payment_method"] in PAYMENT_METHODS

    def test_city_belongs_to_country(self):
        txn = generate_transaction()
        assert txn["country"] in LOCATIONS
        assert txn["city"] in LOCATIONS[txn["country"]]

    def test_valid_iso_timestamp(self):
        txn = generate_transaction()
        dt = datetime.fromisoformat(txn["transaction_timestamp"])
        assert isinstance(dt, datetime)

    def test_json_serializable(self):
        txn = generate_transaction()
        s = json.dumps(txn)
        assert json.loads(s) == txn

    def test_unique_ids(self):
        ids = {generate_transaction()["transaction_id"] for _ in range(200)}
        assert len(ids) == 200


# ═══════════════════════════════════════════════════════════
# CUSTOMER EVENT TESTS
# ═══════════════════════════════════════════════════════════

class TestCustomerEventGeneration:

    def test_required_fields(self):
        e = generate_customer_event()
        for field in ["event_id", "customer_id", "event_type", "page_url",
                       "session_id", "device_type", "browser", "event_timestamp"]:
            assert field in e, f"Missing: {field}"

    def test_valid_event_type(self):
        assert generate_customer_event()["event_type"] in EVENT_TYPES

    def test_valid_device(self):
        assert generate_customer_event()["device_type"] in DEVICE_TYPES

    def test_valid_browser(self):
        assert generate_customer_event()["browser"] in BROWSERS


# ═══════════════════════════════════════════════════════════
# INVENTORY UPDATE TESTS
# ═══════════════════════════════════════════════════════════

class TestInventoryUpdateGeneration:

    def test_required_fields(self):
        u = generate_inventory_update()
        for field in ["update_id", "product_id", "warehouse_id",
                       "stock_quantity", "reorder_level", "update_timestamp"]:
            assert field in u, f"Missing: {field}"

    def test_product_in_catalog(self):
        ids = [p["id"] for p in PRODUCTS]
        assert generate_inventory_update()["product_id"] in ids

    def test_warehouse_format(self):
        u = generate_inventory_update()
        assert u["warehouse_id"].startswith("WH")
        assert 1 <= int(u["warehouse_id"][2:]) <= 5

    def test_stock_range(self):
        u = generate_inventory_update()
        assert 0 <= u["stock_quantity"] <= 500

    def test_reorder_range(self):
        u = generate_inventory_update()
        assert 20 <= u["reorder_level"] <= 100


# ═══════════════════════════════════════════════════════════
# DATABASE TESTS
# ═══════════════════════════════════════════════════════════

class TestDatabase:

    def test_tables_created(self, test_db):
        conn = sqlite3.connect(test_db)
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()]
        conn.close()

        expected = [
            "raw_transactions", "customer_events", "inventory_updates",
            "daily_sales_summary", "product_performance", "customer_segments",
            "realtime_metrics", "hourly_revenue", "geographic_sales",
            "payment_analytics", "fraud_alerts",
        ]
        for t in expected:
            assert t in tables, f"Missing table: {t}"

    def test_insert_and_query(self, test_db):
        conn = sqlite3.connect(test_db)
        txn = generate_transaction()
        conn.execute(
            """INSERT INTO raw_transactions
               (transaction_id, customer_id, product_id, product_name, category,
                quantity, unit_price, total_amount, payment_method,
                transaction_timestamp, country, city)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (txn["transaction_id"], txn["customer_id"], txn["product_id"],
             txn["product_name"], txn["category"], txn["quantity"],
             txn["unit_price"], txn["total_amount"], txn["payment_method"],
             txn["transaction_timestamp"], txn["country"], txn["city"]),
        )
        conn.commit()

        row = conn.execute("SELECT COUNT(*) FROM raw_transactions").fetchone()
        assert row[0] >= 1
        conn.close()


# ═══════════════════════════════════════════════════════════
# DISTRIBUTION TESTS
# ═══════════════════════════════════════════════════════════

class TestDistribution:

    def test_all_categories_appear(self):
        categories = {generate_transaction()["category"] for _ in range(500)}
        assert len(categories) >= 4

    def test_all_countries_appear(self):
        countries = {generate_transaction()["country"] for _ in range(500)}
        assert len(countries) >= 4

    def test_multiple_payment_methods(self):
        methods = {generate_transaction()["payment_method"] for _ in range(200)}
        assert len(methods) >= 3

    def test_decimal_precision(self):
        for _ in range(50):
            txn = generate_transaction()
            assert txn["unit_price"] == round(txn["unit_price"], 2)
            assert txn["total_amount"] == round(txn["total_amount"], 2)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
