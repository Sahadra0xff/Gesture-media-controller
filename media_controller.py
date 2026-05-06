"""
Media Controller - Python Script
Receives commands from Arduino via Serial and controls system media

Requirements:
    pip install pyserial pycaw comtypes keyboard

Usage:
    1. Upload the Arduino sketch to your Arduino Uno
    2. Close Arduino IDE Serial Monitor
    3. Run this script: python media_controller.py
    4. The script will auto-detect the Arduino COM port
"""
import serial
import serial.tools.list_ports
import time
import sys

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False
    print("⚠ Warning: 'keyboard' module not found. Install with: pip install keyboard")

try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_AVAILABLE = True
except ImportError:
    PYCAW_AVAILABLE = False
    print("⚠ Warning: 'pycaw' not found. Install with: pip install pycaw comtypes")

class MediaController:
    def __init__(self):
        self.arduino = None
        self.volume_interface = None
        self.use_nircmd = False
        self.setup_volume_control()
        
    def setup_volume_control(self):
        if PYCAW_AVAILABLE:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self.volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
                print("✓ Volume control initialized (pycaw - Direct Audio API)")
                return
            except Exception as e:
                print(f"⚠ pycaw initialization failed: {e}")
        
        if KEYBOARD_AVAILABLE:
            print("✓ Volume control using keyboard media keys")
            return
        
        print("✓ Volume control using PowerShell commands")
        print("  Note: This may be slower but should work")
    
    def find_arduino(self):
        print("\n🔍 Searching for Arduino...")
        ports = serial.tools.list_ports.comports()
        
        for port in ports:
            if 'Arduino' in port.description or 'CH340' in port.description or 'USB Serial' in port.description:
                print(f"✓ Found potential Arduino on {port.device}: {port.description}")
                try:
                    ser = serial.Serial(port.device, 9600, timeout=2)
                    time.sleep(2)
                    
                    start_time = time.time()
                    while time.time() - start_time < 5:
                        if ser.in_waiting > 0:
                            line = ser.readline().decode('utf-8').strip()
                            if line == "READY":
                                print(f"✓ Arduino ready on {port.device}")
                                return ser
                    ser.close()
                except Exception as e:
                    print(f"  Failed to connect: {e}")
        
        print("\n❌ Could not auto-detect Arduino. Available ports:")
        for port in ports:
            print(f"  - {port.device}: {port.description}")
        return None
    
    def connect(self, port=None):
        if port:
            try:
                self.arduino = serial.Serial(port, 9600, timeout=2)
                time.sleep(2)
                print(f"✓ Connected to Arduino on {port}")
                return True
            except Exception as e:
                print(f"❌ Failed to connect to {port}: {e}")
                return False
        else:
            self.arduino = self.find_arduino()
            return self.arduino is not None
    
    def execute_command(self, command):
        try:
            if command == "PLAY_PAUSE":
                print("▶️  Play/Pause")
                self.send_media_key('play/pause media')
                
            elif command == "NEXT":
                print("⏭️  Next Track")
                self.send_media_key('next track')
                
            elif command == "PREVIOUS":
                print("⏮️  Previous Track")
                self.send_media_key('previous track')
                
            elif command == "VOLUME_UP":
                self.volume_up()
                    
            elif command == "VOLUME_DOWN":
                self.volume_down()
                    
        except Exception as e:
            print(f"⚠ Error executing command '{command}': {e}")
    
    def send_media_key(self, key):
        if KEYBOARD_AVAILABLE:
            keyboard.press_and_release(key)
        else:
            import subprocess
            key_map = {
                'play/pause media': '(New-Object -com wscript.shell).SendKeys([char]179)',
                'next track': '(New-Object -com wscript.shell).SendKeys([char]176)',
                'previous track': '(New-Object -com wscript.shell).SendKeys([char]177)'
            }
            if key in key_map:
                subprocess.run(['powershell', '-Command', key_map[key]], 
                             capture_output=True, creationflags=0x08000000)
    
    def volume_up(self):
        try:
            if self.volume_interface:
                current_volume = self.volume_interface.GetMasterVolumeLevelScalar()
                new_volume = min(1.0, current_volume + 0.02)
                self.volume_interface.SetMasterVolumeLevelScalar(new_volume, None)
                print(f"🔊 Volume: {int(new_volume * 100)}%")
                return
        except Exception as e:
            print(f"⚠ pycaw volume up failed: {e}")
        
        try:
            if KEYBOARD_AVAILABLE:
                keyboard.press_and_release('volume up')
                return
        except Exception as e:
            print(f"⚠ keyboard volume up failed: {e}")
        
        try:
            import subprocess
            subprocess.run(['powershell', '-Command', 
                          '(New-Object -com wscript.shell).SendKeys([char]175)'],
                         capture_output=True, creationflags=0x08000000)
        except Exception as e:
            print(f"⚠ PowerShell volume up failed: {e}")
    
    def volume_down(self):
        try:
            if self.volume_interface:
                current_volume = self.volume_interface.GetMasterVolumeLevelScalar()
                new_volume = max(0.0, current_volume - 0.02)
                self.volume_interface.SetMasterVolumeLevelScalar(new_volume, None)
                print(f"🔉 Volume: {int(new_volume * 100)}%")
                return
        except Exception as e:
            print(f"⚠ pycaw volume down failed: {e}")
        
        try:
            if KEYBOARD_AVAILABLE:
                keyboard.press_and_release('volume down')
                return
        except Exception as e:
            print(f"⚠ keyboard volume down failed: {e}")
        
        try:
            import subprocess
            subprocess.run(['powershell', '-Command', 
                          '(New-Object -com wscript.shell).SendKeys([char]174)'],
                         capture_output=True, creationflags=0x08000000)
        except Exception as e:
            print(f"⚠ PowerShell volume down failed: {e}")
    
    def run(self):
        print("\n" + "="*50)
        print("🎮 MEDIA CONTROLLER ACTIVE")
        print("="*50)
        print("\n📡 Listening for commands from Arduino...")
        print("   Press Ctrl+C to stop\n")
        
        try:
            while True:
                if self.arduino and self.arduino.in_waiting > 0:
                    line = self.arduino.readline().decode('utf-8').strip()
                    
                    if line.startswith("CMD:"):
                        command = line.replace("CMD:", "")
                        self.execute_command(command)
                    elif line:
                        print(f"📟 Arduino: {line}")
                        
        except KeyboardInterrupt:
            print("\n\n👋 Stopping media controller...")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        finally:
            if self.arduino:
                self.arduino.close()
                print("✓ Arduino connection closed")

def main():
    print("="*50)
    print("     ARDUINO MEDIA CONTROLLER")
    print("="*50)
    
    controller = MediaController()
    
    if not controller.connect():
        print("\n⚠ Could not find Arduino automatically.")
        port = input("\nEnter COM port manually (e.g., COM3) or press Enter to exit: ").strip()
        if port:
            if not controller.connect(port):
                return
        else:
            return
    
    controller.run()

if __name__ == "__main__":
    main()
