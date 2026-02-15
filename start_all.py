"""
Start All Services – Launches all 6 Flask services + Gradio client.
Run this script to start the entire SOA system for demo.

Usage: python start_all.py
"""

import subprocess
import sys
import os
import time
import signal

# Get the project root directory
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# Service definitions: (name, script_path, port)
SERVICES = [
    ("TechWorld Distributor", os.path.join(ROOT_DIR, "distributor_techworld", "app.py"), 5003),
    ("ElectroCom Distributor", os.path.join(ROOT_DIR, "distributor_electrocom", "app.py"), 5004),
    ("Gadget Central Distributor", os.path.join(ROOT_DIR, "distributor_gadgetcentral", "app.py"), 5005),
    ("Notification Service", os.path.join(ROOT_DIR, "notification_service", "app.py"), 5006),
    ("Quotation Service", os.path.join(ROOT_DIR, "quotation_service", "app.py"), 5002),
    ("Order Service", os.path.join(ROOT_DIR, "order_service", "app.py"), 5001),
    ("Web Client", os.path.join(ROOT_DIR, "client", "web_app.py"), 8080),
]

processes = []


def start_all():
    """Start all services as background processes."""
    print("=" * 60)
    print("  The Gadget Hub – Starting All Services")
    print("  Service-Oriented Computing Demo")
    print("=" * 60)

    # Initialize database first
    print("\n[Setup] Initializing database...")
    init_script = os.path.join(ROOT_DIR, "database", "init_db.py")
    subprocess.run([sys.executable, init_script], cwd=ROOT_DIR)

    print("\n[Startup] Launching services...")
    for name, script, port in SERVICES:
        print(f"  Starting {name} on port {port}...")
        proc = subprocess.Popen(
            [sys.executable, script],
            cwd=ROOT_DIR,
        )
        processes.append((name, proc, port))
        time.sleep(1)  # Brief pause between service starts

    print("\n" + "=" * 60)
    print("  All services started!")
    print("=" * 60)
    print(f"\n  Services running:")
    print(f"    Order Service:       http://localhost:5001")
    print(f"    Quotation Service:   http://localhost:5002")
    print(f"    TechWorld:           http://localhost:5003")
    print(f"    ElectroCom:          http://localhost:5004")
    print(f"    Gadget Central:      http://localhost:5005")
    print(f"    Notification:        http://localhost:5006")
    print(f"    Web Client:          http://localhost:8080")
    print(f"\n  Open http://localhost:8080 in your browser to use the app!")
    print(f"\n  Press Ctrl+C to stop all services.")
    print("=" * 60)

    # Wait for Ctrl+C
    stopped = set()
    try:
        while True:
            time.sleep(2)
            for name, proc, port in processes:
                if proc.poll() is not None and name not in stopped:
                    stopped.add(name)
                    print(f"\n  [WARNING] {name} on port {port} has stopped!")
    except KeyboardInterrupt:
        stop_all()


def stop_all():
    """Stop all running services."""
    print("\n[Shutdown] Stopping all services...")
    for name, proc, port in processes:
        try:
            proc.terminate()
            proc.wait(timeout=5)
            print(f"  Stopped {name} (port {port})")
        except Exception:
            proc.kill()
            print(f"  Force killed {name} (port {port})")
    print("[Shutdown] All services stopped.\n")


if __name__ == "__main__":
    start_all()
