import cv2
import serial
import time
import pyttsx3
from ultralytics import YOLO

# Initialize YOLOv8 model
model = YOLO("yolov8n.pt")  # Ensure you have YOLOv8n model downloaded

# Initialize Serial Communication with Arduino
arduino = serial.Serial("COM5", 9600, timeout=1)  # Change "COM5" to your Arduino port
time.sleep(2)  # Allow connection to stabilize

# Initialize Text-to-Speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 150)  # Adjust speed of speech

# Thresholds for crowd levels
LOW_THRESHOLD = 3
MODERATE_THRESHOLD = 6
HIGH_THRESHOLD = 10

# Track last sent crowd level
last_crowd_level = None

def get_crowd_level(count):
    """Determine crowd level based on the count of detected people."""
    if count <= LOW_THRESHOLD:
        return "LOW"
    elif count <= MODERATE_THRESHOLD:
        return "MODERATE"
    else:
        return "HIGH"

def speak(text):
    """Speak the given text."""
    engine.say(text)
    engine.runAndWait()

# Start video capture
cap = cv2.VideoCapture(0)  # Use webcam

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Run YOLOv8 on frame
    results = model(frame)
    detections = results[0].boxes.data

    # Count humans detected
    person_count = sum(1 for det in detections if int(det[5]) == 0)  # Class ID 0 = Person

    # Determine crowd level
    crowd_level = get_crowd_level(person_count)

    # Send to Arduino and announce only if it changes
    if crowd_level != last_crowd_level:
        print(f"Detected {person_count} people - Crowd Level: {crowd_level}")
        arduino.write(crowd_level.encode())  # Send to Arduino
        speak(f"Crowd level is {crowd_level}")  # Announce the crowd level
        last_crowd_level = crowd_level  # Update last crowd level
        time.sleep(2)  # Prevent frequent updates

    # Display result
    cv2.putText(frame, f"Crowd: {person_count} ({crowd_level})", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("YOLO Crowd Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()
