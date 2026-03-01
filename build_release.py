import os
import shutil
import sys

def build_package():
    print("🚀 Starting Release Packaging...")
    
    # 1. Clean release folder
    if os.path.exists("release"):
        shutil.rmtree("release")
    os.makedirs("release")

    # 2. Copy EXE
    exe_src = "dist/FengshenServer.exe"
    if not os.path.exists(exe_src):
        print(f"❌ Error: {exe_src} not found. Backend build failed?")
        return
    shutil.copy(exe_src, "release/FengshenServer.exe")
    print(f"✅ Backend EXE copied.")

    # 3. Copy Web
    web_src = "dist/build/h5"
    if not os.path.exists(web_src):
        print(f"❌ Error: {web_src} not found. Frontend build failed?")
        return
    shutil.copytree(web_src, "release/web")
    print(f"✅ Frontend files copied.")

    # 4. Create safe .env for release
    env_src = "backend/.env.example"
    if os.path.exists(env_src):
        shutil.copy(env_src, "release/.env")
        print(f"✅ Config template (.env) copied. API Key is hidden.")
    else:
        with open("release/.env", "w", encoding="utf-8") as f:
            f.write("DEEPSEEK_API_KEY=your_api_key_here\nDEEPSEEK_BASE_URL=https://api.deepseek.com\n")
        print(f"✅ Config template (.env) generated. API Key is hidden.")

    # 5. Create StartGame.bat
    bat_content = """@echo off
chcp 65001
cd /d "%~dp0"
echo ==========================================
echo       Fengshen AI RPG - Start Launcher
echo ==========================================
echo [INFO] Starting Server...
start "" "%~dp0FengshenServer.exe"

echo [INFO] Waiting for server init...
timeout /t 3 >nul

echo [INFO] Opening Browser...
start http://127.0.0.1:8888

echo [SUCCESS] Game is running! 
echo Close the server window to stop the game.
pause
"""
    with open("release/StartGame.bat", "w", encoding="utf-8") as f:
        f.write(bat_content)
    print(f"✅ Launcher created.")

    # 5.5 Create DebugStart.bat
    debug_bat = """@echo off
chcp 65001
cd /d "%~dp0"
echo [DEBUG MODE] Starting Fengshen Server...
FengshenServer.exe
echo.
echo Server exited. If you see errors above, please screenshot them.
pause
"""
    with open("release/DebugStart.bat", "w", encoding="utf-8") as f:
        f.write(debug_bat)
    print(f"✅ Debug Launcher created.")

    # 6. Zip it
    print(f"📦 Zipping package...")
    shutil.make_archive("Fengshen_Demo_v2.0", "zip", "release")
    print(f"✅ Created 'Fengshen_Demo_v2.0.zip'!")

    print("\n🎉 Release package created successfully!")

if __name__ == "__main__":
    build_package()
