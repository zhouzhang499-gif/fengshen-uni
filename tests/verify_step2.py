import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from app.models.profile import CharacterProfile, Item
    print("✅ Models import successful.")
    
    p = CharacterProfile()
    item = Item(name="Test Item")
    p.inventory.append(item)
    print(f"Created profile: {p.name}")
    print(f"Inventory: {p.inventory[0].name}")
    
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Verification failed: {e}")
    sys.exit(1)
