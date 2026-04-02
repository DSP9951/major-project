import os
import sys

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from audio_input import record_audio, use_uploaded_file
from transcribe import transcribe_audio
from llm_refine import refine_text
from translate import choose_language, translate_text

def main():
    print("\n🚀 AntiGravity Modular Pipeline (AI-Powered)\n")
    print("1. 🎤 Speak (Record from Mic)")
    print("2. 📂 Upload Audio File")
    
    mode = input("\nSelect option (1 or 2): ").strip()
    
    audio_path = None

    if mode == "1":
        audio_path = record_audio()
    elif mode == "2":
        path = input("Enter full file path: ").strip()
        # Remove quotes if user pasted path with quotes
        path = path.replace('"', '').replace("'", "")
        audio_path = use_uploaded_file(path)
    else:
        print("❌ Invalid option. Exiting.")
        return

    if not audio_path:
        print("❌ No audio input available. Exiting.")
        return

    # Step 2: Transcription
    raw_text = transcribe_audio(audio_path)
    
    if not raw_text:
        print("❌ Transcription failed or empty. Exiting.")
        return

    # Step 3: AI Refinement
    refined_text = refine_text(raw_text)

    # Step 4: Language selection
    target_lang = choose_language()

    # Step 5: Translation
    translated = translate_text(refined_text, target_lang)
    
    print("✅ Process Complete.")

if __name__ == "__main__":
    main()
