import uvicorn
import os
import sys

if __name__ == "__main__":
    # Ensure 'backend' directory is in PYTHONPATH so 'app' module can be found
    # assuming this script is located at backend/run.py
    # or if it's at root and we want to run backend.
    
    # Strategy: Run this from project root or backend root?
    # Let's assume standard usage: `python backend/run.py`
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.append(current_dir) # Add 'backend' to path
    
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
