# 🔍 Live Mode Troubleshooting Guide

## Quick Diagnostic Test

**Open this page first:**
http://localhost:8080/debug_live.html

This will test all 4 critical components:
1. ✅ Microphone Access
2. ✅ WebSocket Connection  
3. ✅ Audio Recording
4. ✅ Server Communication

Run each test in order. The page will show PASS/FAIL for each.

---

## ✅ Our Implementation Already Handles Common Issues

### Issue 1: Microphone Permission ✅ SOLVED
**Problem**: Browser blocks microphone
**Our Solution**:
- Using `localhost:8080` (not file://)
- Proper `getUserMedia()` call
- Error handling with user-friendly messages

### Issue 2: Audio Format ✅ SOLVED
**Problem**: Browser sends WebM, Whisper needs WAV
**Our Solution**:
```python
# backend/app_live.py line 50
subprocess.run([
    "ffmpeg",
    "-i", chunk_webm,
    "-ac", "1",        # Mono
    "-ar", "16000",    # 16kHz
    chunk_wav
])
```

### Issue 3: Chunk Size ✅ SOLVED
**Problem**: Chunks too small (<0.5s) get ignored
**Our Solution**:
```javascript
// frontend/js/live.js
mediaRecorder.start(2000);  // 2-second chunks
```

### Issue 4: FFmpeg Missing ✅ SOLVED
**Problem**: FFmpeg not installed
**Our Solution**:
```python
# backend/app_live.py line 7
import static_ffmpeg
static_ffmpeg.add_paths()  # Auto-installs FFmpeg
```

---

## 🐛 If Something Still Doesn't Work

### Test 1: Check Browser Console
1. Open http://localhost:8080/live.html
2. Press **F12** → Console tab
3. Click "Start Live Transcription"
4. Look for errors

**Expected Output:**
```
✅ [DEBUG] WebSocket connected
🎤 [DEBUG] Requesting microphone access...
✅ [DEBUG] Microphone access granted!
📦 [DEBUG] Audio chunk received: 45678 bytes
📤 [DEBUG] Sending chunk to server...
📝 [DEBUG] Transcription received: {...}
```

**Common Errors:**

| Error | Meaning | Fix |
|-------|---------|-----|
| `NotAllowedError` | Mic blocked | Click 🔒 → Allow microphone |
| `NotReadableError` | Mic in use | Close other apps using mic |
| `WebSocket connection failed` | Backend not running | Run `start_live.bat` |
| `404 Not Found` | Wrong URL | Use `localhost:8080` not `127.0.0.1:8080` |

### Test 2: Check Backend Terminal
Look for these messages:

**Expected:**
```
✅ FFmpeg loaded from static-ffmpeg (v8.0.1)
🚀 WebSocket server initialized
✅ Client connected: abc123
📥 Received audio chunk from abc123...
🔄 Converting .webm → 16kHz mono WAV...
✅ Audio conversion successful
🎙️ Transcribing...
📝 Transcribed: నేను ఈరోజు...
```

**If you see:**
```
⚠️ FFmpeg conversion failed
```
→ FFmpeg issue. Run: `pip install static-ffmpeg`

```
❌ Error processing chunk
```
→ Check error message. Usually audio format or Whisper issue.

### Test 3: Verify WebSocket Connection
Open browser console and run:
```javascript
const socket = io('http://127.0.0.1:5000');
socket.on('connect', () => console.log('Connected!'));
```

**If nothing prints:**
- Backend not running
- Port 5000 blocked
- CORS issue

### Test 4: Test Microphone Manually
In browser console:
```javascript
navigator.mediaDevices.getUserMedia({ audio: true })
  .then(stream => {
    console.log('✅ Mic works!', stream.getAudioTracks());
    stream.getTracks().forEach(t => t.stop());
  })
  .catch(err => console.error('❌ Mic error:', err));
```

### Test 5: Check FFmpeg
In terminal:
```bash
.venv\Scripts\python.exe -c "import static_ffmpeg; static_ffmpeg.add_paths(); import subprocess; subprocess.run(['ffmpeg', '-version'])"
```

Should show FFmpeg version. If not, reinstall:
```bash
.venv\Scripts\pip.exe install --force-reinstall static-ffmpeg
```

---

## 📊 System Requirements Checklist

- [x] **Python 3.8+** (check: `python --version`)
- [x] **Flask-SocketIO installed** (check: `pip list | grep flask-socketio`)
- [x] **static-ffmpeg installed** (check: `pip list | grep static-ffmpeg`)
- [x] **Modern browser** (Chrome 90+, Firefox 88+, Edge 90+)
- [x] **Localhost server** (not file://)
- [x] **Port 5000 available** (not blocked by firewall)
- [x] **Port 8080 available** (for frontend)

---

## 🎯 Step-by-Step Debugging Process

### Step 1: Verify Backend is Running
```bash
# Should see these processes
tasklist | findstr python.exe
```

Expected: 2 Python processes (backend + frontend server)

### Step 2: Test Backend API
Open: http://127.0.0.1:5000

Should return:
```json
{
  "status": "running",
  "service": "AntiGravity Live Transcription API",
  "websocket": "enabled"
}
```

### Step 3: Test Frontend Server
Open: http://localhost:8080

Should show AntiGravity home page.

### Step 4: Test Live Page
Open: http://localhost:8080/live.html

Should show "Live Transcription Mode" page.

### Step 5: Test Microphone
Click "Start Live Transcription"
- Browser should ask for mic permission
- Status should change to "Live - Listening..."
- Caption container should appear at bottom

### Step 6: Test Audio Streaming
Speak for 3 seconds
- After ~5 seconds, captions should appear
- Check browser console for debug messages
- Check backend terminal for processing logs

---

## 🔥 Most Common Issues (90% of Problems)

### Issue: "Nothing happens when I click Start"
**Cause**: JavaScript error
**Fix**: Open F12 console, look for red errors

### Issue: "Microphone permission denied"
**Cause**: Browser blocked mic
**Fix**: Click 🔒 in address bar → Site settings → Microphone → Allow

### Issue: "WebSocket disconnected"
**Cause**: Backend crashed or not running
**Fix**: Restart `start_live.bat`, check terminal for errors

### Issue: "No captions appear"
**Cause**: Audio not reaching backend OR Whisper failing
**Fix**: 
1. Check browser console for "Sending chunk to server"
2. Check backend terminal for "Received audio chunk"
3. If chunk received but no transcription, check Whisper logs

### Issue: "Captions are gibberish"
**Cause**: Poor audio quality or wrong language
**Fix**:
1. Speak louder and clearer
2. Reduce background noise
3. Verify language is set to 'te' (Telugu)

---

## 🧪 Quick Sanity Test

Run this in backend terminal:
```python
python
>>> from models import arch_engine
>>> result = arch_engine.transcribe_audio("test.wav", manual_lang="te")
>>> print(result)
```

If this works → Backend OK
If this fails → Whisper/model issue

---

## 📞 Emergency Fallback

If live mode completely fails, you still have:
1. **Standard mode**: `start.bat` → Record → Upload → Transcribe
2. **File upload**: Works without microphone
3. **Diagnostics page**: http://localhost:8080/diagnostics.html

The standard mode is more stable and easier to demo!

---

## ✅ Success Indicators

Your system is working if you see:

**Browser Console:**
```
✅ WebSocket connected
🎤 Microphone access granted
📦 Audio chunk received: 45678 bytes
📤 Sending chunk to server
📝 Transcription received: {...}
```

**Backend Terminal:**
```
✅ Client connected
📥 Received audio chunk
✅ Audio conversion successful
📝 Transcribed: [Telugu text]
```

**On Screen:**
- Status: "🔴 Live - Listening..."
- Captions appearing at bottom
- Text is meaningful Telugu (not repetitions)

**If all 3 are working → SUCCESS! 🎉**
