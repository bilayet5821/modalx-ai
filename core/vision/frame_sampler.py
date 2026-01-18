import cv2

def iter_frames(video_path: str, fps_target: float = 5.0):
    """
    Yield (t_sec, frame_bgr). Samples frames at fps_target to keep CPU load low.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    step = max(int(round(fps / fps_target)), 1)

    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % step == 0:
            t_sec = idx / fps
            yield t_sec, frame
        idx += 1

    cap.release()
