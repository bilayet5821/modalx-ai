from faster_whisper import WhisperModel


def transcribe_whisper(audio_wav: str, model_size: str = "base") -> tuple[str, list[dict]]:
    """
    Offline speech-to-text using Faster-Whisper with better decoding settings.
    Recommended:
      - base (faster)
      - small (better accuracy, slower)
    """
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    segments, info = model.transcribe(
        audio_wav,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500),
        beam_size=5,
        best_of=5,
        temperature=0.0,
        condition_on_previous_text=False
    )

    segs = []
    for s in segments:
        segs.append({"start": float(s.start), "end": float(s.end), "text": s.text.strip()})

    full_text = " ".join([s["text"] for s in segs]).strip()
    return full_text, segs
