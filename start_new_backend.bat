@echo off
set PYTHONPATH=%PYTHONPATH%;%~dp0backend
echo 🚀 Starting Fengshen Backend (New Architecture)...
python backend/run.py
pause

