import sys
import os
import asyncio

sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from app.services.connection import manager
    print("✅ Connection Manager import successful.")
    
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Verification failed: {e}")
    sys.exit(1)
