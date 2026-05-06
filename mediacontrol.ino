/*
 * Media Control with Two Ultrasonic Sensors
 * Arduino Uno Project
 * 
 * Sensor 1 (Left): Playback Control
 *   - Distance < 10cm: Play/Pause
 *   - Distance 10-20cm: Next Track
 *   - Distance 20-30cm: Previous Track
 * 
 * Sensor 2 (Right): Volume Control
 *   - Distance controls volume (closer = louder)
 * 
 * Hardware Required:
 *   - Arduino Uno
 *   - 2x HC-SR04 Ultrasonic Sensors
 *   - USB Cable
 * 
 * Wiring:
 *   Sensor 1 (Playback):
 *     - VCC -> 5V
 *     - GND -> GND
 *     - TRIG -> Pin 2
 *     - ECHO -> Pin 3
 *   
 *   Sensor 2 (Volume):
 *     - VCC -> 5V
 *     - GND -> GND
 *     - TRIG -> Pin 4
 *     - ECHO -> Pin 5
 * 
 * Note: This version sends commands via Serial to a Python script
 */
const int TRIG_PIN_1 = 2;
const int ECHO_PIN_1 = 3;
const int TRIG_PIN_2 = 4;
const int ECHO_PIN_2 = 5;

const int PLAY_PAUSE_THRESHOLD = 10;
const int NEXT_TRACK_MIN = 10;
const int NEXT_TRACK_MAX = 20;
const int PREV_TRACK_MIN = 20;
const int PREV_TRACK_MAX = 30;
const int VOLUME_MIN_DIST = 5;
const int VOLUME_MAX_DIST = 30;

int lastVolumeLevel = -1;
unsigned long lastGestureTime = 0;
const unsigned long GESTURE_COOLDOWN = 500;
String lastGesture = "";

const int NUM_READINGS = 5;
int volumeReadings[NUM_READINGS];
int volumeReadIndex = 0;
int volumeTotal = 0;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN_1, OUTPUT);
  pinMode(ECHO_PIN_1, INPUT);
  pinMode(TRIG_PIN_2, OUTPUT);
  pinMode(ECHO_PIN_2, INPUT);
  
  for (int i = 0; i < NUM_READINGS; i++) {
    volumeReadings[i] = 0;
  }
  
  delay(1000);
  Serial.println("READY");
}

void loop() {
  long distance1 = getDistance(TRIG_PIN_1, ECHO_PIN_1);
  long distance2 = getDistance(TRIG_PIN_2, ECHO_PIN_2);
  
  handlePlaybackControl(distance1);
  handleVolumeControl(distance2);
  
  delay(100);
}

long getDistance(int trigPin, int echoPin) {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  
  long duration = pulseIn(echoPin, HIGH, 30000);
  long distance = duration * 0.034 / 2;
  
  if (distance == 0 || distance > 400) {
    return 400;
  }
  
  return distance;
}

void handlePlaybackControl(long distance) {
  unsigned long currentTime = millis();
  
  if (currentTime - lastGestureTime < GESTURE_COOLDOWN) {
    return;
  }
  
  String currentGesture = "";
  
  if (distance < PLAY_PAUSE_THRESHOLD) {
    currentGesture = "PLAY_PAUSE";
  } else if (distance >= NEXT_TRACK_MIN && distance < NEXT_TRACK_MAX) {
    currentGesture = "NEXT";
  } else if (distance >= PREV_TRACK_MIN && distance < PREV_TRACK_MAX) {
    currentGesture = "PREVIOUS";
  }
  
  if (currentGesture != "" && currentGesture != lastGesture) {
    executePlaybackCommand(currentGesture);
    lastGesture = currentGesture;
    lastGestureTime = currentTime;
  } else if (distance > PREV_TRACK_MAX) {
    lastGesture = "";
  }
}

void executePlaybackCommand(String command) {
  if (command == "PLAY_PAUSE") {
    Serial.println("CMD:PLAY_PAUSE");
  } else if (command == "NEXT") {
    Serial.println("CMD:NEXT");
  } else if (command == "PREVIOUS") {
    Serial.println("CMD:PREVIOUS");
  }
}

void handleVolumeControl(long distance) {
  volumeTotal = volumeTotal - volumeReadings[volumeReadIndex];
  volumeReadings[volumeReadIndex] = distance;
  volumeTotal = volumeTotal + volumeReadings[volumeReadIndex];
  volumeReadIndex = (volumeReadIndex + 1) % NUM_READINGS;
  
  int smoothedDistance = volumeTotal / NUM_READINGS;
  int volumeLevel = map(smoothedDistance, VOLUME_MIN_DIST, VOLUME_MAX_DIST, 10, 0);
  volumeLevel = constrain(volumeLevel, 0, 10);
  
  if (abs(volumeLevel - lastVolumeLevel) >= 1) {
    adjustVolume(volumeLevel, lastVolumeLevel);
    lastVolumeLevel = volumeLevel;
  }
}

void adjustVolume(int newLevel, int oldLevel) {
  if (newLevel > oldLevel) {
    int steps = newLevel - oldLevel;
    for (int i = 0; i < steps; i++) {
      Serial.println("CMD:VOLUME_UP");
      delay(50);
    }
  } else if (newLevel < oldLevel) {
    int steps = oldLevel - newLevel;
    for (int i = 0; i < steps; i++) {
      Serial.println("CMD:VOLUME_DOWN");
      delay(50);
    }
  }
}
