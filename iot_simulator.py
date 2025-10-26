#!/usr/bin/env python3
"""
IoT Biometric Device Simulator
================================
This script simulates a biometric device sending attendance data to the Flask server.
It demonstrates how an actual IoT device would communicate with the API.

Usage:
    python iot_simulator.py
"""

import requests
import json
import time
import random
from datetime import datetime

# Configuration
API_URL = "http://127.0.0.1:5002/api/attendance"
DELAY_BETWEEN_SCANS = 3  # seconds

# Sample students (must exist in database)
STUDENTS = [
    {"id": 1, "name": "John Doe"},
    {"id": 2, "name": "Jane Smith"},
    {"id": 3, "name": "Alice Johnson"},
    {"id": 4, "name": "Bob Williams"},
    {"id": 5, "name": "Charlie Brown"},
]

def print_banner():
    """Print a welcome banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║      🔐 BIOMETRIC ATTENDANCE SYSTEM SIMULATOR 🔐      ║
    ║                                                       ║
    ║        Simulating IoT Device Attendance Marking       ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """
    print(banner)
    print(f"📡 API Endpoint: {API_URL}")
    print(f"⏱️  Scan Delay: {DELAY_BETWEEN_SCANS} seconds")
    print(f"👥 Students in database: {len(STUDENTS)}")
    print("\n" + "="*60 + "\n")

def simulate_biometric_scan():
    """Simulate a biometric scan and return student data"""
    student = random.choice(STUDENTS)
    return {
        "student_id": student["id"],
        "student_name": student["name"],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

def send_attendance(data):
    """Send attendance data to the server"""
    try:
        print(f"🔍 Biometric scan detected...")
        print(f"   👤 Student: {data['student_name']}")
        print(f"   🆔 ID: {data['student_id']}")
        print(f"   ⏰ Time: {data['timestamp']}")
        print(f"   📤 Sending to server...")
        
        response = requests.post(
            API_URL,
            json=data,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ SUCCESS: {result['message']}")
        else:
            error = response.json()
            print(f"   ❌ ERROR: {error.get('message', 'Unknown error')}")
        
        print("\n" + "-"*60 + "\n")
        return response.status_code == 200
        
    except requests.exceptions.ConnectionError:
        print("   ❌ ERROR: Cannot connect to server!")
        print("   💡 Make sure the Flask app is running on http://127.0.0.1:5000")
        print("\n" + "-"*60 + "\n")
        return False
    
    except requests.exceptions.Timeout:
        print("   ❌ ERROR: Request timed out!")
        print("\n" + "-"*60 + "\n")
        return False
    
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        print("\n" + "-"*60 + "\n")
        return False

def interactive_mode():
    """Run simulator in interactive mode"""
    print("🎮 INTERACTIVE MODE")
    print("\nCommands:")
    print("  1-5  : Scan specific student")
    print("  r    : Random scan")
    print("  a    : Auto mode (continuous random scans)")
    print("  q    : Quit")
    print("\n" + "="*60 + "\n")
    
    while True:
        try:
            choice = input("Enter command: ").strip().lower()
            
            if choice == 'q':
                print("\n👋 Goodbye!")
                break
            
            elif choice == 'r':
                data = simulate_biometric_scan()
                send_attendance(data)
            
            elif choice == 'a':
                print("🤖 AUTO MODE - Press Ctrl+C to stop\n")
                try:
                    while True:
                        data = simulate_biometric_scan()
                        send_attendance(data)
                        time.sleep(DELAY_BETWEEN_SCANS)
                except KeyboardInterrupt:
                    print("\n\n⏸️  Auto mode stopped. Returning to interactive mode...\n")
            
            elif choice.isdigit() and 1 <= int(choice) <= len(STUDENTS):
                idx = int(choice) - 1
                student = STUDENTS[idx]
                data = {
                    "student_id": student["id"],
                    "student_name": student["name"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                send_attendance(data)
            
            else:
                print("❌ Invalid command. Try again.\n")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            break

def auto_mode(duration=None):
    """Run simulator in automatic mode"""
    print("🤖 AUTOMATIC MODE")
    if duration:
        print(f"⏱️  Running for {duration} seconds...")
    else:
        print("⏱️  Running continuously (Press Ctrl+C to stop)...")
    print("\n" + "="*60 + "\n")
    
    start_time = time.time()
    scan_count = 0
    success_count = 0
    
    try:
        while True:
            # Check duration limit
            if duration and (time.time() - start_time) >= duration:
                break
            
            data = simulate_biometric_scan()
            success = send_attendance(data)
            
            scan_count += 1
            if success:
                success_count += 1
            
            time.sleep(DELAY_BETWEEN_SCANS)
    
    except KeyboardInterrupt:
        print("\n\n⏸️  Stopped by user")
    
    # Print statistics
    print("\n" + "="*60)
    print("📊 SIMULATION STATISTICS")
    print("="*60)
    print(f"   Total Scans: {scan_count}")
    print(f"   Successful: {success_count}")
    print(f"   Failed: {scan_count - success_count}")
    print(f"   Success Rate: {(success_count/scan_count*100):.1f}%" if scan_count > 0 else "   Success Rate: N/A")
    print("="*60 + "\n")

def test_single_scan():
    """Test a single scan"""
    print("🧪 SINGLE SCAN TEST\n")
    data = simulate_biometric_scan()
    send_attendance(data)
    print("✅ Test complete!")

def main():
    """Main entry point"""
    print_banner()
    
    # Check if server is running
    try:
        response = requests.get("http://127.0.0.1:5002/", timeout=2)
        print("✅ Server is running and reachable!\n")
    except:
        print("⚠️  WARNING: Cannot reach server at http://127.0.0.1:5002")
        print("   Please start the Flask application first:")
        print("   $ python app.py\n")
        response = input("Continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            print("👋 Exiting...")
            return
        print()
    
    # Show menu
    print("SELECT MODE:")
    print("  1. Interactive Mode (manual scans)")
    print("  2. Auto Mode (continuous random scans)")
    print("  3. Test Single Scan")
    print("  4. Auto Mode with Duration")
    print()
    
    try:
        choice = input("Enter your choice (1-4): ").strip()
        print()
        
        if choice == '1':
            interactive_mode()
        elif choice == '2':
            auto_mode()
        elif choice == '3':
            test_single_scan()
        elif choice == '4':
            try:
                duration = int(input("Enter duration in seconds: "))
                auto_mode(duration)
            except ValueError:
                print("❌ Invalid duration. Using continuous mode instead.")
                auto_mode()
        else:
            print("❌ Invalid choice. Starting interactive mode...")
            time.sleep(1)
            interactive_mode()
    
    except (KeyboardInterrupt, EOFError):
        print("\n\n👋 Goodbye!")

if __name__ == "__main__":
    main()
