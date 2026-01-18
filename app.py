import streamlit as st
from pathlib import Path
import uuid

from core.video_io import download_youtube, trim_first_seconds, extract_audio_wav
from core.speech_to_text import transcribe_whisper
from core.bd_sentiment import bd_sentiment
from core.explain import explain_bd_sentiment

st.set_page_config(page_title="ModalX-AI Phase-1", layout="centered")

st.title("ModalX-AI (Phase-1): Video → Text → BD Sentiment")
st.caption(" No API calls. Offline speech-to-text + Bangladesh-context sentiment + explainable output.")

yt_link = st.text_input("Video link (optional - YouTube)", placeholder="Paste YouTube link here…")
video_file = st.file_uploader("Upload video file", type=["mp4", "mov", "mkv"])

colA, colB = st.columns(2)
with colA:
    seconds = st.number_input("Analyze first N seconds", min_value=30, max_value=300, value=120, step=30)
with colB:
    model_size = st.selectbox("Whisper model (CPU)", ["tiny", "base", "small"], index=1)

run = st.button("Analyze", type="primary")

def save_upload(uploaded_file, out_path: str) -> str:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return out_path

if run:
    if not yt_link and not video_file:
        st.error("Please provide a YouTube link or upload a video file.")
        st.stop()

    job = str(uuid.uuid4())[:8]
    temp_dir = Path("outputs/temp")
    temp_dir.mkdir(parents=True, exist_ok=True)

    try:
        with st.spinner("Preparing video…"):
            if yt_link:
                raw_video = str(temp_dir / f"{job}_yt.mp4")
                download_youtube(yt_link, raw_video)
            else:
                raw_video = str(temp_dir / f"{job}_upload.mp4")
                save_upload(video_file, raw_video)

            clip_video = str(temp_dir / f"{job}_clip.mp4")
            trim_first_seconds(raw_video, clip_video, seconds=int(seconds))

            audio_wav = str(temp_dir / f"{job}.wav")
            extract_audio_wav(clip_video, audio_wav)

        with st.spinner("Speech-to-text (offline Whisper)…"):
            transcript, segments = transcribe_whisper(audio_wav, model_size=model_size)

        st.subheader("Transcript")
        st.write(transcript if transcript else "(No speech detected)")

        with st.spinner("Bangladesh-context sentiment analysis…"):
            sent = bd_sentiment(transcript if transcript else "")
            explanation = explain_bd_sentiment(sent)

        st.subheader("Sentiment Summary")
        st.write(f"**Sentiment:** {sent['label']}")
        st.write(f"Positive count: **{sent['pos_count']}** | Negative count: **{sent['neg_count']}** | "
                f"Total hits: **{sent.get('total_hits', 0)}** | Confidence: **{sent.get('confidence', 0.0)}**")

        st.subheader("AI Explanation (Explainable Output)")
        st.markdown(explanation)

        # Optional: show raw debug
        with st.expander("Show raw details"):
            st.json(sent)

    except Exception as e:
        st.error("Error occurred while processing. Please check FFmpeg / video format / model setup.")
        st.code(str(e))
