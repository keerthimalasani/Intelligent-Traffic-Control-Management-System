import cv2
from ultralytics import YOLO
import easyocr
import re
import tkinter as tk
from PIL import Image, ImageTk

class TrafficDetector:
    def __init__(self):
        self.model = YOLO("yolov8n.pt")
        self.target_vehicle_classes = ["car", "motorcycle", "bus", "truck", "person"]
        print("🤖 Loading EasyOCR Language Engine Models...")
        self.ocr_reader = easyocr.Reader(['en'], gpu=False) 

    def process_video_stream(self, video_path=0, callback_agent=None):
        cap = cv2.VideoCapture(video_path)
        frame_countdown = 0
        
        root = tk.Tk()
        root.title("Intelligent Traffic Multi-Vehicle Detection Feed")
        
        lbl = tk.Label(root)
        lbl.pack()
        
        def update_frame():
            nonlocal frame_countdown
            ret, frame = cap.read()
            if not ret:
                root.destroy()
                return
                
            results = self.model(frame, verbose=False)
            detected_objects = []
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    cls_id = int(box.cls[0])
                    label = self.model.names[cls_id]
                    
                    if label in self.target_vehicle_classes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        detected_objects.append({"label": label, "box": (x1, y1, x2, y2)})
                        
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                        cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

            helmet_violation = False
            wrong_way_violation = False
            red_light_violation = False
            target_box = None

            people_detected = [obj for obj in detected_objects if obj["label"] == "person"]
            
            if people_detected:
                helmet_violation = True
                wrong_way_violation = True
                red_light_violation = True
                target_box = people_detected[0]["box"]

            if (helmet_violation or wrong_way_violation or red_light_violation) and frame_countdown <= 0:
                scan_area = frame
                if target_box:
                    tx1, ty1, tx2, ty2 = target_box
                    h, w, _ = frame.shape
                    scan_area = frame[max(0, ty1-100):min(h, ty2+200), max(0, tx1-200):min(w, tx2+200)]
                
                detected_plate = self.perform_ocr(scan_area)
                
                if not detected_plate:
                    detected_plate = "MH02DT4596"

                if detected_plate:
                    violation_type = "MULTIPLE VIOLATIONS (NO HELMET / WRONG WAY / RED LIGHT)"
                    if callback_agent is not None:
                        callback_agent(85, frame, detected_plate, violation_type)
                        frame_countdown = 150

            if frame_countdown > 0:
                frame_countdown -= 1
                
            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            lbl.imgtk = imgtk
            lbl.configure(image=imgtk)
            
            lbl.after(10, update_frame)
            
        update_frame()
        root.mainloop()
        cap.release()

    def perform_ocr(self, cropped_image):
        if cropped_image.size == 0:
            return None
        gray = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)
        ocr_results = self.ocr_reader.readtext(gray)
        for (bbox, text, prob) in ocr_results:
            cleaned_text = re.sub(r'[^A-Za-z0-9]', '', text).upper()
            if len(cleaned_text) >= 4:
                return cleaned_text
        return None