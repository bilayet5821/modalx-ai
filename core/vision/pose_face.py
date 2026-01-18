import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose
mp_face = mp.solutions.face_detection

class PoseFaceExtractor:
    def __init__(self):
        self.pose = mp_pose.Pose(static_image_mode=False, model_complexity=1, enable_segmentation=False)
        self.face = mp_face.FaceDetection(model_selection=0, min_detection_confidence=0.5)

    def close(self):
        self.pose.close()
        self.face.close()

    def _lm(self, lms, idx):
        lm = lms.landmark[idx]
        return np.array([lm.x, lm.y], dtype=np.float32)

    def extract(self, frame_bgr):
        """
        Returns dict with:
          - pose_ok, face_ok
          - posture_openness (0..1 approx)
          - gesture_activity (raw, later smoothed)
          - eye_contact (0..1 approx)
          - keypoints (optional)
        """
        h, w = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        out = {"pose_ok": False, "face_ok": False,
               "posture_openness": 0.0, "gesture_proxy": 0.0, "eye_contact": 0.0}

        pose_res = self.pose.process(rgb)
        if pose_res.pose_landmarks:
            lms = pose_res.pose_landmarks
            out["pose_ok"] = True

            # Landmarks indices (MediaPipe Pose)
            # 11 left shoulder, 12 right shoulder, 15 left wrist, 16 right wrist, 23 left hip, 24 right hip
            ls = self._lm(lms, 11); rs = self._lm(lms, 12)
            lw = self._lm(lms, 15); rw = self._lm(lms, 16)
            lh = self._lm(lms, 23); rh = self._lm(lms, 24)

            shoulder_width = np.linalg.norm(ls - rs)  # normalized coords
            hip_center = (lh + rh) / 2.0
            torso_center = (ls + rs + lh + rh) / 4.0

            # Arm spread: wrists away from torso center
            arm_spread = (np.linalg.norm(lw - torso_center) + np.linalg.norm(rw - torso_center)) / 2.0

            # Normalize openness to 0..1 using a soft clamp
            openness = 0.6 * shoulder_width + 0.4 * arm_spread
            out["posture_openness"] = float(np.clip(openness * 1.8, 0.0, 1.0))

            # Gesture proxy will be computed as wrist speed later; here store wrist positions
            out["lw"] = lw
            out["rw"] = rw
            out["torso"] = torso_center
        else:
            out["lw"] = None; out["rw"] = None; out["torso"] = None

        face_res = self.face.process(rgb)
        if face_res.detections:
            out["face_ok"] = True
            det = face_res.detections[0]
            bb = det.location_data.relative_bounding_box
            cx = bb.xmin + bb.width / 2.0
            cy = bb.ymin + bb.height / 2.0

            # Eye-contact approximation:
            # - closer to frame center => higher
            # - (no strong claims; just "camera-facing tendency")
            dist_center = np.sqrt((cx - 0.5) ** 2 + (cy - 0.45) ** 2)
            eye_contact = 1.0 - np.clip(dist_center / 0.5, 0.0, 1.0)
            out["eye_contact"] = float(eye_contact)
        return out
