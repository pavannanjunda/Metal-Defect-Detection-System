#!/usr/bin/env python3
import os
import sys
import time
import json
import cv2
import torch
import numpy as np
from picamera2 import Picamera2
from libcamera import controls
import lgpio

# ================= CONFIG =================
PIXEL_TO_MM_RATIO = 0.1
DIAMETER_THRESHOLD_CM = 5.0
STATUS_FILE = "../system_status.json"

SIDE_CAM_INDEX = 0
TOP_CAM_INDEX = 1

BUZZER_PIN = 26
GPIO_CHIP = 0

# ================= BUZZER SETUP =================
h = lgpio.gpiochip_open(GPIO_CHIP)
lgpio.gpio_claim_output(h, BUZZER_PIN)
lgpio.gpio_write(h, BUZZER_PIN, 0)

def buzzer_on():
    lgpio.gpio_write(h, BUZZER_PIN, 1)

def buzzer_off():
    lgpio.gpio_write(h, BUZZER_PIN, 0)

# ================= MODEL =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "../model")
sys.path.append(MODEL_DIR)

from model import get_model_instance_segmentation

print("Loading model...")
model = get_model_instance_segmentation(num_classes=5)
model.load_state_dict(torch.load("../model/new_model.pth", map_location="cpu"))
model.eval()
print("Model loaded.")

# ================= DEFECT =================
def detect_defect(frame, output):
    defect = False
    if output and len(output[0]["boxes"]) > 0:
        for i, box in enumerate(output[0]["boxes"]):
            score = float(output[0]["scores"][i])
            if score > 0.7:
                x1, y1, x2, y2 = map(int, box)
                cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 2)
                cv2.putText(frame, "DEFECT", (x1, y1-5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
                defect = True
    return defect

# ================= DIAMETER =================
def measure_diameter(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7,7), 0)

    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=80,
        param1=100,
        param2=22,
        minRadius=25,
        maxRadius=300
    )

    if circles is None:
        return False

    x, y, r = np.uint16(np.around(circles[0][0]))
    diameter_cm = (2*r*PIXEL_TO_MM_RATIO)/10
    wrong = diameter_cm > DIAMETER_THRESHOLD_CM

    color = (0,0,255) if wrong else (0,255,0)
    cv2.circle(frame,(x,y),r,color,3)
    cv2.putText(frame,f"{diameter_cm:.2f} cm",
                (x+10,y+30),
                cv2.FONT_HERSHEY_SIMPLEX,0.8,color,2)
    return wrong

# ================= CAMERA INIT =================
side_cam = Picamera2(SIDE_CAM_INDEX)
top_cam = Picamera2(TOP_CAM_INDEX)

side_cam.configure(side_cam.create_preview_configuration(main={"size":(640,480)}))
top_cam.configure(top_cam.create_preview_configuration(main={"size":(640,480)}))

side_cam.start()
top_cam.start()
time.sleep(2)

try:
    top_cam.set_controls({"AfMode": controls.AfModeEnum.Continuous})
except:
    pass

# ================= MAIN LOOP =================
while True:
    fs = side_cam.capture_array()
    ft = top_cam.capture_array()

    fs = cv2.resize(fs,(640,480))
    ft = cv2.resize(ft,(640,480))

    ts = torch.from_numpy(fs).float().permute(2,0,1)/255.0
    tt = torch.from_numpy(ft).float().permute(2,0,1)/255.0

    with torch.no_grad():
        out_s = model([ts])
        out_t = model([tt])

    defect_s = detect_defect(fs, out_s)
    defect_t = detect_defect(ft, out_t)

    wrong_s = measure_diameter(fs)
    wrong_t = measure_diameter(ft)

    alert = defect_s or defect_t or wrong_s or wrong_t

    if alert:
        buzzer_on()
    else:
        buzzer_off()

    status = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "defect_side": defect_s,
        "defect_top": defect_t,
        "wrong_side": wrong_s,
        "wrong_top": wrong_t,
        "alert": alert
    }

    with open(STATUS_FILE,"w") as f:
        json.dump(status,f)

    combined = np.hstack((ft,fs))
    cv2.imshow("Inspection System", combined)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

buzzer_off()
lgpio.gpiochip_close(h)
side_cam.stop()
top_cam.stop()
cv2.destroyAllWindows()