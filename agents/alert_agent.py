import os
from google import genai
from google.genai import errors

class AlertAgent:
    def __init__(self):
        # Set up the SDK client using your environment API Key config
        api_key = os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=api_key) if api_key else None

    def generate_controller_report(self, violation_summary, vehicle_history):
        owner = vehicle_history.get("owner", {})
        vehicle = vehicle_history.get("vehicle", {})
        
        prompt = f"""
        Analyze this traffic infraction data packet:
        Violation: {violation_summary.get('helmet_status')}
        License Plate: {violation_summary.get('plate')}
        Speed: {violation_summary.get('speed')} km/h
        Owner Name: {owner.get('name')}
        Vehicle Model: {vehicle.get('model')}
        
        Generate a concise official citation report summarizing the incident details.
        """
        
        # Try to use the Gemini model to build the dynamic AI evaluation text
        if self.client:
            try:
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                if response and response.text:
                    return response.text
            except errors.ClientError as e:
                # Catch Quota 429 Errors safely without letting the system crash
                print("⚠️ Gemini Free Tier Quota Limit reached (429). Generating standard local fallback report...")
            except Exception as e:
                print(f"⚠️ API Connection issue: {e}")

        # FALLBACK REPORT: Used when your daily quota limit is exhausted
        fallback_report = f"""[AUTOMATED REPORT SYSTEM GENERATION]
------------------------------------------------------------
INCIDENT STATUS     : REGISTRATION RECORD COMPILATION
PRIMARY OFFENSE     : {violation_summary.get('helmet_status', 'SAFETY VIOLATION DETECTED')}
TARGET IDENTIFIER   : {violation_summary.get('plate')}
VELOCITY LOGGED     : {violation_summary.get('speed')} KM/H

The system controller platform logged an active safety infraction for the vehicle registry above.
Local vehicle records show this identifier maps to {owner.get('name', 'Registered Operator')} 
operating a {vehicle.get('model', 'Registered Vehicle Shape')}.
An official fine record has been processed and pushed to the control center dashboard.
------------------------------------------------------------"""
        return fallback_report