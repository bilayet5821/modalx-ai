import cv2
import numpy as np
import pandas as pd
from .frame_sampler import iter_frames
from .pose_face import PoseFaceExtractor

def compute_optical_flow_motion(prev_gray, gray):
    flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None,
                                        pyr_scale=0.5, levels=2, winsize=15,
                                        iterations=3, poly_n=5, poly_sigma=1.2, flags=0)
    mag, _ = cv2.cartToPolar(flow[...,0], flow[...,1])
    return float(np.mean(mag))

def extract_timeline(video_path: str, fps_target: float = 5.0, window_sec: float = 1.0):
    """
    Returns a pandas DataFrame timeline with columns:
      time_sec, posture_openness, gesture_activity, eye_contact, motion_energy
    """
    extractor = PoseFaceExtractor()
    rows = []

    prev_gray = None
    prev_t = None
    prev_lw = None
    prev_rw = None

    # accumulate within window
    win_start = 0.0
    acc = {"posture": [], "eye": [], "motion": [], "gesture": []}

    try:
        for t, frame in iter_frames(video_path, fps_target=fps_target):
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            info = extractor.extract(frame)

            # Motion energy via optical flow
            motion = 0.0
            if prev_gray is not None:
                motion = compute_optical_flow_motion(prev_gray, gray)
            prev_gray = gray

            # Gesture activity: wrist speed (distance / delta time)
            gesture = 0.0
            if info.get("lw") is not None and info.get("rw") is not None and prev_t is not None:
                dt = max(t - prev_t, 1e-3)
                lw = info["lw"]; rw = info["rw"]
                if prev_lw is not None and prev_rw is not None:
                    lw_speed = float(np.linalg.norm(lw - prev_lw) / dt)
                    rw_speed = float(np.linalg.norm(rw - prev_rw) / dt)
                    gesture = (lw_speed + rw_speed) / 2.0
                prev_lw, prev_rw = lw, rw
            elif info.get("lw") is not None and info.get("rw") is not None:
                prev_lw, prev_rw = info["lw"], info["rw"]

            prev_t = t

            # Add to window accumulators
            acc["posture"].append(info.get("posture_openness", 0.0))
            acc["eye"].append(info.get("eye_contact", 0.0))
            acc["motion"].append(motion)
            acc["gesture"].append(gesture)

            # Emit window row
            if t - win_start >= window_sec:
                row = {
                    "time_sec": round(win_start + window_sec/2.0, 2),
                    "posture_openness": float(np.mean(acc["posture"])) if acc["posture"] else 0.0,
                    "eye_contact": float(np.mean(acc["eye"])) if acc["eye"] else 0.0,
                    "motion_energy": float(np.mean(acc["motion"])) if acc["motion"] else 0.0,
                    "gesture_activity": float(np.mean(acc["gesture"])) if acc["gesture"] else 0.0,
                }
                rows.append(row)
                win_start = t
                acc = {"posture": [], "eye": [], "motion": [], "gesture": []}

        df = pd.DataFrame(rows)
        return df
    finally:
        extractor.close()

def summarize_timeline(df):
    """
    Statistical summary required by Phase-2.
    """
    if df.empty:
        return {"note": "No frames processed. Check video quality."}

    def stats(col):
        return {
            "mean": float(df[col].mean()),
            "std": float(df[col].std(ddof=0)),
            "min": float(df[col].min()),
            "max": float(df[col].max()),
        }

    return {
        "posture_openness": stats("posture_openness"),
        "gesture_activity": stats("gesture_activity"),
        "eye_contact": stats("eye_contact"),
        "motion_energy": stats("motion_energy"),
        "pacing_variability": float(df["motion_energy"].std(ddof=0)),
        "duration_sec": float(df["time_sec"].max() if len(df) else 0.0)
    }
