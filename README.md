<div align="center">

<img src="docs/portfolio/banner.svg" alt="ModalX-AI — offline speech, sentiment and visual presentation analytics" width="100%" />

# ModalX-AI

**Offline Speech, Sentiment & Visual Presentation Analytics**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Whisper](https://img.shields.io/badge/Speech-Faster--Whisper-475569?style=flat-square)
![OpenCV](https://img.shields.io/badge/Vision-OpenCV-2563EB?style=flat-square&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/Pose%20%26%20Face-MediaPipe-00897B?style=flat-square)
![Offline](https://img.shields.io/badge/Inference-Local%20%2F%20CPU-238636?style=flat-square)

[**Overview**](#project-overview) · [**Features**](#implemented-features) · [**Architecture**](#system-architecture) · [**Run**](#quick-start) · [**Limitations**](#limitations--engineering-notes) · [**Source**](https://github.com/bilayet5821/modalx-ai)

</div>

## Project Overview

**ModalX-AI** is a locally run prototype for analyzing recorded presentation videos through **speech-derived sentiment** and **visual/non-verbal signal extraction**. Built for the **ModalX-AI Challenge — AI-Powered Multi-Modal Assessment System**, the repository includes two **separate Streamlit applications**:

- **Phase I — Speech & sentiment:** video preparation, offline speech transcription with Faster-Whisper, Bangla/English lexicon-based sentiment, and an explanation of the observed sentiment terms.
- **Phase II — Visual behavior:** sampled video frames, MediaPipe pose/face analysis, optical-flow-based motion, gesture activity, approximate camera-facing tendency, timelines and Bangla-language summaries.

**Problem:** Reviewing a recorded presentation manually can be time-consuming and inconsistent. Visual and spoken signals are often assessed separately.

**Approach:** Break the processing into inspectable offline modules that produce structured observations rather than claiming a validated, end-to-end presentation score.

> **Implementation scope:** Phase I and Phase II are implemented as distinct apps (`app.py` and `app_phase2.py`). This repository does **not** currently demonstrate a unified multimodal fusion model, a validated final presentation grade, or externally benchmarked sentiment accuracy.

## Implemented Features

| Module | What the code provides | Output |
|---|---|---|
| **Video input & processing** | Local MP4/MOV/MKV uploads; Phase I also offers optional YouTube URL retrieval, which needs network access for fetching | Trimmed video, extracted audio |
| **Offline speech recognition** | Faster-Whisper on CPU using int8 compute and selectable tiny/base/small models | Transcript and speech segments |
| **Sentiment analysis** | Bangladesh-context Bangla/English lexicon, simple negation handling and evidence-hit counts | Positive / Negative / Neutral, indicative confidence value, matched words |
| **Visual features** | OpenCV sampling/optical flow and MediaPipe pose/face detections | Posture openness, hand gesture activity, camera-facing proxy, motion energy |
| **Visual timeline** | Windowed feature aggregation and descriptive statistics | `timeline.csv`, `summary.json` |
| **Explainability** | Text-based explanation from sentiment cues and Bangla-language visual summaries | In-app explanations, `explanation.txt` |
| **Local workflow** | Streamlit UI and on-device video processing | No hosted inference API needed after dependencies/models are available |

**Privacy note:** Processing is designed to run locally. Phase I's optional YouTube download is network-dependent; first-time speech-model downloads may also use the network. Files are written to local `outputs/` paths, so they are **not automatically deleted** after analysis.

## Phase I — Speech & Sentiment

The Phase I Streamlit interface (`app.py`) lets a user upload a presentation recording or optionally provide a YouTube URL, choose a clip duration (30–300 seconds) and CPU Whisper model, and process the clip through these steps:

1. Prepare and trim video with **FFmpeg**.
2. Extract mono WAV audio at 16 kHz.
3. Transcribe speech using **Faster-Whisper** on CPU (`int8`).
4. Apply the Bangla/English word-list classifier with simple negation handling.
5. Display the transcript, evidence counts, a heuristic confidence value and an explanation.

The sentiment system is a **lexicon-based heuristic**, not a fine-tuned sentiment transformer. Its reported `confidence` is derived from hit-count imbalance and is **not** a calibrated classification probability.

## Phase II — Visual Feature Analysis

The separate Phase II interface (`app_phase2.py`) accepts a local video, a clip duration (10–180 seconds), target frame sampling rate and timeline window size. It uses:

- **MediaPipe Pose** to estimate pose landmarks and an arm/shoulder-based **posture openness** heuristic.
- **MediaPipe Face Detection** to generate a **camera-facing tendency proxy** from face position within the frame. This is **not validated eye-contact measurement**.
- **OpenCV Farnebäck optical flow** to estimate overall frame motion.
- **Wrist positions** to approximate hand-gesture activity between frames.

The interface previews the timeline and summary and offers `timeline.csv`, `summary.json`, and `explanation.txt` downloads. Lighting, occlusion, camera placement and frame rate can substantially affect these proxies.

## System Architecture

```mermaid
flowchart TD
  A[Recorded presentation video] --> B{Select analysis phase}
  B --> C[Phase I: Speech and sentiment]
  B --> D[Phase II: Visual features]
  C --> E[FFmpeg: Trim and extract audio]
  E --> F[Faster-Whisper CPU transcription]
  F --> G[Bangla/English lexicon and negation rules]
  G --> H[Sentiment, evidence counts and explanation]
  D --> I[FFmpeg trim and OpenCV frame sampling]
  I --> J[MediaPipe pose/face + optical flow]
  J --> K[Windowed visual timeline and statistics]
  K --> L[CSV, JSON and Bangla explanation]
```

**Architecture note:** These are **parallel standalone workflows**, not an implemented combined scoring pipeline.

## Technology Stack

| Area | Verified technologies |
|---|---|
| Application interfaces | Python, Streamlit |
| Speech processing | Faster-Whisper, FFmpeg |
| Text interpretation | Python lexicon-based rules, basic negation handling |
| Computer vision | OpenCV, MediaPipe |
| Numerical analysis | NumPy, Pandas |
| Video retrieval (optional) | yt-dlp |
| Data exports | CSV, JSON, TXT |

> **Dependency gap in current repository:** `requirements.txt` lists `streamlit`, `faster-whisper`, and `yt-dlp`, but Phase II also imports **OpenCV, MediaPipe, NumPy and Pandas**. These additional packages must be installed before Phase II can run. Package versions and compatibility should be tested in a clean environment before publishing a fully reproducible environment lockfile.

## Quick Start

### 1. Clone the project

```bash
git clone https://github.com/bilayet5821/modalx-ai.git
cd modalx-ai
```

### 2. Prepare an environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the dependencies currently declared in the repository:

```bash
python -m pip install -r requirements.txt
```

For **Phase II**, also install its currently undeclared imports:

```bash
python -m pip install opencv-python mediapipe numpy pandas
```

Install **FFmpeg** separately and ensure both `ffmpeg` and `ffprobe` are available on your system `PATH`. Phase II needs a version of MediaPipe that supports `mp.solutions.pose` and `mp.solutions.face_detection`. Verify compatibility with the installed Python and package versions; the repository does not currently pin these dependencies.

### 3. Run either phase

**Phase I — speech + sentiment:**

```bash
python -m streamlit run app.py
```

**Phase II — visual feature extraction:**

```bash
python -m streamlit run app_phase2.py
```

Streamlit prints the local URL (typically `http://localhost:8501`). The two apps are started separately. Run them on separate ports if you want both interfaces active simultaneously.

### 4. Outputs

| Phase | Where to look |
|---|---|
| Phase I | Streamlit transcript, sentiment summary, explanation and raw-detail expander; temporary media under `outputs/temp/` |
| Phase II | Preview of extracted features, visual statistics and Bangla explanation; exports under `outputs/` |

Use **consented or public sample videos**. Do not upload private recordings without the participants' permission.

## Project Structure

```text
modalx-ai/
├── app.py                         # Phase I Streamlit application
├── app_phase2.py                  # Phase II Streamlit application
├── requirements.txt               # Currently incomplete for Phase II
├── core/
│   ├── video_io.py                # FFmpeg helpers and optional yt-dlp input
│   ├── speech_to_text.py          # Faster-Whisper transcription
│   ├── bd_sentiment.py            # Bangla/English sentiment lexicon
│   ├── explain.py                 # Sentiment explanations
│   └── vision/
│       ├── frame_sampler.py       # Video frame sampling
│       ├── pose_face.py           # MediaPipe signals
│       ├── visual_metrics.py      # Motion and windowed summaries
│       └── explain_phase2.py      # Bangla visual-feature explanation
└── docs/
    └── portfolio/
        └── banner.svg             # README visual asset
```

## Project Screenshots

Real screenshots from Phase I and Phase II are **not yet provided**. To avoid misrepresenting the app, this README contains no fabricated interface screenshots. Useful future captures include the video-upload form, transcript/sentiment panel, visual feature timeline and summary downloads.

## Challenge Achievement

**1st Runner-Up — ModalX-AI Challenge, AI-Powered Multi-Modal Assessment System**  
Daffodil International University · **January 2026** (as reported in the project's original README).

The placement is a competition achievement, **not** a validated model benchmark or a claim of deployment at scale.

## Limitations & Engineering Notes

- Phase I and Phase II are **separate apps**. No single fused presentation score is implemented in the verified code.
- The sentiment output is **rule/lexicon-based**; it has no measured independent dataset accuracy in the public repository.
- Eye-contact is a face-position-based **approximation**, not gaze estimation.
- Motion and gesture proxies are sensitive to camera placement, lighting, occlusion and video content.
- Model downloads may require initial internet access, even though inference is CPU-local.
- The Phase II dependency list is not fully pinned in `requirements.txt`.
- The repository does not currently include a published test suite, model evaluation report, example outputs or an online demo URL. Do not infer measured performance from the award alone.
- Uploaded files are processed and written to local storage; appropriate handling/deletion is the user's responsibility.

## Opportunities for Improvement

- Establish a reproducible requirements/lockfile for both phases and add automated smoke tests.
- Add representative consented sample videos and real UI screenshots.
- Benchmark speech transcription and sentiment labels against an annotated evaluation set.
- Evaluate visual feature stability under camera shifts, occlusions and different illumination conditions.
- If developing a future integrated scoring pipeline, document fusion methodology and evaluate against human-rated presentation rubrics.

## Developer & Attribution

**Md. Bilayet Hossain**  
Department of Computer Science and Engineering, Daffodil International University  
[GitHub](https://github.com/bilayet5821) · [Portfolio](https://bilayet5821.github.io/bilayet-portfolio/)

**Source:** [bilayet5821/modalx-ai](https://github.com/bilayet5821/modalx-ai). This README describes the code publicly available on the repository's `main` branch as reviewed in December 2026; it does not imply independent execution or validation of end-to-end results.
