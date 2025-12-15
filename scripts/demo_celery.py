#!/usr/bin/env python3
"""
Demo script to test Celery task execution.
Make sure to start the Celery worker first with: ./scripts/start_celery.sh
"""
import os
os.environ["ENVIRONMENT"] = "local"

from app.modules.billing.tasks import process_invoice_task

print("=" * 60)
print("🚀 Celery Task Demo")
print("=" * 60)
print()

# Check if Celery is available
if process_invoice_task is None:
    print("❌ Celery is not available (test environment)")
    exit(1)

print("1️⃣  Submitting task to Celery worker...")
print()

# Submit a task
try:
    result = process_invoice_task.delay(12345)
    print(f"✅ Task submitted successfully!")
    print(f"   Task ID: {result.id}")
    print(f"   Task State: {result.state}")
    print()
    
    print("2️⃣  Waiting for task to complete...")
    print("   (Make sure Celery worker is running: ./scripts/start_celery.sh)")
    print()
    
    # Wait for result with timeout
    try:
        task_result = result.get(timeout=10)
        print("✅ Task completed successfully!")
        print(f"   Result: {task_result}")
    except Exception as e:
        print(f"⏱️  Task timed out or failed: {e}")
        print("   Note: Make sure the Celery worker is running")
        
except AttributeError:
    print("⚠️  Celery task is not a Celery task object (running in mock mode)")
    print("   This happens when Celery worker is not configured")
    
except Exception as e:
    print(f"❌ Error: {e}")

print()
print("=" * 60)
