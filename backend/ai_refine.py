import google.generativeai as genai
import os

# Using the key provided earlier
API_KEY = "AIzaSyDBKtdkQSoC8Q-WRbKT4zTNCeH_7CwRmhE"
genai.configure(api_key=API_KEY)

# Try models in order (fast/latest -> stable -> legacy -> new-preview)
MODEL_CANDIDATES = [
    "gemini-1.5-flash", 
    "gemini-1.5-pro",
    "gemini-pro",
    "gemini-1.0-pro",
    "gemini-2.0-flash-exp" # Experimental fallback
]

_current_model = None

def load_model():
    global _current_model
    if _current_model:
        return _current_model

    print("\n🔍 Finding improved Gemini model...")
    for name in MODEL_CANDIDATES:
        try:
            print(f"👉 Testing: {name}...")
            model = genai.GenerativeModel(name)
            # Create a test generation to confirm access
            model.generate_content("Ping") 
            print(f"✅ Active Model: {name}")
            _current_model = model
            return model
        except Exception as e:
            print(f"⚠️ {name} unavailable: {str(e)[:50]}...")

    print("❌ Critical: No suitable Gemini models found. LLM disabled.")
    return None

def refine_transcription(text):
    if not text: return ""

    model = load_model()
    if not model:
        return text

    print(f"\n🧠 AI Processing: '{text[:30]}...'")
    try:
        prompt = (
            f"You are an expert transcriber. Correct the following text for grammar, "
            f"spelling, and context. Use natural language. "
            f"Return ONLY the corrected text, nothing else.\n\n"
            f"Original: {text}"
        )
        
        response = model.generate_content(prompt)
        corrected = response.text.strip()
        
        print(f"✨ Refined: {corrected}\n")
        return corrected
        
    except Exception as e:
        print(f"⚠️ LLM Runtime Error: {e}")
        return text


def refine_transcription_telugu(text):
    """
    Telugu-specific correction pass (MANDATORY for hybrid architecture)
    Fixes common phonetic confusions in Telugu ASR output
    """
    if not text: return ""

    model = load_model()
    if not model:
        return text

    print(f"\n🎯 Telugu Correction: '{text[:40]}...'")
    try:
        prompt = (
            f"You are a Telugu language expert. Convert this rough Telugu phonetic transcript into natural Telugu.\n\n"
            f"Fix common consonant confusions:\n"
            f"- డు/టు (retroflex vs dental)\n"
            f"- ళ/ల (lateral confusion)\n"
            f"- ణ/న (nasal confusion)\n"
            f"- శ/స/ష (sibilant confusion)\n"
            f"- ఖ/క (aspiration)\n"
            f"- ఆ/అ (vowel length)\n\n"
            f"Rules:\n"
            f"1. Output natural conversational Telugu\n"
            f"2. Fix spelling and grammar\n"
            f"3. Do NOT translate to English\n"
            f"4. Do NOT add extra words\n"
            f"5. Preserve the original meaning\n\n"
            f"Input: {text}\n\n"
            f"Output only the corrected Telugu sentence:"
        )
        
        response = model.generate_content(prompt)
        corrected = response.text.strip()
        
        # Remove any English explanations or quotes
        if corrected.startswith('"') and corrected.endswith('"'):
            corrected = corrected[1:-1]
        
        print(f"✨ Telugu Corrected: {corrected}\n")
        return corrected
        
    except Exception as e:
        print(f"⚠️ Telugu LLM Error: {e}")
        return text


