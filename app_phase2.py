import streamlit as st
from pathlib import Path
import json
import pandas as pd

from core.video_io import trim_first_seconds
from core.vision.visual_metrics import extract_timeline, summarize_timeline
from core.vision.explain_phase2 import explain_phase2

st.set_page_config(page_title="ModalX-AI Phase-2", layout="wide")
st.title("ModalX-AI — Phase-2 (Motion & Visual Features)")

Path("outputs").mkdir(exist_ok=True)
Path("outputs/temp").mkdir(parents=True, exist_ok=True)

video_file = st.file_uploader("Upload a presentation video (mp4)", type=["mp4", "mov", "mkv"])
max_sec = st.slider("Analyze first N seconds", 10, 180, 60)
fps_target = st.slider("Sampling FPS (lower=faster CPU)", 2, 10, 5)
window_sec = st.selectbox("Timeline window (seconds)", [0.5, 1.0, 2.0], index=1)

if st.button("Extract Phase-2 Features") and video_file:
    raw_path = f"outputs/temp/uploaded.mp4"
    with open(raw_path, "wb") as f:
        f.write(video_file.read())

    clip_path = f"outputs/temp/clip.mp4"
    trim_first_seconds(raw_path, clip_path, seconds=max_sec)

    st.info("Extracting timeline features (offline)...")
    df = extract_timeline(clip_path, fps_target=fps_target, window_sec=float(window_sec))

    csv_path = "outputs/timeline.csv"
    df.to_csv(csv_path, index=False)

    summary = summarize_timeline(df)
    summary_path = "outputs/summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    exp = explain_phase2(summary)
    exp_path = "outputs/explanation.txt"
    Path(exp_path).write_text(exp, encoding="utf-8")

    st.success("Done! Timeline CSV + Summary JSON created in outputs/")

    st.subheader("Timeline (preview)")
    st.dataframe(df.head(30))

    st.subheader("Statistical Summary")
    st.json(summary)

    st.subheader("Written Explanation (Bangla)")
    st.text(exp)

    st.download_button("Download timeline.csv", data=Path(csv_path).read_bytes(), file_name="timeline.csv")
    st.download_button("Download summary.json", data=Path(summary_path).read_bytes(), file_name="summary.json")
    st.download_button("Download explanation.txt", data=Path(exp_path).read_bytes(), file_name="explanation.txt")
