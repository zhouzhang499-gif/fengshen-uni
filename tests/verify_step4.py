import sys
import os
import asyncio
from fastapi.testclient import TestClient

sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from app.main import app
    print("✅ App import successful.")
    
    client = TestClient(app)
    # Since we only have websocket endpoint, we can't really HTTP get much except openapi.json
    response = client.get("/openapi.json")
    print(f"OpenAPI Status: {response.status_code}")
    assert response.status_code == 200
    
    # We can also verify imports logic by just running this script which triggers app creation
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Verification failed: {e}")
    sys.exit(1)
