import asyncio
import json
import websockets
import sys
import pytest

# Simple Integration Test Script
# Tries to connect to the local server, send an action, and verify the response flow.

SERVER_URL = "ws://127.0.0.1:8000/ws/game/test_client_001"

@pytest.mark.asyncio
async def test_game_flow():
    print(f"Connecting to {SERVER_URL}...")
    try:
        async with websockets.connect(SERVER_URL) as websocket:
            print("Connected!")
            
            # 1. Send Start/Action
            payload = {
                "type": "action",
                "content": "开始游戏",
                "profile": {
                    "name": "TestPlayer",
                    "stats": {"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10},
                    "realm": "凡人",
                    "inventory": []
                },
                "history": []
            }
            
            print("Sending Action...")
            await websocket.send(json.dumps(payload))
            
            # 2. Listen for responses
            print("Listening for responses...")
            received_tokens = []
            has_analyzing = False
            has_update = False
            has_complete = False
            
            while not has_complete:
                try:
                    msg = await websocket.recv()
                    data = json.loads(msg)
                    msg_type = data.get("type")
                    
                    if msg_type == "token":
                        print(".", end="", flush=True)
                        received_tokens.append(data.get("content", ""))
                    elif msg_type == "analyzing":
                        print("\n[State] Analyzing...")
                        has_analyzing = True
                    elif msg_type == "update":
                        print("\n[State] Update received!")
                        print(json.dumps(data, indent=2, ensure_ascii=False))
                        has_update = True
                        
                        # Verify Critical Fields
                        state = data.get("state_update", {})
                        if "stats" not in state:
                            print("❌ Error: Missing 'stats' in update")
                            sys.exit(1)
                        if "effective_stats" not in state:
                             print("❌ Error: Missing 'effective_stats' in update")
                             sys.exit(1)
                             
                    elif msg_type == "complete":
                        print("\n[State] Complete.")
                        has_complete = True
                    elif msg_type == "error":
                        print(f"\n❌ Error from server: {data.get('message')}")
                        sys.exit(1)
                        
                except websockets.exceptions.ConnectionClosed:
                    print("\nConnection closed unexpected.")
                    break
            
            print("\n")
            if has_update and has_complete:
                print("✅ Integration Test Passed: Flow verified.")
                full_text = "".join(received_tokens)
                print(f"Total Response Length: {len(full_text)}")
            else:
                print("❌ Integration Test Failed: Missing update or complete signal.")
                sys.exit(1)

    except Exception as e:
        print(f"❌ Test Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_game_flow())
