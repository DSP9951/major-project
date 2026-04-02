# VoiceBridge PRO | High-Accuracy Multilingual Pipeline 🎙️🌏

VoiceBridge PRO is an enterprise-grade speech intelligence system designed for high-accuracy transcription and translation of Indic and International languages. It features a dual-stage neural pipeline that decouples Automatic Speech Recognition (ASR) from Machine Translation (MT) to ensure the highest semantic fidelity.

## 📁 Project Architecture

```text
major-project/
├── backend/            # Python Flask Intelligence API
│   ├── app.py         # REST Endpoints (Detect, Transcribe, Translate)
│   └── models.py      # Core AI Architect (Faster-Whisper & NLLB-200)
├── frontend/           # High-End Glassmorphic UI
│   ├── index.html     # Pipeline Workspace
│   ├── style.css      # Premium Design System
│   └── base_stable_v5.js # Stable Execution Engine (Polling-enabled)
├── DATASETS.md         # Recommended datasets for Indic/Asian fine-tuning
├── run.py              # Backend Controller
└── start.bat           # One-Click Unified Launcher
```

## 🛠️ Key Pipeline Features (Build Specification)

### 1. Advanced Audio Interface
- **Live Recording**: High-fidelity capture via WebAudio API.
- **Audio Upload**: Parallel processing support for deep file analysis.

### 2. Intelligent Detection & Disambiguation
- **Accurate Detection**: 99+ language identification with confidence scoring.
- **Script Locking (Language-Locking)**: Prevents "code-switching" artifacts by locking the decoder to a specific native script.
- **Hindustani Discriminator**: Neural marker check to distinguish between Hindi (Devanagari) and Urdu (Nastaliq) scripts—solving a major challenge in Phonetic ASR.

### 3. High-Accuracy Transcription (Stage 2)
- **Model**: Faster-Whisper Large-v3 (Turbo variant).
- **Separation**: Native script output only—NO auto-translation during transcription to preserve context.
- **Optimization**: Beam Search (Size 5) + VAD filtering for <10% Word Error Rate.

### 4. Professional Contextual Translation (Stage 3)
- **Model**: Meta NLLB-200 (No Language Left Behind).
- **User-Selected**: Translation is a distinct step after script verification.
- **Language Scope**: 
    - **Indic**: Hindi, Tamil, Telugu, Malayalam, Kannada, Gujarati, Punjabi, Urdu.
    - **Global**: Japanese, Chinese (Mandarin), and more.

## 🚀 Execution Guide

1. **Launch**: Open `start.bat`. It will automatically initialize the Python backend and serve the frontend.
2. **Warm-up**: Models take ~60-90 seconds to load into RAM/VRAM. The frontend status badge will update from ⏳ to 🟢 when ready.
3. **Flow**: Upload/Record -> Verify Detection -> Verify Native Script -> Select Target Language -> Generate Professional Translation.

## 📚 Datasets & Robustness
See `DATASETS.md` for specific recommendations on AI4Bharat, Common Voice, and Microsoft STT datasets for fine-tuning the pipeline for mixed-accent and regional speech.

---
**Core Technology**: Flask, Pytorch, Transformers (Faster-Whisper, Meta NLLB-200)
**Design Philosophy**: Decoupled accuracy, script verification, and zero-latency feedback.
