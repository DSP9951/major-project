import warnings
warnings.filterwarnings("ignore")

import torch
import os
import librosa
import numpy as np
import time

import static_ffmpeg
static_ffmpeg.add_paths()

from pydub import AudioSegment, effects
from deep_translator import GoogleTranslator
from faster_whisper import WhisperModel


class VoiceBridgeProArchitect:
    def __init__(self):

        print("\n🧠 VOICEBRIDGE PRO (HIGH ACCURACY MODE - IRIS XE)")

        # -------------------------
        # CPU INT8 (Iris Xe Compatible)
        # -------------------------
        self.device = "cpu"
        self.compute_type = "int8"

        # 🔥 MEDIUM MODEL (5x Faster)
        model_size = "medium"

        print("🚀 Loading Whisper MEDIUM (CPU Optimization)...")

        self.asr_model = WhisperModel(
            model_size,
            device=self.device,
            compute_type=self.compute_type,
            cpu_threads=os.cpu_count()
        )

        # Warm-up
        self.asr_model.transcribe(np.zeros(16000, dtype=np.float32))
        print("✅ ASR Ready")

        # -------------------------
        # TRANSLATOR — Google Translate (fast, no local model needed)
        # -------------------------
        # Maps NLLB-style codes → Google Translate 2-letter codes
        self.nllb_to_google = {
            "tel_Telu": "te",
            "hin_Deva": "hi",
            "tam_Taml": "ta",
            "eng_Latn": "en",
            "fra_Latn": "fr",
            "spa_Latn": "es",
            "deu_Latn": "de",
            "jpn_Jpan": "ja",
            "ara_Arab": "ar",
            "te": "te",
            "hi": "hi",
            "en": "en",
        }

        self.id_to_lang = {
            "en": "ENGLISH",
            "te": "TELUGU"
        }

        print("✅ SYSTEM READY\n")

    # ---------------------------------------------------------
    # AUDIO PREPROCESSING (Improved)
    # ---------------------------------------------------------
    def preprocess_audio(self, input_path):
        try:
            audio = AudioSegment.from_file(input_path)

            # Noise cleanup
            audio = effects.normalize(audio)
            audio = audio.high_pass_filter(80)
            audio = audio.low_pass_filter(8000)

            # Whisper format
            audio = audio.set_frame_rate(16000)
            audio = audio.set_channels(1)
            audio = audio.set_sample_width(2)

            temp_path = input_path + "_processed.wav"
            audio.export(temp_path, format="wav")

            return temp_path

        except Exception as e:
            print("Preprocess error:", e)
            return input_path

    # ---------------------------------------------------------
    # LANGUAGE DETECTION (REAL)
    # ---------------------------------------------------------
    def detect_language(self, audio_path):
        try:
            audio_data, _ = librosa.load(audio_path, sr=16000, duration=5)

            _, info = self.asr_model.transcribe(
                audio_data,
                beam_size=3,
                temperature=0
            )

            return {
                "lang_id": info.language,
                "display_name": self.id_to_lang.get(info.language, info.language.upper()),
                "confidence": round(info.language_probability * 100, 2),
                "status": "success"
            }

        except Exception as e:
            return {"status": "error", "error": str(e)}

    # ---------------------------------------------------------
    # TRANSCRIPTION (HIGH ACCURACY)
    # ---------------------------------------------------------
    def transcribe_audio(self, audio_path, manual_lang=None, telugu_prompt=None):
        """
        HIGH ACCURACY TRANSCRIPTION
        Optimized for Telugu syllable-based language with full context
        """
        try:
            start_time = time.time()

            # ========================================
            # LANGUAGE LOCK - Force Telugu
            # ========================================
            lang_code = None
            if manual_lang:
                # Map common codes to Whisper format
                lang_map = {
                    "te": "te", "tel": "te", "tel_Telu": "te",
                    "hi": "hi", "hin": "hi", "hin_Deva": "hi",
                    "en": "en", "eng": "en", "eng_Latn": "en",
                    "ta": "ta", "tam": "ta", "tam_Taml": "ta"
                }
                lang_code = lang_map.get(manual_lang, manual_lang[:2])
            
            print(f"🔒 Language locked: {lang_code}")

            # ========================================
            # PROMPT BIAS - Telugu Context
            # ========================================
            initial_prompt = telugu_prompt
            if not initial_prompt:
                if lang_code == "te":
                    # Strong Telugu bias to prevent Hindi/Sanskrit mixing
                    initial_prompt = (
                        "This audio contains only Telugu conversational speech from India. "
                        "Do not output Hindi or Sanskrit words. "
                        "Prefer common spoken Telugu vocabulary. "
                        "Use natural Telugu phonemes and proper vowel marks."
                    )
                elif lang_code == "hi":
                    initial_prompt = "This is clear Hindi speech. Output proper Devanagari text with correct phonemes."
                elif lang_code == "ta":
                    initial_prompt = "This is clear Tamil speech. Output proper Tamil script with correct phonemes."
                elif lang_code == "en":
                    initial_prompt = "This is clear English speech."
            
            print(f"📝 Prompt bias: {initial_prompt[:50]}...")

            # ========================================
            # WHISPER DECODING FIX - High Accuracy
            # ========================================
            print("🎯 Transcribing with HIGH ACCURACY settings...")
            print("   - temperature: 0 (deterministic)")
            print("   - beam_size: 5 (explore alternatives)")
            print("   - best_of: 5 (pick best candidate)")
            print("   - condition_on_previous_text: True (context)")
            
            segments, info = self.asr_model.transcribe(
                audio_path,
                
                # ========================================
                # ACCURACY PRIORITY PARAMETERS
                # ========================================
                language=lang_code,                      # Force language (disable auto-detect)
                temperature=0,                           # Deterministic decoding (no randomness)
                beam_size=5,                             # Explore 5 alternative paths
                
                # Context and coherence
                condition_on_previous_text=True,         # Use previous text for context
                initial_prompt=initial_prompt,           # Telugu bias prompt
                
                # Quality thresholds
                compression_ratio_threshold=2.4,         # Detect repetitive output
                log_prob_threshold=-1.0,                 # Confidence threshold
                no_speech_threshold=0.3,                 # Silence detection
                
                # Accuracy over speed
                word_timestamps=False,                   # Faster, focus on accuracy
                vad_filter=True,                         # Remove silence
                
                # Output mode
                without_timestamps=False,                # Get segment info
            )

            # ========================================
            # OUTPUT MODE - Final Transcript Only
            # ========================================
            full_text = ""
            segment_count = 0
            
            for segment in segments:
                text = segment.text.strip()
                if text:
                    full_text += text + " "
                    segment_count += 1
            
            full_text = full_text.strip()
            
            elapsed = time.time() - start_time
            
            print(f"✅ Transcription complete:")
            print(f"   - Segments: {segment_count}")
            print(f"   - Language: {info.language}")
            print(f"   - Duration: {info.duration:.2f}s")
            print(f"   - Processing time: {elapsed:.2f}s")
            print(f"   - Text length: {len(full_text)} chars")

            return {
                "text": full_text,
                "detected_lang": info.language,
                "duration": info.duration,
                "segments": segment_count,
                "processing_time": elapsed
            }

        except Exception as e:
            print(f"❌ Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return {"text": "", "error": str(e)}

    # ---------------------------------------------------------
    # TRANSLATION
    # ---------------------------------------------------------
    def translate_text(self, text, target_code, src_lang_id="auto"):

        if not text.strip():
            return ""

        try:
            # Convert NLLB-style code to Google Translate code
            target_google = self.nllb_to_google.get(target_code, target_code[:2])
            
            if src_lang_id == "auto":
                src_google = "auto"
            else:
                src_google = self.nllb_to_google.get(src_lang_id, src_lang_id[:2])

            print(f"🌐 Translating: {src_google} → {target_google}")

            result = GoogleTranslator(
                source=src_google,
                target=target_google
            ).translate(text)

            print(f"✅ Translation done: {result[:80]}...")
            return result

        except Exception as e:
            print(f"❌ Translation error: {e}")
            return f"[Translation Error: {e}]"


# GLOBAL INSTANCE
arch_engine = VoiceBridgeProArchitect()
