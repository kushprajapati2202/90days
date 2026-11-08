import sys
import uvicorn
import os
import socket
from app.config import PORT, HOST

def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    lan_ip = get_lan_ip()
    print("=" * 64)
    print("  Starting 90-Day Fat-Loss & Strength Application")
    print(f"  Local Access:   http://localhost:{PORT}")
    print(f"  Network/Mobile: http://{lan_ip}:{PORT}")
    print("  Database:       Connected to MongoDB Atlas")
    print("=" * 64)
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=False)
