# VoiceBridge PRO | Higher Education Project Specification

## 1. Executive Summary
VoiceBridge PRO is a research-oriented multilingual pipeline designed to solve the "Script Ambiguity" problem in Automatic Speech Recognition (ASR). It decouples the speech-to-text and machine translation phases to ensure native script integrity before semantic mapping.

## 2. Model Architecture (Academic Stack)

| Phase | Model | Reason for Selection | Configuration |
| :--- | :--- | :--- | :--- |
| **Detection** | **Faster-Whisper (Large-v3-Turbo)** | Uses encoder-state logits for sub-second language ID. | `beam_size=1`, `window=10s` |
| **Transcription** | **Faster-Whisper (Large-v3-Turbo)** | SOTA Word Error Rate (WER) across Indic languages. | `beam_size=5`, `VAD=True`, `LockedToken` |
| **Translation** | **Meta NLLB-200 (600M Distilled)** | Trained on 200+ languages with specific focus on low-resource scripts. | `num_beams=4`, `max_length=512` |

## 3. Dataset Strategy
To ensure robustness across 10+ languages (Hindi, Telugu, Tamil, Malayalam, Kannada, Gujarati, Punjabi, Urdu, Japanese, Chinese), the system utilizes:
- **AI4Bharat Shruti/Kathbath**: For regional accent robustness.
- **Mozilla Common Voice**: For multi-speaker phonetic diversity.
- **Linguistic Markers Check**: Hand-crafted Unicode ranges to verify Devanagari vs. Nastaliq scripts (Hindustani Pair).

## 4. API & Pipeline Logic

### Flow:
1. **Endpoint `/detect_language`**: Rapidly identification (<1s).
2. **Endpoint `/transcribe`**: Generation of native-only script in a specific Unicode range.
3. **Endpoint `/verify_script`**: Programmatic Unicode validation of output text.
4. **Endpoint `/translate`**: Neural mapping to target language using NLLB context.

### Performance Optimizations:
- **Quantization**: `int8` (CPU) / `float16` (GPU) for memory efficiency.
- **Asynchronous UX**: Non-blocking polling and timeout fallbacks.
- **VAD (Voice Activity Detection)**: Automatic silence trimming to prevent hallucination.

## 5. UI/UX Intelligence (Trust Indicators)
- **Auto-Confirm**: The system automatically moves to Stage 3 if `Confidence > 85%` and `Script-Verify = True`.
- **Ambiguity Shield**: Manual correction tools appear only if the neural model's confusion exceeds the threshold.

---
**Core Contribution**: Solving script-switching errors in Indic speech pipelines via Unicode verification and forced-token decoding.
