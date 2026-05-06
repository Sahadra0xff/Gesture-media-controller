# 🎵 Gesture-Based Media Controller — Arduino + Python

> Control music playback and volume using hand gestures detected by two HC-SR04 ultrasonic sensors — no touch required.

**Author:** Nitish Matta (24UEC217)  
**Institution:** LNMIIT, Jaipur

---

## ✨ How It Works

| Sensor | Gesture | Action |
|---|---|---|
| **Left (Sensor 1)** | Hand < 10 cm | ▶️ Play / Pause |
| **Left (Sensor 1)** | Hand 10–20 cm | ⏭️ Next Track |
| **Left (Sensor 1)** | Hand 20–30 cm | ⏮️ Previous Track |
| **Right (Sensor 2)** | Hand closer | 🔊 Volume Up |
| **Right (Sensor 2)** | Hand farther | 🔉 Volume Down |

---

## 🔌 Hardware Wiring

| HC-SR04 Pin | Sensor 1 (Playback) | Sensor 2 (Volume) |
|---|---|---|
| VCC | 5V | 5V |
| GND | GND | GND |
| TRIG | D2 | D4 |
| ECHO | D3 | D5 |

---

## 🗂️ Project Structure

```
media-controller/
├── mediacontrol.ino       # Arduino firmware — reads sensors, sends commands
├── media_controller.py    # Python host script — receives commands, controls OS
├── ckt.png                # Circuit diagram
├── requirements.txt
└── .gitignore
```

---

## 🚀 Getting Started

### 1. Upload Arduino Firmware

1. Open `mediacontrol.ino` in the [Arduino IDE](https://www.arduino.cc/en/software)
2. Go to **Tools → Board** → Select **Arduino Uno**
3. Go to **Tools → Port** → Select your COM port
4. Click **Upload**
5. **Close the Serial Monitor** after uploading

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

> **Note:** `pycaw` is Windows-only (Direct Audio API). On macOS/Linux, the script falls back to keyboard media keys automatically.

### 3. Run the Script

```bash
python media_controller.py
```

The script will **auto-detect** your Arduino. If it can't find it, you'll be prompted to enter the COM port manually (e.g., `COM3` on Windows, `/dev/ttyACM0` on Linux).

### 4. Use It

- Wave your **left hand** at different distances from Sensor 1 to control playback
- Move your **right hand** closer/farther from Sensor 2 to adjust volume
- Press **Ctrl+C** in the terminal to stop

---

## ⚙️ How It Works Internally

```
[HC-SR04 x2] ──► [Arduino Uno] ──USB Serial──► [Python Script] ──► [OS Media Controls]
```

The Arduino reads distances from both sensors at 10Hz, applies a 500ms gesture cooldown to prevent accidental triggers, and smooths volume readings using a 5-sample moving average. Commands are sent as strings like `CMD:PLAY_PAUSE` over serial.

The Python script auto-detects the Arduino, parses incoming commands, and controls the OS using `pycaw` (direct Windows audio API) with fallbacks to keyboard media keys and PowerShell.

---

## 🔧 Tech Stack

`Arduino C++` · `Python` · `pyserial` · `pycaw` · `keyboard`

---

## 📄 License

Open-source under the [MIT License](LICENSE).