def enhance_transcription_notebooklm(text, language="te"):
    """
    NotebookLM-style intelligent transcription enhancement
    WITH BULLETPROOF TELUGU ENFORCEMENT
    """
    if not text: return ""

    model = load_model()
    if not model:
        return text

    print(f"\n📓 NotebookLM Enhancement: '{text[:40]}...'")
    print(f"🌐 Target Language: {language}")
    
    # ========================================
    # SCENARIO 1: Detect Input Language
    # ========================================
    has_telugu = any('\u0C00' <= char <= '\u0C7F' for char in text)
    has_hindi = any('\u0900' <= char <= '\u097F' for char in text)
    has_tamil = any('\u0B80' <= char <= '\u0BFF' for char in text)
    has_english = any('a' <= char.lower() <= 'z' for char in text)
    
    input_lang = "unknown"
    if has_telugu:
        input_lang = "Telugu"
    elif has_hindi:
        input_lang = "Hindi"
    elif has_tamil:
        input_lang = "Tamil"
    elif has_english:
        input_lang = "English"
    
    print(f"🔍 Detected input script: {input_lang}")
    
    if language == "te" and input_lang == "Hindi":
        print("⚠️ WARNING: Whisper returned Hindi instead of Telugu!")
        print("🔄 Will force Telugu output...")
    
    # Language-specific configuration
    lang_config = {
        "te": {
            "name": "Telugu",
            "script": "Telugu script (Unicode 0C00-0C7F)",
            "chars": "అ ఆ ఇ ఈ ఉ ఊ ఋ ౠ ఎ ఏ ఐ ఒ ఓ ఔ క ఖ గ ఘ ఙ చ ఛ జ ఝ ఞ ట ఠ డ ఢ ణ త థ ద ధ న ప ఫ బ భ మ య ర ల వ శ ష స హ ళ",
            "example": "నేను ఈరోజు కాలేజీకి వెళ్తున్నాను",
        },
        "hi": {
            "name": "Hindi",
            "script": "Devanagari (Unicode 0900-097F)",
            "chars": "अ आ इ ई उ ऊ ऋ ॠ ए ऐ ओ औ क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह",
            "example": "मैं आज कॉलेज जा रहा हूँ",
        },
        "ta": {
            "name": "Tamil",
            "script": "Tamil script (Unicode 0B80-0BFF)",
            "chars": "அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன",
            "example": "நான் இன்று கல்லூரிக்கு செல்கிறேன்",
        },
        "en": {
            "name": "English",
            "script": "Latin alphabet",
            "chars": "A B C D E F G H I J K L M N O P Q R S T U V W X Y Z",
            "example": "I am going to college today",
        }
    }
    
    config = lang_config.get(language, lang_config["te"])
    
    # ========================================
    # SCENARIO 2: Try Primary Prompt (Strong)
    # ========================================
    max_retries = 3
    for attempt in range(max_retries):
        try:
            if attempt == 0:
                print(f"🎯 Attempt {attempt + 1}: Primary prompt...")
                prompt = f"""You are a transcription AI. You MUST output in {config['name']} script ONLY.

CRITICAL RULES:
1. Output language: {config['name']} ({config['script']})
2. Use ONLY these characters: {config['chars']}
3. Example format: {config['example']}
4. If input is in wrong language, TRANSLATE it to {config['name']}

Input text (may be wrong language):
{text}

MANDATORY: Output ONLY in {config['name']} script. No other language. No explanations.

{config['name']} output:"""
            
            elif attempt == 1:
                print(f"🎯 Attempt {attempt + 1}: Stronger enforcement...")
                prompt = f"""CRITICAL: You MUST use {config['name']} script ({config['script']}) ONLY.

Available characters: {config['chars']}

Input: {text}

Task: Convert to natural {config['name']}. Use ONLY {config['name']} characters.

DO NOT use Hindi, English, Tamil, or any other script.

{config['name']} output:"""
            
            else:  # attempt == 2
                print(f"🎯 Attempt {attempt + 1}: Maximum enforcement...")
                if language == "te":
                    prompt = f"""You are translating to Telugu.

Input: {text}

Output in Telugu script (అ ఆ ఇ ఈ ఉ ఊ క ఖ గ ఘ etc.) ONLY.

Telugu:"""
                elif language == "hi":
                    prompt = f"""You are translating to Hindi.

Input: {text}

Output in Devanagari (अ आ इ ई उ ऊ क ख ग घ etc.) ONLY.

Hindi:"""
                else:
                    prompt = f"Translate to {config['name']}: {text}"
            
            response = model.generate_content(prompt)
            enhanced = response.text.strip()
            
            # Clean formatting
            enhanced = enhanced.replace('**', '').replace('*', '')
            enhanced = enhanced.strip('"').strip("'").strip('`')
            
            # ========================================
            # SCENARIO 3: Verify Output Language
            # ========================================
            output_has_telugu = any('\u0C00' <= char <= '\u0C7F' for char in enhanced)
            output_has_hindi = any('\u0900' <= char <= '\u097F' for char in enhanced)
            output_has_tamil = any('\u0B80' <= char <= '\u0BFF' for char in enhanced)
            
            output_lang = "unknown"
            if output_has_telugu:
                output_lang = "Telugu"
            elif output_has_hindi:
                output_lang = "Hindi"
            elif output_has_tamil:
                output_lang = "Tamil"
            else:
                output_lang = "English/Other"
            
            print(f"📝 LLM returned: {output_lang} script")
            
            # Check if output matches target
            if language == "te" and output_has_telugu:
                print(f"✅ SUCCESS: Got Telugu output!")
                print(f"✨ Enhanced: {enhanced}\n")
                return enhanced
            elif language == "hi" and output_has_hindi:
                print(f"✅ SUCCESS: Got Hindi output!")
                print(f"✨ Enhanced: {enhanced}\n")
                return enhanced
            elif language == "ta" and output_has_tamil:
                print(f"✅ SUCCESS: Got Tamil output!")
                print(f"✨ Enhanced: {enhanced}\n")
                return enhanced
            elif language == "en" and not (output_has_telugu or output_has_hindi or output_has_tamil):
                print(f"✅ SUCCESS: Got English output!")
                print(f"✨ Enhanced: {enhanced}\n")
                return enhanced
            else:
                print(f"❌ FAILED: Got {output_lang} but wanted {config['name']}")
                if attempt < max_retries - 1:
                    print(f"🔄 Retrying with stronger prompt...")
                    continue
                else:
                    print(f"⚠️ All retries exhausted, using fallback...")
                    
        except Exception as e:
            print(f"⚠️ Attempt {attempt + 1} error: {e}")
            if attempt < max_retries - 1:
                continue
    
    # ========================================
    # SCENARIO 4: Fallback - Return Original
    # ========================================
    print(f"⚠️ FALLBACK: Returning original text")
    return text
