import google.generativeai as genai
import os

# Hardcoded for now as per previous instructions, moving to env var recommended for production
API_KEY = "AIzaSyDBKtdkQSoC8Q-WRbKT4zTNCeH_7CwRmhE"

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

def refine_text(text):
    if not text: return ""
    
    print("\n🧠 AI Understanding & Correction...")
    try:
        # Prompt engineering for correction
        prompt = (
            f"Please correct the following speech transcription for grammar, "
            f"spelling, and context. Keep the original meaning and tone. "
            f"Do not add any conversational filler. Just the corrected text.\n\n"
            f"Original: {text}"
        )
        
        response = model.generate_content(prompt)
        corrected = response.text.strip()
        
        print(f"✨ Refined: {corrected}\n")
        return corrected
        
    except Exception as e:
        print(f"⚠️ LLM Error (Skipping refinement): {e}")
        return text
