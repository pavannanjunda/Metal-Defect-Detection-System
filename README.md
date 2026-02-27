# 🛠️ AI-Based Metal Defect Detection & Diameter Inspection System

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-DeepLearning-red)
![OpenCV](https://img.shields.io/badge/OpenCV-ComputerVision-green)
![RaspberryPi](https://img.shields.io/badge/Raspberry%20Pi-5-critical)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-orange)

---

## 📌 Overview

This project implements a real-time industrial inspection system for metal components using Raspberry Pi 5. The system integrates deep learning–based defect detection with classical computer vision–based diameter measurement to ensure both surface quality and dimensional accuracy.

---

## 🚀 Key Features

- 🔍 Faster R-CNN based surface defect detection
- 📏 Inner & outer diameter measurement using Hough Circle Transform
- 📷 Dual-camera system (5MP side view + 12MP top view)
- 🔔 Real-time buzzer alert mechanism
- 📊 Streamlit-based live monitoring dashboard
- ⚡ Embedded AI deployment on Raspberry Pi 5

---

## 🏗️ System Architecture

Dual Camera Capture  
→ Deep Learning Defect Detection  
→ Diameter Measurement  
→ Alert Trigger (Buzzer)  
→ Real-Time Dashboard Visualization  

---

## 🖥️ Hardware Used

- Raspberry Pi 5
- 5MP OV5647 Camera
- 12MP IMX708 Camera
- Buzzer
- Metal components for inspection

---

## 🧠 Software Stack

- Python
- PyTorch
- OpenCV
- Streamlit
- Picamera2
- lgpio

---

## 📂 Project Structure
Metal-Defect-Detection-System/
│
├── app/
│ ├── main_system.py
│ └── dashboard.py
│
├── model/
│ ├── model.py
│ └── new_model.pth
│
├── calibration/
│ └── camera_calibration.npz
│
├── requirements.txt
├── README.md
└── .gitignore


---

## ▶️ How to Run

### 1️⃣ Start Inspection System

```bash
cd app
sudo python3 main_system.py
