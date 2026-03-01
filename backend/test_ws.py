import asyncio
import websockets
import json

async def test_game():
    uri = "ws://127.0.0.1:8001/ws/game/test_client_002"
    
    print(f"Connecting to {uri}...")
    async with websockets.connect(uri) as websocket:
        print("Connected!")
        
        # Turn 1: Set Name
        history = []
        payload1 = {
            "type": "action",
            "content": "我是李小二，请记住我。",
            "profile": {"name": "TestUser", "hp": 100, "max_hp": 100},
            "history": history
        }
        
        print(f"\n[Turn 1] Sending: {payload1['content']}")
        await websocket.send(json.dumps(payload1))
        
        # Read Response 1
        resp1_text = ""
        while True:
            msg = await websocket.recv()
            data = json.loads(msg)
            if data["type"] == "token":
                print(data["content"], end="", flush=True)
                resp1_text += data["content"]
            elif data["type"] == "complete":
                print("\n[Turn 1] Complete")
                break
        
        # Update History
        history.append({"role": "user", "content": payload1["content"]})
        history.append({"role": "assistant", "content": resp1_text})
        
        # Turn 2: Ask Name
        payload2 = {
            "type": "action",
            "content": "我刚才说我叫什么？",
            "profile": {"name": "TestUser", "hp": 100, "max_hp": 100},
            "history": history
        }
        
        print(f"\n[Turn 2] Sending: {payload2['content']}")
        await websocket.send(json.dumps(payload2))
        
        # Read Response 2
        resp2_text = ""
        while True:
            msg = await websocket.recv()
            data = json.loads(msg)
            if data["type"] == "token":
                print(data["content"], end="", flush=True)
                resp2_text += data["content"]
            elif data["type"] == "complete":
                print("\n[Turn 2] Complete")
                break
        
        if "李小二" in resp2_text:
            print("\n✅ Verification Success: AI remembered the name!")
        else:
            print("\n❌ Verification Failed: AI forgot.")

if __name__ == "__main__":
    asyncio.run(test_game())
