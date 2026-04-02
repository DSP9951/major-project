from deep_translator import GoogleTranslator

def choose_language():
    print("\n🌐 Choose Target Language:")
    print("1. Telugu (te)")
    print("2. Hindi (hi)")
    print("3. English (en)")
    print("4. Tamil (ta)")
    print("5. Spanish (es)")
    print("6. French (fr)")

    choice = input("\nEnter number (default English): ").strip()

    languages = {
        "1": "te",
        "2": "hi",
        "3": "en",
        "4": "ta",
        "5": "es",
        "6": "fr"
    }

    selected = languages.get(choice, "en")
    print(f"👉 Selected Language Code: {selected}\n")
    return selected


def translate_text(text, target_lang):
    if not text:
        return ""
        
    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(text)

        print("\n✨ Translated Text:")
        print("=" * 30)
        print(translated)
        print("=" * 30 + "\n")
        return translated
    except Exception as e:
        print(f"❌ Translation Error: {e}")
        return text
