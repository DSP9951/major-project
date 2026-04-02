import os
import sys
import traceback

# Add the current directory and backend directory to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
sys.path.append(os.path.join(BASE_DIR, 'backend'))

print("🚀 Initializing VoiceBridge Backend...")

try:
    # Import the app from backend.app
    from backend.app import app
    
    if __name__ == "__main__":
        print("🌍 API Server starting at http://127.0.0.1:5000")
        print("📝 Detailed logs will appear below:")
        print("-" * 40)
        # We set debug=False to avoid the double-loading of AI models
        # and reloader issues in some environments.
        app.run(debug=False, host="0.0.0.0", port=5000)

except Exception as e:
    print("\n❌ CRITICAL ERROR DURING STARTUP:")
    traceback.print_exc()
    print("\n" + "=" * 40)
    print("The backend failed to start.")
    print("Please ensure all requirements are installed: pip install -r requirements.txt")
    print("=" * 40)
    # This keeps the window open so the user can see the error
    input("\nPress ENTER to close this window...")
