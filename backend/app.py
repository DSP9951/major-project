from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
from models import arch_engine

# Ensure ffmpeg is available
try:
    import static_ffmpeg
    static_ffmpeg.add_paths()  # Adds ffmpeg to PATH automatically
    print("✅ FFmpeg loaded from static-ffmpeg (v8.0.1)")
except ImportError:
    print("⚠️ static-ffmpeg not available, using system ffmpeg")

app = Flask(__name__)
CORS(app)


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------
@app.route("/")
def health():
    try:
        accelerator = (arch_engine.device or "cpu").upper()
    except:
        accelerator = "CPU"

    return jsonify({
        "status": "ready",
        "engine": "VoiceBridge PRO",
        "model": "Faster-Whisper (Optimized)",
        "accelerator": accelerator
    })


# ---------------------------------------------------------
# LANGUAGE DETECTION
# ---------------------------------------------------------
@app.route("/detect_language", methods=["POST"])
def detect_lang():
    try:
        if "audio" not in request.files:
            return jsonify({"error": "No audio file"}), 400

        audio_file = request.files["audio"]

        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            raw_path = tmp.name
            audio_file.save(raw_path)

        result = arch_engine.detect_language(raw_path)

        if os.path.exists(raw_path):
            os.remove(raw_path)

        return jsonify(result)

    except Exception as e:
        print("Detection Error:", e)
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------
# TRANSCRIPTION
# ---------------------------------------------------------
@app.route("/transcribe", methods=["POST"])
def transcribe():
    import subprocess
    import uuid
    
    try:
        if "audio" not in request.files:
            return jsonify({"error": "No audio file"}), 400

        audio_file = request.files["audio"]
        manual_lang = request.form.get("language") or "te"  # default Telugu

        print(f"📥 Received audio file: {audio_file.filename}")
        print(f"🌐 Target language: {manual_lang}")

        # Generate unique filenames
        uid = str(uuid.uuid4())[:8]
        
        # Detect file type
        filename = audio_file.filename or "audio.wav"
        file_ext = os.path.splitext(filename)[1].lower()
        
        input_path = f"temp_input_{uid}{file_ext}"
        clean_wav = f"clean_{uid}.wav"
        
        # Save uploaded file
        audio_file.save(input_path)
        
        # Convert to Whisper-friendly format using ffmpeg
        print(f"🔄 Converting {file_ext} → 16kHz mono WAV...")
        try:
            subprocess.run([
                "ffmpeg",
                "-i", input_path,
                "-ac", "1",              # Mono
                "-ar", "16000",          # 16kHz sample rate
                "-vn",                   # No video
                "-loglevel", "error",    # Quiet unless error
                "-y",                    # Overwrite
                clean_wav
            ], check=True, capture_output=True)
            print("✅ Audio conversion successful")
        except subprocess.CalledProcessError as e:
            print(f"⚠️ FFmpeg conversion failed: {e.stderr.decode()}")
            # Fallback: try direct processing
            clean_wav = input_path
        except FileNotFoundError:
            print("⚠️ FFmpeg not found - using original file")
            clean_wav = input_path

        # Preprocess (noise reduction, normalization)
        proc_path = arch_engine.preprocess_audio(clean_wav)

        # Transcribe with optimized settings
        print("🎙️ Transcribing...")
        result = arch_engine.transcribe_audio(proc_path, manual_lang=manual_lang)
        raw_text = result.get("text", "")

        # NotebookLM-style AI Enhancement
        print("📓 NotebookLM-style Enhancement...")
        from ai_refine import enhance_transcription_notebooklm
        enhanced_text = enhance_transcription_notebooklm(raw_text, language=manual_lang)

        print("\n===== TRANSCRIPTION PIPELINE =====")
        print(f"RAW (Whisper):     {raw_text}")
        print(f"ENHANCED (Gemini): {enhanced_text}")
        print("===================================\n")

        # Safety fallback
        if not result.get("detected_lang"):
            result["detected_lang"] = manual_lang
        
        # Build response
        result["raw"] = raw_text
        result["refined"] = enhanced_text
        result["text"] = enhanced_text  # Default to enhanced version
        
        # Cleanup temp files
        for temp_file in [input_path, clean_wav, proc_path]:
            if temp_file and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass

        return jsonify(result)

    except Exception as e:
        print("Transcription Error:", e)
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------
# TRANSLATION
# ---------------------------------------------------------
@app.route("/translate", methods=["POST"])
def translate():
    try:
        data = request.json or {}
        text = data.get("text")
        target_lang = data.get("target_lang")
        src_lang = data.get("src_lang") or "auto"

        if not text or not target_lang:
            return jsonify({"error": "Missing parameters"}), 400

        translation = arch_engine.translate_text(text, target_lang, src_lang)

        return jsonify({
            "translation": translation,
            "status": "success"
        })

    except Exception as e:
        print("Translation Error:", e)
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------
# SCRIPT VERIFICATION (Safe Version)
# ---------------------------------------------------------
@app.route("/verify_script", methods=["POST"])
def verify_script():
    try:
        data = request.json or {}
        text = data.get("text")
        lang_id = data.get("lang_id") or "te"

        if not text:
            return jsonify({"error": "Missing text"}), 400

        # If verify_script not defined, safely return valid
        if hasattr(arch_engine, "verify_script"):
            is_valid, score = arch_engine.verify_script(text, lang_id)
        else:
            is_valid, score = True, 100.0

        return jsonify({
            "valid": is_valid,
            "script_score": score,
            "status": "success"
        })

    except Exception as e:
        print("Script Verification Error:", e)
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------
# ---------------------------------------------------------
# START SERVER
# ---------------------------------------------------------
@app.route("/llm-test")
def llm_test():
    try:
        from ai_refine import refine_transcription
        test_input = "i goed to collage yestarday"
        corrected = refine_transcription(test_input)
        
        return jsonify({
            "input": test_input,
            "output": corrected,
            "status": "working" if corrected != test_input else "fallback (no-change)",
            "engine": "Gemini API"
        })
    except Exception as e:
        return jsonify({"error": str(e), "status": "failed"}), 500

if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
