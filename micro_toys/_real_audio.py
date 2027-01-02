"""Zero-dependency real WAV loader for micro_toys (stdlib wave + numpy only)."""
from __future__ import annotations

from pathlib import Path
import wave
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
MICRO_TOYS_DIR = Path(__file__).resolve().parent

SEARCH_ROOTS: tuple[tuple[str, Path], ...] = (
    ("micro_toys/real_samples", MICRO_TOYS_DIR / "real_samples"),
    ("real_audio_clinic_v3", REPO_ROOT / "assets" / "real_audio_clinic_v3" / "audio"),
    ("real_audio_clinic", REPO_ROOT / "assets" / "real_audio_clinic" / "audio"),
    ("locata", REPO_ROOT / "assets" / "readme" / "cases" / "locata"),
    ("ch02_demand", REPO_ROOT / "codes" / "chapters" / "ch02" / "real_audio"),
)


def _provenance_for(path: Path) -> str:
    resolved = path.resolve()
    for tag, root in SEARCH_ROOTS:
        try:
            rel = resolved.relative_to(root.resolve())
            return f"{tag}:{rel.as_posix()}"
        except ValueError:
            continue
    try:
        rel_repo = resolved.relative_to(REPO_ROOT.resolve())
        return f"repo:{rel_repo.as_posix()}"
    except ValueError:
        return f"external:{resolved.name}"


def resolve_real_wav(name: str) -> tuple[Path, str]:
    """Resolve a WAV clip by path or short name following v3.0 search priority."""
    raw = Path(name)
    for direct in (raw, REPO_ROOT / raw, REPO_ROOT / "assets" / "readme" / "cases" / raw):
        if direct.is_file():
            return direct.resolve(), _provenance_for(direct)

    basename = raw.name
    stem = raw.stem
    for _, root in SEARCH_ROOTS:
        if not root.is_dir():
            continue
        exact = root / name
        if exact.is_file():
            return exact.resolve(), _provenance_for(exact)
        by_base = root / basename
        if by_base.is_file():
            return by_base.resolve(), _provenance_for(by_base)
        matches = sorted(root.glob(f"{stem}*.wav"))
        if matches:
            return matches[0].resolve(), _provenance_for(matches[0])

    roots_str = ", ".join(str(r) for _, r in SEARCH_ROOTS)
    raise FileNotFoundError(f"Real WAV '{name}' not found in: {roots_str}")


def _decode_pcm(raw_bytes: bytes, sampwidth: int, n_channels: int) -> np.ndarray:
    """Decode uncompressed PCM bytes into float64 in [-1.0, 1.0], shape (n_ch, n_frames)."""
    if sampwidth == 1:
        data = (np.frombuffer(raw_bytes, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sampwidth == 2:
        data = np.frombuffer(raw_bytes, dtype="<i2").astype(np.float64) / 32768.0
    elif sampwidth == 3:
        b = np.frombuffer(raw_bytes, dtype=np.uint8).reshape(-1, 3)
        vals = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
        data = vals.astype(np.float64) / float(1 << 23)
    elif sampwidth == 4:
        data = np.frombuffer(raw_bytes, dtype="<i4").astype(np.float64) / float(1 << 31)
    else:
        raise ValueError(f"Unsupported WAV sample width: {sampwidth} bytes")
    n_frames = len(data) // n_channels
    return data[: n_frames * n_channels].reshape(n_frames, n_channels).T.copy()


def _fit_length(arr: np.ndarray, target_len: int) -> np.ndarray:
    if target_len <= 0:
        raise ValueError("target_len must be positive")
    n = arr.shape[-1]
    if n == target_len:
        return arr
    if n > target_len:
        return arr[..., :target_len].copy()
    pad_width = [(0, 0)] * (arr.ndim - 1) + [(0, target_len - n)]
    return np.pad(arr, pad_width, mode="constant")


def load_real_wav(
    name: str,
    target_len: int | None = None,
    channel: int | None = None,
) -> tuple[int, np.ndarray, str]:
    """Load a real WAV clip and return (sample_rate, float64_audio, provenance_label)."""
    path, provenance = resolve_real_wav(name)
    with wave.open(str(path), "rb") as wf:
        n_ch = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    audio = _decode_pcm(raw, sampwidth, n_ch)
    if channel is not None:
        audio = audio[channel % n_ch].copy()
    elif n_ch == 1:
        audio = audio[0].copy()
    if target_len is not None:
        audio = _fit_length(audio, target_len)
    return int(sr), audio, provenance


def list_available_real_clips() -> list[dict[str, str]]:
    """List available real WAV clips across all priority search directories."""
    clips: list[dict[str, str]] = []
    seen: set[Path] = set()
    for tag, root in SEARCH_ROOTS:
        if not root.is_dir():
            continue
        for wav_path in sorted(root.glob("*.wav")):
            res = wav_path.resolve()
            if res in seen:
                continue
            seen.add(res)
            clips.append({
                "name": wav_path.name,
                "source": tag,
                "provenance": f"{tag}:{wav_path.name}",
                "path": str(res),
            })
    return clips


def auto_detect_real_sample(
    preferred: tuple[str, ...] = (),
    target_len: int | None = None,
    channel: int | None = 0,
) -> tuple[int, np.ndarray, str] | None:
    """Auto-detect an optional short real WAV inside micro_toys/real_samples/."""
    sample_dir = MICRO_TOYS_DIR / "real_samples"
    if not sample_dir.is_dir():
        return None
    for name in preferred:
        cand = sample_dir / name
        if cand.is_file():
            return load_real_wav(str(cand), target_len=target_len, channel=channel)
    first = sorted(sample_dir.glob("*.wav"))
    if first:
        return load_real_wav(str(first[0]), target_len=target_len, channel=channel)
    return None


def maybe_load_real_wav(
    real_wav_arg: str | None,
    *,
    target_len: int | None = None,
    channel: int | None = 0,
    preferred: tuple[str, ...] = (),
) -> tuple[int, np.ndarray, str] | None:
    """Load explicit --real-wav or auto-detected micro_toys/real_samples/ clip."""
    if real_wav_arg:
        return load_real_wav(real_wav_arg, target_len=target_len, channel=channel)
    return auto_detect_real_sample(preferred=preferred, target_len=target_len, channel=channel)
