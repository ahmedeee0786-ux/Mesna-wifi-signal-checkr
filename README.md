# MESNA WIFI-RADAR SYSTEM

A highly professional, real-time WiFi network scanner and radar visualization tool built with Python, Flask, and WebSockets.

## Features
- **Real-Time Scanning**: Scans all nearby WiFi networks using `netsh`.
- **Radar Visualization**: High-tech, military-style radar interface rendered on HTML5 Canvas.
- **Signal Quality Indicators**: Automatically classifies networks into Strong, Normal, and Weak based on signal percentage and dBm.
- **Live Updates**: Pushes scan results to the frontend via WebSockets every 2 seconds.

## Requirements
- Windows OS (relies on `netsh` commands)
- Python 3.8+
- WiFi Adapter

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the Flask application:
```bash
python app.py
```
Then, open your browser and navigate to `http://localhost:8081`.

## Disclaimer
This tool is for educational purposes and network diagnostics. It utilizes standard OS-level commands to gather visible WiFi data.
