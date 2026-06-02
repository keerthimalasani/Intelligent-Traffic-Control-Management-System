import cv2
import os
import requests
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"
from dotenv import load_dotenv
from core.detector import TrafficDetector
from agents.database_agent import DatabaseAgent
from agents.alert_agent import AlertAgent

load_dotenv()

TRAFFIC_DASHBOARD_URL = "http://localhost:5678/webhook-test/v1/violations/submit"

def run_traffic_system():
    print("Initializing Intelligent Traffic System UI...")
    detector = TrafficDetector()
    db_agent = DatabaseAgent()
    alert_agent = AlertAgent()

    def handle_live_violation(speed, frame, scanned_plate, violation_type="TRAFFIC VIOLATION"):
        print(f"\n[CAMERA TRIGGER] Infraction Caught: {violation_type} | Plate: {scanned_plate}")
        
        vehicle_history = db_agent.fetch_complete_history(scanned_plate)
        
        violation_summary = {
            "speed": speed,
            "helmet_status": violation_type,
            "plate": vehicle_history.get("license_plate", scanned_plate)
        }
        
        final_report = alert_agent.generate_controller_report(violation_summary, vehicle_history)
        
        payload = {
            "license_plate": vehicle_history.get("license_plate", scanned_plate),
            "speed_recorded": speed,
            "vehicle_details": vehicle_history.get("vehicle", {"model": "Unknown Bike", "chassis": "N/A"}),
            "owner_details": vehicle_history.get("owner", {"name": "Unknown Owner", "phone": "N/A", "address": "N/A"}),
            "ai_generated_report": final_report
        }

        try:
            response = requests.post(TRAFFIC_DASHBOARD_URL, json=payload, timeout=3)
            if response.status_code == 201:
                print(f"📡 Data packet successfully pushed to dashboard!")
        except requests.exceptions.RequestException:
            print("❌ Localhost link unreachable. Check server.py status.")

    print("Launching laptop camera frame pipeline...")
    detector.process_video_stream(video_path=0, callback_agent=handle_live_violation)

if __name__ == "__main__":
    run_traffic_system()