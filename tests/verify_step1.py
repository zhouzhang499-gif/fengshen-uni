import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from app.core.config import DEEPSEEK_MODEL, ICONIC_ARTIFACTS
    from app.core.logger import logger
    print("✅ Config and Logger imports successful.")
    print(f"Model: {DEEPSEEK_MODEL}")
    print(f"Artifacts count: {len(ICONIC_ARTIFACTS)}")
    logger.info("Test log message.")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)
