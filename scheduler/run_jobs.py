"""
StreamCommerce Analytics — Job Scheduler
==========================================
Runs both stream and batch processing jobs on automated schedules.

Usage:
    python scheduler/run_jobs.py
"""

import schedule
import time
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.batch_processor import run_batch_jobs
from src.stream_processor import process_realtime_metrics


def scheduled_stream():
    """Run stream processing (called every minute)."""
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n⚡ [{ts}] Stream processing …")
    try:
        count, alerts = process_realtime_metrics()
        print(f"   Processed {count} transactions, {len(alerts)} alerts")
    except Exception as e:
        print(f"   ❌ Error: {e}")


def scheduled_batch():
    """Run all batch jobs (called every hour)."""
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n🔄 [{ts}] Batch processing …")
    try:
        run_batch_jobs()
    except Exception as e:
        print(f"   ❌ Error: {e}")


def main():
    print("=" * 60)
    print("📅 StreamCommerce Job Scheduler")
    print("=" * 60)
    print("  ⚡ Stream processing : every 1 minute")
    print("  🔄 Batch processing  : every 1 hour")
    print("  🛑 Press Ctrl+C to stop")
    print("=" * 60)

    # Schedule
    schedule.every(1).minutes.do(scheduled_stream)
    schedule.every(1).hours.do(scheduled_batch)

    # Run immediately on startup
    print("\n🚀 Running initial jobs …")
    scheduled_batch()
    scheduled_stream()

    # Keep alive
    try:
        while True:
            schedule.run_pending()
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n🛑 Scheduler stopped.")


if __name__ == "__main__":
    main()
