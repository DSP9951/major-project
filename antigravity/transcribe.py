from faster_whisper import WhisperModel
import os
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")

# Initialize Whisper model (using 'base' for speed, 'int8' for efficiency)
print("Loading Whisper Model... (base/int8)")
try:
    model = WhisperModel("base", compute_type="int8")
    print("Whisper Model Loaded.\n")
except Exception as e:
    print(f"Error loading Whisper: {e}")
    model = None

def transcribe_audio(audio_path):
    if not model:
        print("❌ Whisper model not loaded.")
        return ""
        
    print(f"Versioning audio: {audio_path}")
    if not os.path.exists(audio_path):
        print("❌ Audio file not found for transcription.")
        return ""

    try:
        segments, _ = model.transcribe(audio_path)
        
        text = ""
        for seg in segments:
            text += seg.text
            
        print("\n📝 Transcription Result:")
        print("-" * 30)
        print(text.strip())
        print("-" * 30 + "\n")
        return text.strip()
        
    except Exception as e:
        print(f"❌ Transcription Error: {e}")
        return ""
