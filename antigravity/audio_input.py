import sounddevice as sd
from scipy.io.wavfile import write
import os
import time

def record_audio(filename="input.wav", duration=5, fs=16000):
    print("\n🎤 Speak now... (5 seconds)")
    try:
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
        # Visual countdown
        for i in range(duration, 0, -1):
            print(f"{i}...", end=" ", flush=True)
            time.sleep(1)
        print("\n⏳ Processing...")
        sd.wait()
        write(filename, fs, recording)
        print(f"✅ Audio recorded: {filename}\n")
        return filename
    except Exception as e:
        print(f"❌ Recording Error: {e}")
        return None

def use_uploaded_file(path):
    if os.path.exists(path):
        print(f"✅ Using uploaded file: {path}\n")
        return path
    else:
        print("❌ File not found\n")
        return None
