import os

log_file = "backend_debug.log"
if os.path.exists(log_file):
    try:
        # Try UTF-16 (PowerShell default redirect)
        with open(log_file, "r", encoding="utf-16") as f:
            print(f.read())
    except UnicodeError:
        try:
            # Try system default (GBK/CP936 on Windows CN)
            with open(log_file, "r", encoding="mbcs") as f:
                print(f.read())
        except:
             # Binary fallback
             with open(log_file, "rb") as f:
                 print(f.read().decode("utf-8", errors="ignore"))
    except Exception as e:
        print(f"Error reading log: {e}")
else:
    print("Log file not found")
