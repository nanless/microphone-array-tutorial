#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch 100% real physical multi-mic and single-mic datasets for v3.0.

Downloads curated real physical recordings from 12 authoritative open dataset
families into an external cache directory (default:
``/tmp/masp_real_audio_cache_v3/datasets``) without copying multi-gigabyte
archives into the Git repository or exceeding 100 MB per single request.

Techniques used (pure Python stdlib + numpy + soundfile + bsdtar for RAR prefix):
1. HTTP Range ZIP & ZIP64 central-directory extraction (LOCATA, DEMAND,
   STARSS23, LibriWASN, SADIE II, Denk Hearpiece, OpenSLR SLR28).
2. HTTP Range non-solid RAR prefix streaming via bsdtar (RealMAN static &
   moving 32-mic -> 4-ch subsets).
3. Pure-stdlib Parquet Thrift-footer + Snappy prefix HTTP Range extraction
   (Vibravox sample-exact synchronized air + forehead bone + rigid in-ear).
4. HTTP Range streaming gzip tar prefix extraction (Pyramic 48-ch imaging WAV).
5. HTTP Range direct WAV prefix fetch with clean RIFF size reconstruction
   (DREGON 8-ch quadcopter free-flight ego-noise).
6. Direct raw/LFS/datasets-server downloads (Microsoft AEC-Challenge blind real
   doubletalk & far-end singletalk, AISHELL-3, LibriSpeech test-clean).

Every downloaded asset is verified with real acoustic authenticity assertions
(finite float, non-zero, RMS > -65 dBFS, non-pure-sine spectral spread, plus
duration >= 1.5 s for continuous recordings) and cataloged in
``dataset_cache_manifest.json`` with URL, HTTP status, SHA-256, sample rate,
channels, duration, RMS, peak, and license.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import io
import json
import math
import os
from pathlib import Path
import shutil
import ssl
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zlib

import numpy as np
import soundfile as sf

DEFAULT_CACHE_DIR = Path("/tmp/masp_real_audio_cache_v3/datasets")
MANIFEST_FILENAME = "dataset_cache_manifest.json"
USER_AGENT = "curl/8.4.0"

# Polite pacing between Zenodo requests to avoid HTTP 429 rate-limiting
ZENODO_PACE_SEC = 1.6
_LAST_ZENODO_TS = 0.0

# Authoritative source URLs
LOCATA_DEV_ZIP = "https://zenodo.org/api/records/3630471/files/dev.zip/content"
DEMAND_OMEETING_ZIP = "https://zenodo.org/api/records/1227121/files/OMEETING_16k.zip/content"
DEMAND_TCAR_ZIP = "https://zenodo.org/api/records/1227121/files/TCAR_16k.zip/content"
DEMAND_DKITCHEN_ZIP = "https://zenodo.org/api/records/1227121/files/DKITCHEN_16k.zip/content"
STARSS23_FOA_ZIP = "https://zenodo.org/api/records/7880637/files/foa_dev.zip/content"
LIBRIWASN_200_0L_ZIP = "https://zenodo.org/api/records/7960972/files/LibriWASN_200_0L.zip/content"
REALMAN_STATIC_RAR = "https://huggingface.co/datasets/AISHELL/RealMAN/resolve/main/test/ma_noisy_speech/Car-Electric.rar"
REALMAN_MOVING_RAR = "https://huggingface.co/datasets/AISHELL/RealMAN/resolve/main/test/ma_noisy_speech/OfficeRoom3.rar"
VIBRAVOX_PARQUET = "https://huggingface.co/datasets/Cnam-LMSSC/vibravox/resolve/main/speech_clean/test-00007-of-00030.parquet"
AEC_MEDIA_BASE = "https://media.githubusercontent.com/media/microsoft/AEC-Challenge/main/datasets/blind_test_set_icassp2022"
SADIE_D2_ZIP = "https://zenodo.org/api/records/12092466/files/D2.zip/content"
# Zenodo concept DOI 3733190 resolves to version record 4280526
DENK_DRIVER_SOFA_ZIP = "https://zenodo.org/api/records/4280526/files/DriverResponses_SOFA.zip/content"
DENK_DEVICES_MAT = "https://zenodo.org/api/records/4280526/files/c_devices.mat/content"
DENK_SUBJECTS_MAT = "https://zenodo.org/api/records/4280526/files/c_subjects.mat/content"
SLR28_ZIP = "https://openslr.elda.org/resources/28/rirs_noises.zip"
AISHELL3_REV = "f20d5db4a31fe779ef07bb1af4ea92da5c786622"
LIBRISPEECH_API = (
    "https://datasets-server.huggingface.co/rows"
    "?dataset=openslr/librispeech_asr&config=clean&split=test&offset={offset}&length=1"
)
PYRAMIC_SAMPLE1_TGZ = "https://zenodo.org/api/records/1209563/files/pyramic_segmented_fq_sample1.tar.gz/content"
FAN01_RING64_XML = "https://zenodo.org/api/records/15113105/files/ring64.xml/content"
DREGON_FREEFLIGHT_WAV = "https://dregon.inria.fr/?smd_process_download=1&download_id=318"


def _pace_if_zenodo(url: str) -> None:
    global _LAST_ZENODO_TS
    if "zenodo.org" in url:
        now = time.monotonic()
        delta = now - _LAST_ZENODO_TS
        if delta < ZENODO_PACE_SEC:
            time.sleep(ZENODO_PACE_SEC - delta)
        _LAST_ZENODO_TS = time.monotonic()


def _http_get(
    url: str,
    *,
    byte_range: tuple[int, int] | None = None,
    timeout: int = 90,
    retries: int = 6,
) -> tuple[bytes, int, dict[str, str]]:
    """Fetch bytes (optionally with HTTP Range) with 429 & transient-SSL retry."""
    headers = {"User-Agent": USER_AGENT}
    if byte_range is not None:
        headers["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            _pace_if_zenodo(url)
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                status = int(getattr(resp, "status", 200))
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                return data, status, resp_headers
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code == 429 and attempt < retries:
                retry_after = exc.headers.get("Retry-After")
                wait = int(retry_after) if (retry_after and retry_after.isdigit()) else 4 + attempt * 3
                print(f"[429 retry {attempt}/{retries} wait {wait}s] {url}", flush=True)
                time.sleep(wait)
                continue
            if exc.code in (500, 502, 503, 504) and attempt < retries:
                wait = 3 * attempt
                print(f"[{exc.code} retry {attempt}/{retries} wait {wait}s] {url}", flush=True)
                time.sleep(wait)
                continue
            raise
        except (
            urllib.error.URLError,
            ssl.SSLError,
            http.client.HTTPException,
            TimeoutError,
            ConnectionError,
            OSError,
        ) as exc:
            last_err = exc
            if attempt < retries:
                wait = 2 * attempt
                print(f"[net retry {attempt}/{retries} wait {wait}s] {url}: {exc}", flush=True)
                time.sleep(wait)
                continue
            raise
    assert last_err is not None
    raise last_err


def _http_content_length(url: str, timeout: int = 30, retries: int = 6) -> int:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            _pace_if_zenodo(url)
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                cl = resp.headers.get("Content-Length")
                if cl is None:
                    raise RuntimeError(f"Missing Content-Length for {url}")
                return int(cl)
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code == 429 and attempt < retries:
                retry_after = exc.headers.get("Retry-After")
                wait = int(retry_after) if (retry_after and retry_after.isdigit()) else 4 + attempt * 3
                print(f"[HEAD 429 retry {attempt}/{retries} wait {wait}s] {url}", flush=True)
                time.sleep(wait)
                continue
            raise
        except (
            urllib.error.URLError,
            ssl.SSLError,
            http.client.HTTPException,
            TimeoutError,
            ConnectionError,
            OSError,
        ) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(2 * attempt)
                continue
            raise
    assert last_err is not None
    raise last_err


def _load_remote_zip_index(url: str) -> dict[str, tuple[int, int, int, int, int]]:
    """Load ZIP / ZIP64 central directory via HTTP Range without downloading archive."""
    total_len = _http_content_length(url)
    tail_start = max(0, total_len - 65536)
    tail, _, _ = _http_get(url, byte_range=(tail_start, total_len - 1), timeout=60)
    eocd_pos = tail.rfind(b"PK\x05\x06")
    if eocd_pos < 0:
        raise RuntimeError(f"ZIP EOCD not found in {url}")
    cd_size, cd_offset = struct.unpack("<II", tail[eocd_pos + 12 : eocd_pos + 20])
    if cd_size == 0xFFFFFFFF or cd_offset == 0xFFFFFFFF:
        loc_pos = tail.rfind(b"PK\x06\x07", 0, eocd_pos)
        if loc_pos < 0:
            raise RuntimeError(f"ZIP64 EOCD Locator not found in {url}")
        z64_eocd_off = struct.unpack("<Q", tail[loc_pos + 8 : loc_pos + 16])[0]
        if z64_eocd_off >= tail_start:
            z64 = tail[z64_eocd_off - tail_start :]
        else:
            z64, _, _ = _http_get(url, byte_range=(z64_eocd_off, z64_eocd_off + 96), timeout=60)
        if z64[:4] != b"PK\x06\x06":
            raise RuntimeError(f"Invalid ZIP64 EOCD signature in {url}")
        cd_size, cd_offset = struct.unpack("<QQ", z64[40:56])

    cd, _, _ = _http_get(url, byte_range=(cd_offset, cd_offset + cd_size - 1), timeout=120)
    index: dict[str, tuple[int, int, int, int, int]] = {}
    pos = 0
    while pos + 46 <= len(cd):
        if cd[pos : pos + 4] != b"PK\x01\x02":
            break
        cm, _, _, crc, cs, us, nl, el, cl = struct.unpack("<HHHIIIHHH", cd[pos + 10 : pos + 34])
        ro = struct.unpack("<I", cd[pos + 42 : pos + 46])[0]
        name = cd[pos + 46 : pos + 46 + nl].decode("utf-8", errors="replace")
        extra = cd[pos + 46 + nl : pos + 46 + nl + el]
        if cs == 0xFFFFFFFF or us == 0xFFFFFFFF or ro == 0xFFFFFFFF:
            ep = 0
            while ep + 4 <= len(extra):
                hid, hsz = struct.unpack("<HH", extra[ep : ep + 4])
                if hid == 0x0001:
                    fd = extra[ep + 4 : ep + 4 + hsz]
                    fp = 0
                    if us == 0xFFFFFFFF:
                        us = struct.unpack("<Q", fd[fp : fp + 8])[0]
                        fp += 8
                    if cs == 0xFFFFFFFF:
                        cs = struct.unpack("<Q", fd[fp : fp + 8])[0]
                        fp += 8
                    if ro == 0xFFFFFFFF:
                        ro = struct.unpack("<Q", fd[fp : fp + 8])[0]
                        fp += 8
                    break
                ep += 4 + hsz
        pos += 46 + nl + el + cl
        index[name] = (cm, cs, us, ro, crc)
    return index


def _extract_remote_zip_member(
    url: str,
    index: dict[str, tuple[int, int, int, int, int]],
    member: str,
) -> tuple[bytes, int]:
    if member not in index:
        raise KeyError(f"ZIP member not found: {member}")
    cm, cs, us, ro, expected_crc = index[member]
    if cs > 100 * 1024 * 1024:
        raise RuntimeError(f"Refusing to download >100 MB ZIP member {member}: {cs} bytes")
    lh, _, _ = _http_get(url, byte_range=(ro, ro + 29), timeout=45)
    nl, el = struct.unpack("<HH", lh[26:30])
    data_start = ro + 30 + nl + el
    raw, status, _ = _http_get(url, byte_range=(data_start, data_start + cs - 1), timeout=180)
    if cm == 0:
        data = raw
    elif cm == 8:
        data = zlib.decompress(raw, -15)
    else:
        raise RuntimeError(f"Unsupported ZIP compression method {cm} for {member}")
    if len(data) != us:
        raise RuntimeError(f"Size mismatch for {member}: expected {us}, got {len(data)}")
    actual_crc = zlib.crc32(data) & 0xFFFFFFFF
    if actual_crc != expected_crc:
        raise RuntimeError(f"CRC32 mismatch for {member}: expected {expected_crc:#x}, got {actual_crc:#x}")
    return data, status


class _ThriftCompactReader:
    """Minimal Thrift Compact Protocol decoder for Parquet FileMetaData & PageHeader."""

    def __init__(self, data: bytes, pos: int = 0) -> None:
        self.buf = data
        self.pos = pos

    def read_uvarint(self) -> int:
        res = 0
        shift = 0
        while True:
            b = self.buf[self.pos]
            self.pos += 1
            res |= (b & 0x7F) << shift
            if not (b & 0x80):
                return res
            shift += 7

    def read_zigzag(self) -> int:
        n = self.read_uvarint()
        return (n >> 1) ^ -(n & 1)

    def read_val(self, ftype: int) -> object:
        if ftype == 1:
            return True
        if ftype == 2:
            return False
        if ftype == 3:
            v = self.buf[self.pos]
            self.pos += 1
            return v
        if ftype in (4, 5, 6):
            return self.read_zigzag()
        if ftype == 7:
            v = struct.unpack("<d", self.buf[self.pos : self.pos + 8])[0]
            self.pos += 8
            return v
        if ftype == 8:
            ln = self.read_uvarint()
            v = self.buf[self.pos : self.pos + ln]
            self.pos += ln
            return v
        if ftype in (9, 10):
            hb = self.buf[self.pos]
            self.pos += 1
            sz = (hb >> 4) & 0x0F
            et = hb & 0x0F
            if sz == 15:
                sz = self.read_uvarint()
            return [self.read_val(et) for _ in range(sz)]
        if ftype == 11:
            sz = self.read_uvarint()
            if sz == 0:
                return {}
            ktvt = self.buf[self.pos]
            self.pos += 1
            kt, vt = (ktvt >> 4) & 0x0F, ktvt & 0x0F
            return {self.read_val(kt): self.read_val(vt) for _ in range(sz)}
        if ftype == 12:
            return self.read_struct()
        raise ValueError(f"Unsupported Thrift compact field type: {ftype}")

    def read_struct(self) -> dict[int, object]:
        out: dict[int, object] = {}
        last_id = 0
        while True:
            b = self.buf[self.pos]
            self.pos += 1
            if b == 0:
                break
            delta = (b >> 4) & 0x0F
            ft = b & 0x0F
            fid = (last_id + delta) if delta else self.read_zigzag()
            last_id = fid
            out[fid] = self.read_val(ft)
        return out


def _snappy_decompress_prefix(data: bytes, max_out: int) -> bytes:
    """Decompress at least max_out bytes from a raw Snappy stream (pure stdlib)."""
    pos = 0
    shift = 0
    while True:
        b = data[pos]
        pos += 1
        if not (b & 0x80):
            break
        shift += 7
    out = bytearray()
    n = len(data)
    while pos < n and len(out) < max_out:
        tag = data[pos]
        pos += 1
        tt = tag & 0x03
        if tt == 0:
            ll = tag >> 2
            if ll < 60:
                length = ll + 1
            else:
                nb = ll - 59
                length = int.from_bytes(data[pos : pos + nb], "little") + 1
                pos += nb
            out.extend(data[pos : pos + length])
            pos += length
        else:
            if tt == 1:
                length = ((tag >> 2) & 0x07) + 4
                offset = ((tag >> 5) << 8) | data[pos]
                pos += 1
            elif tt == 2:
                length = (tag >> 2) + 1
                offset = int.from_bytes(data[pos : pos + 2], "little")
                pos += 2
            else:
                length = (tag >> 2) + 1
                offset = int.from_bytes(data[pos : pos + 4], "little")
                pos += 4
            start = len(out) - offset
            if offset >= length:
                out.extend(out[start : start + length])
            else:
                for i in range(length):
                    out.append(out[start + i])
    return bytes(out)


def _fetch_vibravox_parquet_pair(url: str) -> tuple[dict[str, bytes], int]:
    """Extract synchronized row-0 WAVs from Vibravox Parquet via HTTP Range."""
    total = _http_content_length(url)
    tail8, _, _ = _http_get(url, byte_range=(total - 8, total - 1), timeout=30)
    if tail8[4:8] != b"PAR1":
        raise RuntimeError(f"Not a Parquet file: {url}")
    flen = struct.unpack("<I", tail8[:4])[0]
    footer, _, _ = _http_get(url, byte_range=(total - 8 - flen, total - 9), timeout=45)
    meta = _ThriftCompactReader(footer).read_struct()
    rg0 = meta[4][0]  # type: ignore[index]
    col_offsets: dict[str, int] = {}
    for col in rg0[1]:
        cm = col[3]
        col_path = ".".join(p.decode("utf-8") for p in cm[3])
        dict_off = cm.get(11)
        data_off = cm[9]
        col_offsets[col_path] = int(dict_off if dict_off is not None else data_off)

    targets = {
        "vibravox_air": "audio.headset_microphone.bytes",
        "vibravox_bone": "audio.forehead_accelerometer.bytes",
        "vibravox_inear": "audio.rigid_in_ear_microphone.bytes",
    }
    extracted: dict[str, bytes] = {}
    last_status = 206
    for key, cpath in targets.items():
        if cpath not in col_offsets:
            raise KeyError(f"Parquet column not found: {cpath}")
        off = col_offsets[cpath]
        # 2.5 MiB prefix easily covers page header + first 48 kHz WAV (~0.5–1.0 MB)
        chunk, status, _ = _http_get(url, byte_range=(off, off + int(2.5 * 1024 * 1024) - 1), timeout=60)
        last_status = status
        tc = _ThriftCompactReader(chunk)
        _page_hdr = tc.read_struct()
        payload = chunk[tc.pos :]
        head = _snappy_decompress_prefix(payload, 64)
        wlen = struct.unpack("<I", head[:4])[0]
        raw = _snappy_decompress_prefix(payload, 4 + wlen)
        wav_bytes = raw[4 : 4 + wlen]
        if wav_bytes[:4] != b"RIFF":
            raise RuntimeError(f"Unexpected WAV header for Vibravox {key}: {wav_bytes[:12]!r}")
        extracted[key] = wav_bytes

    # Verify sample-exact synchronization across air, bone, and in-ear streams
    frame_counts = {k: sf.info(io.BytesIO(b)).frames for k, b in extracted.items()}
    if len(set(frame_counts.values())) != 1:
        raise RuntimeError(f"Vibravox streams are not frame-synchronized: {frame_counts}")
    return extracted, last_status


def _find_bsdtar() -> str:
    for cand in (
        shutil.which("bsdtar"),
        "/Users/francis7999/miniforge3/bin/bsdtar",
        "/usr/bin/tar",
    ):
        if cand and Path(cand).is_file():
            return cand
    raise FileNotFoundError("bsdtar/tar not found for RAR prefix extraction")


def _extract_realman_4ch_from_rar_prefix(
    url: str,
    prefix_bytes: int = 6 * 1024 * 1024,
    channels_wanted: tuple[int, ...] = (0, 1, 2, 3),
) -> tuple[np.ndarray, int, str, int]:
    """Fetch first ~6 MB of a non-solid RealMAN RAR and extract 4 synchronized channels."""
    chunk, status, _ = _http_get(url, byte_range=(0, prefix_bytes - 1), timeout=90)
    bsdtar = _find_bsdtar()
    with tempfile.TemporaryDirectory(prefix="realman_rar_") as tmpdir:
        proc = subprocess.run(
            [bsdtar, "-xf", "-", "-C", tmpdir],
            input=chunk,
            capture_output=True,
        )
        # Truncated archive at EOF is expected for prefix streaming
        flacs = sorted(Path(tmpdir).rglob("*.flac"))
        if not flacs:
            raise RuntimeError(
                f"No FLAC files extracted from RealMAN prefix ({url}): "
                f"{proc.stderr.decode('utf-8', errors='replace')[:300]}"
            )
        # Group by utterance stem (strip _CH<k>.flac)
        groups: dict[str, dict[int, Path]] = {}
        for fp in flacs:
            stem = fp.stem
            if "_CH" not in stem:
                continue
            utt, ch_str = stem.rsplit("_CH", 1)
            if not ch_str.isdigit():
                continue
            groups.setdefault(utt, {})[int(ch_str)] = fp

        for utt, ch_map in sorted(groups.items()):
            if not all(c in ch_map for c in channels_wanted):
                continue
            tracks = []
            sr_ref = None
            ok = True
            for c in channels_wanted:
                try:
                    sig, sr = sf.read(str(ch_map[c]), dtype="float32", always_2d=False)
                except Exception:
                    ok = False
                    break
                if sig.ndim > 1:
                    sig = sig[:, 0]
                if sr_ref is None:
                    sr_ref = int(sr)
                elif int(sr) != sr_ref:
                    ok = False
                    break
                tracks.append(sig)
            if not ok or sr_ref is None:
                continue
            min_len = min(len(t) for t in tracks)
            if min_len / sr_ref < 1.5:
                continue
            arr = np.stack([t[:min_len] for t in tracks], axis=1)
            return arr, sr_ref, utt, status

    raise RuntimeError(f"Could not assemble >=1.5s 4-ch RealMAN utterance from {url}")


def _extract_first_wav_from_tgz_prefix(
    url: str,
    prefix_bytes: int = 8 * 1024 * 1024,
) -> tuple[bytes, str, int]:
    """Stream-decompress first WAV member from a remote .tar.gz via HTTP Range."""
    chunk, status, _ = _http_get(url, byte_range=(0, prefix_bytes - 1), timeout=120)
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = dec.decompress(chunk)
    off = 0
    while off + 512 <= len(raw):
        hdr = raw[off : off + 512]
        if hdr == b"\x00" * 512:
            break
        name = hdr[:100].split(b"\x00", 1)[0].decode("utf-8", errors="replace")
        sz_s = hdr[124:136].strip(b"\x00 ").decode("ascii", errors="replace")
        size = int(sz_s, 8) if sz_s else 0
        data_start = off + 512
        data_end = data_start + size
        if name.lower().endswith(".wav") and size > 4096:
            if data_end > len(raw):
                raise RuntimeError(
                    f"Prefix {prefix_bytes} bytes too small for {name} (need {data_end}, got {len(raw)})"
                )
            return raw[data_start:data_end], name, status
        off = data_start + ((size + 511) // 512) * 512
    raise RuntimeError(f"No complete WAV member found in prefix of {url}")


def _fetch_wav_prefix_range(
    url: str,
    max_bytes: int = 12 * 1024 * 1024,
) -> tuple[np.ndarray, int, int]:
    """Fetch first max_bytes of an uncompressed remote WAV and parse valid complete frames."""
    raw, status, _ = _http_get(url, byte_range=(0, max_bytes - 1), timeout=90)
    if raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise RuntimeError(f"Remote file is not RIFF WAVE: {url}")
    # Walk RIFF chunks to find fmt and data
    pos = 12
    fmt_info = None
    data_start = None
    while pos + 8 <= len(raw):
        cid = raw[pos : pos + 4]
        csz = struct.unpack("<I", raw[pos + 4 : pos + 8])[0]
        if cid == b"fmt ":
            fmt_bytes = raw[pos + 8 : pos + 8 + csz]
            audio_fmt, nch, sr, _br, block_align, bps = struct.unpack("<HHIIHH", fmt_bytes[:16])
            fmt_info = (audio_fmt, nch, sr, block_align, bps)
        elif cid == b"data":
            data_start = pos + 8
            break
        pos += 8 + csz + (csz & 1)
    if fmt_info is None or data_start is None:
        raise RuntimeError(f"Missing fmt/data chunk in WAV prefix from {url}")
    audio_fmt, nch, sr, block_align, bps = fmt_info
    avail = len(raw) - data_start
    nframes = avail // block_align
    pcm_bytes = raw[data_start : data_start + nframes * block_align]
    # Rebuild valid in-memory WAV header and decode via soundfile for exact format support
    rebuilt = bytearray()
    rebuilt.extend(b"RIFF")
    rebuilt.extend(struct.pack("<I", 36 + len(pcm_bytes)))
    rebuilt.extend(b"WAVE")
    rebuilt.extend(b"fmt ")
    rebuilt.extend(struct.pack("<IHHIIHH", 16, audio_fmt, nch, sr, sr * block_align, block_align, bps))
    rebuilt.extend(b"data")
    rebuilt.extend(struct.pack("<I", len(pcm_bytes)))
    rebuilt.extend(pcm_bytes)
    sig, out_sr = sf.read(io.BytesIO(bytes(rebuilt)), dtype="float32", always_2d=True)
    return sig, int(out_sr), status


def _select_active_window(
    sig: np.ndarray,
    sr: int,
    max_duration_s: float = 15.0,
) -> tuple[np.ndarray, int]:
    """Keep full signal if <= max_duration_s, else select highest-energy contiguous window."""
    if sig.ndim == 1:
        sig_2d = sig[:, None]
    else:
        sig_2d = sig
    n = sig_2d.shape[0]
    win = int(round(max_duration_s * sr))
    if n <= win:
        return sig, 0
    step = max(1, sr // 2)  # 0.5 s hops
    mono_sq = np.mean(sig_2d.astype(np.float64) ** 2, axis=1)
    csum = np.concatenate(([0.0], np.cumsum(mono_sq)))
    best_i = 0
    best_e = -1.0
    for i in range(0, n - win + 1, step):
        e = csum[i + win] - csum[i]
        if e > best_e:
            best_e = e
            best_i = i
    out = sig[best_i : best_i + win]
    return out, best_i


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _atomic_write_wav(path: Path, data: np.ndarray, sr: int, subtype: str = "PCM_16") -> None:
    tmp = path.with_suffix(".tmp.wav")
    sf.write(str(tmp), data, sr, subtype=subtype)
    os.replace(tmp, path)


def _verify_acoustic_authenticity(path: Path, asset_type: str) -> dict[str, object]:
    """Compute acoustic telemetry and assert real-audio authenticity."""
    if asset_type in ("transfer_function_sofa", "metadata_mat", "array_geometry_xml"):
        size = path.stat().st_size
        if size <= 0:
            raise AssertionError(f"Empty non-audio asset: {path}")
        head = path.read_bytes()[:16]
        if asset_type == "transfer_function_sofa" and not head.startswith(b"\x89HDF"):
            raise AssertionError(f"Invalid SOFA/HDF5 magic for {path}: {head[:8]!r}")
        if asset_type == "metadata_mat" and b"MATLAB" not in head:
            raise AssertionError(f"Invalid MAT magic for {path}: {head!r}")
        if asset_type == "array_geometry_xml" and not head.lstrip().startswith(b"<"):
            raise AssertionError(f"Invalid XML magic for {path}: {head!r}")
        return {
            "asset_type": asset_type,
            "sample_rate": None,
            "channels": None,
            "frames": None,
            "duration_s": None,
            "rms_dbfs": None,
            "peak_dbfs": None,
            "peak_linear": None,
            "top3_fft_bin_power_ratio": None,
            "authenticity_passed": True,
            "assertion_profile": asset_type,
        }

    info = sf.info(str(path))
    data, sr = sf.read(str(path), dtype="float64", always_2d=True)
    if data.size == 0:
        raise AssertionError(f"Empty audio file: {path}")
    if not np.all(np.isfinite(data)):
        raise AssertionError(f"Non-finite samples in {path}")
    peak = float(np.max(np.abs(data)))
    if peak <= 1e-6:
        raise AssertionError(f"All-zero/silent audio in {path} (peak={peak})")
    rms = float(np.sqrt(np.mean(data ** 2)))
    rms_dbfs = 20.0 * math.log10(max(rms, 1e-12))
    peak_dbfs = 20.0 * math.log10(max(peak, 1e-12))
    dur = float(data.shape[0]) / float(sr)

    if asset_type == "audio_continuous":
        if dur < 1.5:
            raise AssertionError(f"Duration < 1.5 s for {path}: {dur:.4f} s")
        if rms_dbfs <= -65.0:
            raise AssertionError(f"RMS <= -65 dBFS for {path}: {rms_dbfs:.2f} dBFS")
    elif asset_type == "impulse_response":
        if dur < 0.002:
            raise AssertionError(f"Impulse response too short for {path}: {dur:.6f} s")
        if peak_dbfs <= -45.0:
            raise AssertionError(f"Impulse response peak too weak for {path}: {peak_dbfs:.2f} dBFS")
    else:
        raise ValueError(f"Unknown asset_type: {asset_type}")

    # Anti-pure-sine test via averaged Hann-windowed power spectrum on mono mix
    mono = np.mean(data, axis=1)
    nfft = min(2048, max(256, 1 << (len(mono) - 1).bit_length()))
    if len(mono) < nfft:
        seg = np.pad(mono, (0, nfft - len(mono)))
        win = np.hanning(nfft)
        psd = np.abs(np.fft.rfft(seg * win)) ** 2
    else:
        hop = max(1, nfft // 2)
        win = np.hanning(nfft)
        n_frames = min(64, 1 + (len(mono) - nfft) // hop)
        psd = np.zeros(nfft // 2 + 1, dtype=np.float64)
        stride = max(1, (len(mono) - nfft) // max(1, n_frames))
        for k in range(n_frames):
            s = k * stride
            frame = mono[s : s + nfft]
            if len(frame) < nfft:
                break
            psd += np.abs(np.fft.rfft(frame * win)) ** 2
    # Ignore DC and sub-20 Hz bins
    min_bin = max(1, int(math.ceil(20.0 * nfft / sr)))
    ac_psd = psd[min_bin:]
    total_p = float(np.sum(ac_psd))
    if total_p <= 1e-24:
        raise AssertionError(f"Zero AC spectral energy in {path}")
    peak_idx = int(np.argmax(ac_psd))
    lo = max(0, peak_idx - 1)
    hi = min(len(ac_psd), peak_idx + 2)
    top3_ratio = float(np.sum(ac_psd[lo:hi]) / total_p)
    if top3_ratio >= 0.95:
        raise AssertionError(
            f"Suspected pure sine wave in {path}: top-3 bin power ratio = {top3_ratio:.4f}"
        )

    return {
        "asset_type": asset_type,
        "sample_rate": int(sr),
        "channels": int(data.shape[1]),
        "frames": int(data.shape[0]),
        "duration_s": round(dur, 4),
        "rms_dbfs": round(rms_dbfs, 2),
        "peak_dbfs": round(peak_dbfs, 2),
        "peak_linear": round(peak, 6),
        "top3_fft_bin_power_ratio": round(top3_ratio, 4),
        "format": str(info.format),
        "subtype": str(info.subtype),
        "authenticity_passed": True,
        "assertion_profile": asset_type,
    }


def _build_catalog_specs() -> list[dict[str, object]]:
    """Return ordered catalog of all 12 real dataset families."""
    specs: list[dict[str, object]] = [
        # 1. LOCATA (5 tasks, ODC-By 1.0, ZIP64 Range)
        {
            "key": "locata_t1_dicit_4ch",
            "category": "01_LOCATA",
            "dataset": "LOCATA Corpus Task 1 (Single Static Source, DICIT 15-mic -> 4-ch)",
            "license": "ODC-By-1.0",
            "asset_type": "audio_continuous",
            "filename": "locata_t1_dicit_4ch.wav",
            "method": "locata_zip_4ch",
            "url": LOCATA_DEV_ZIP,
            "member": "dev/task1/recording1/dicit/audio_array_dicit.wav",
            "channels": [0, 1, 2, 3],
            "max_duration_s": 15.0,
        },
        {
            "key": "locata_t2_dicit_4ch",
            "category": "01_LOCATA",
            "dataset": "LOCATA Corpus Task 2 (Dual Static Overlapping, DICIT 15-mic -> 4-ch)",
            "license": "ODC-By-1.0",
            "asset_type": "audio_continuous",
            "filename": "locata_t2_dicit_4ch.wav",
            "method": "locata_zip_4ch",
            "url": LOCATA_DEV_ZIP,
            "member": "dev/task2/recording1/dicit/audio_array_dicit.wav",
            "channels": [0, 1, 2, 3],
            "max_duration_s": 15.0,
        },
        {
            "key": "locata_t3_moving_4ch",
            "category": "01_LOCATA",
            "dataset": "LOCATA Corpus Task 3 (Single Moving Walking Talker, 12-mic -> 4-ch)",
            "license": "ODC-By-1.0",
            "asset_type": "audio_continuous",
            "filename": "locata_t3_moving_4ch.wav",
            "method": "locata_zip_4ch",
            "url": LOCATA_DEV_ZIP,
            "member": "dev/task3/recording1/benchmark2/audio_array_benchmark2.wav",
            "channels": [0, 1, 2, 3],
            "max_duration_s": 15.0,
        },
        {
            "key": "locata_t4_crossing_4ch",
            "category": "01_LOCATA",
            "dataset": "LOCATA Corpus Task 4 (Dual Moving Crossing Talkers, 4-mic Dummy Head)",
            "license": "ODC-By-1.0",
            "asset_type": "audio_continuous",
            "filename": "locata_t4_crossing_4ch.wav",
            "method": "locata_zip_4ch",
            "url": LOCATA_DEV_ZIP,
            "member": "dev/task4/recording1/dummy/audio_array_dummy.wav",
            "channels": [0, 1, 2, 3],
            "max_duration_s": 15.0,
        },
        {
            "key": "locata_t5_robot_4ch",
            "category": "01_LOCATA",
            "dataset": "LOCATA Corpus Task 5 (Moving Robot Head Array Self-Rotation, 12-mic -> 4-ch)",
            "license": "ODC-By-1.0",
            "asset_type": "audio_continuous",
            "filename": "locata_t5_robot_4ch.wav",
            "method": "locata_zip_4ch",
            "url": LOCATA_DEV_ZIP,
            "member": "dev/task5/recording1/benchmark2/audio_array_benchmark2.wav",
            "channels": [0, 1, 2, 3],
            "max_duration_s": 15.0,
        },
        # 2. DEMAND (3 environments, CC BY 4.0, HTTP Range ZIP ch01..ch04 -> 4-ch)
        {
            "key": "demand_omeeting_4ch",
            "category": "02_DEMAND",
            "dataset": "DEMAND 16k OMEETING (Real Meeting Room Background, ch01..ch04)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "demand_omeeting_4ch.wav",
            "method": "demand_zip_4ch",
            "url": DEMAND_OMEETING_ZIP,
            "members": [f"OMEETING/ch0{i}.wav" for i in range(1, 5)],
            "max_duration_s": 15.0,
        },
        {
            "key": "demand_tcar_4ch",
            "category": "02_DEMAND",
            "dataset": "DEMAND 16k TCAR (Real Moving Vehicle Cabin, ch01..ch04)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "demand_tcar_4ch.wav",
            "method": "demand_zip_4ch",
            "url": DEMAND_TCAR_ZIP,
            "members": [f"TCAR/ch0{i}.wav" for i in range(1, 5)],
            "max_duration_s": 15.0,
        },
        {
            "key": "demand_dkitchen_4ch",
            "category": "02_DEMAND",
            "dataset": "DEMAND 16k DKITCHEN (Real Non-Stationary Kitchen Noise, ch01..ch04)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "demand_dkitchen_4ch.wav",
            "method": "demand_zip_4ch",
            "url": DEMAND_DKITCHEN_ZIP,
            "members": [f"DKITCHEN/ch0{i}.wav" for i in range(1, 5)],
            "max_duration_s": 15.0,
        },
        # 3. STARSS23 (MIT, 4-ch FOA overlapping multi-event)
        {
            "key": "starss23_foa_4ch",
            "category": "03_STARSS23",
            "dataset": "STARSS23 (DCASE2023/24 Real 4-ch FOA Overlapping Multi-Event)",
            "license": "MIT",
            "asset_type": "audio_continuous",
            "filename": "starss23_foa_4ch.wav",
            "method": "zip_audio_trim",
            "url": STARSS23_FOA_ZIP,
            "member": "foa_dev/dev-test-tau/fold4_room16_mix008.wav",
            "max_duration_s": 20.0,
        },
        # 4. LibriWASN (CC BY 4.0, 3 asynchronous smartphones preserving real SRO drift)
        {
            "key": "libriwasn_3phones",
            "category": "04_LibriWASN",
            "dataset": "LibriWASN_200_0L session8 (3 Real Asynchronous Smartphones: Pixel7/Xiaomi/Pixel6a, Raw SRO Preserved)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "method": "libriwasn_3phones",
            "url": LIBRIWASN_200_0L_ZIP,
            "items": [
                (
                    "libriwasn_phone1",
                    "libriwasn_phone1.wav",
                    "LibriWASN/200/0L/overlap_ratio_0.0_sil2.9_3.0_session8_actual0.0/record/Pixel7_ntlab_asn_ID_0.wav",
                ),
                (
                    "libriwasn_phone2",
                    "libriwasn_phone2.wav",
                    "LibriWASN/200/0L/overlap_ratio_0.0_sil2.9_3.0_session8_actual0.0/record/Xiaomi_ntlab_asn_ID_0.wav",
                ),
                (
                    "libriwasn_phone3",
                    "libriwasn_phone3.wav",
                    "LibriWASN/200/0L/overlap_ratio_0.0_sil2.9_3.0_session8_actual0.0/record/Pixel6a_ntlab_asn_ID_0.wav",
                ),
            ],
            "window_duration_s": 30.0,
        },
        # 5. RealMAN (CC BY 4.0, HF AISHELL/RealMAN static & moving 4-ch Mandarin)
        {
            "key": "realman_static_4ch",
            "category": "05_RealMAN",
            "dataset": "RealMAN Test Static Multichannel Mandarin (Car-Electric CH0..CH3)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "realman_static_4ch.wav",
            "method": "realman_rar_4ch",
            "url": REALMAN_STATIC_RAR,
        },
        {
            "key": "realman_moving_4ch",
            "category": "05_RealMAN",
            "dataset": "RealMAN Test Moving Multichannel Mandarin (OfficeRoom3 CH0..CH3)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "realman_moving_4ch.wav",
            "method": "realman_rar_4ch",
            "url": REALMAN_MOVING_RAR,
        },
        # 6. Vibravox (CC BY 4.0, HF Cnam-LMSSC/vibravox synchronized air + bone + rigid in-ear)
        {
            "key": "vibravox_triplet",
            "category": "06_Vibravox",
            "dataset": "Vibravox speech_clean test-00007 row 0 (Synchronized Air + Forehead Bone + Rigid In-Ear)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "method": "vibravox_parquet_triplet",
            "url": VIBRAVOX_PARQUET,
            "items": [
                ("vibravox_air", "vibravox_air.wav", "audio.headset_microphone.bytes"),
                ("vibravox_bone", "vibravox_bone.wav", "audio.forehead_accelerometer.bytes"),
                ("vibravox_inear", "vibravox_inear.wav", "audio.rigid_in_ear_microphone.bytes"),
            ],
        },
        # 7. Microsoft AEC-Challenge (MIT/AS-IS, real blind test doubletalk & far-end singletalk)
        {
            "key": "aec_real_dt_lpb",
            "category": "07_AEC_Challenge",
            "dataset": "Microsoft AEC-Challenge ICASSP2022 Blind Real Doubletalk (Far-end Loopback)",
            "license": "MIT/AS-IS",
            "asset_type": "audio_continuous",
            "filename": "aec_real_dt_lpb.wav",
            "method": "direct_url",
            "url": f"{AEC_MEDIA_BASE}/doubletalk/01a6abc2-a056-4e5e-88fc-e4eb511f2099_doubletalk_lpb.wav",
        },
        {
            "key": "aec_real_dt_mic",
            "category": "07_AEC_Challenge",
            "dataset": "Microsoft AEC-Challenge ICASSP2022 Blind Real Doubletalk (Near-end Mic)",
            "license": "MIT/AS-IS",
            "asset_type": "audio_continuous",
            "filename": "aec_real_dt_mic.wav",
            "method": "direct_url",
            "url": f"{AEC_MEDIA_BASE}/doubletalk/01a6abc2-a056-4e5e-88fc-e4eb511f2099_doubletalk_mic.wav",
        },
        {
            "key": "aec_real_stfe_lpb",
            "category": "07_AEC_Challenge",
            "dataset": "Microsoft AEC-Challenge ICASSP2022 Blind Real Far-End Singletalk (Loopback)",
            "license": "MIT/AS-IS",
            "asset_type": "audio_continuous",
            "filename": "aec_real_stfe_lpb.wav",
            "method": "direct_url",
            "url": f"{AEC_MEDIA_BASE}/farend-singletalk/01cfd5ea-24ce-496b-a37c-8ae8dbfa07a3_farend-singletalk_lpb.wav",
        },
        {
            "key": "aec_real_stfe_mic",
            "category": "07_AEC_Challenge",
            "dataset": "Microsoft AEC-Challenge ICASSP2022 Blind Real Far-End Singletalk (Near-end Mic)",
            "license": "MIT/AS-IS",
            "asset_type": "audio_continuous",
            "filename": "aec_real_stfe_mic.wav",
            "method": "direct_url",
            "url": f"{AEC_MEDIA_BASE}/farend-singletalk/01cfd5ea-24ce-496b-a37c-8ae8dbfa07a3_farend-singletalk_mic.wav",
        },
        # 8. SADIE II KU100 HRIRs (Apache-2.0, Zenodo 12092466)
        *[
            {
                "key": f"hrir_sadie_d2_azi_{az:03d}",
                "category": "08_SADIE_II",
                "dataset": f"SADIE II Subject D2 KU100 Real HRIR (48 kHz, Azimuth {az} deg, Elevation 0 deg)",
                "license": "Apache-2.0",
                "asset_type": "impulse_response",
                "filename": f"hrir_sadie_d2_azi_{az:03d}.wav",
                "method": "zip_raw_member",
                "url": SADIE_D2_ZIP,
                "member": f"D2/D2_HRIR_WAV/48K_24bit/azi_{az},0_ele_0,0.wav",
            }
            for az in (0, 30, 60, 300, 330)
        ],
        # 9. Denk Hearpiece (CC BY-SA 4.0, Zenodo Concept 3733190 -> v4280526)
        {
            "key": "denk_hearpiece_driver_sofa",
            "category": "09_Denk_Hearpiece",
            "dataset": "Denk Hearpiece Measured In-Ear Driver Transfer Function (AU05RD24 DV0001_1 SOFA)",
            "license": "CC-BY-SA-4.0",
            "asset_type": "transfer_function_sofa",
            "filename": "denk_hearpiece_driver_AU05RD24_DV0001_1.sofa",
            "method": "zip_raw_member",
            "url": DENK_DRIVER_SOFA_ZIP,
            "member": "DriverResponse_AU05RD24_DV0001_1.sofa",
        },
        {
            "key": "denk_hearpiece_c_devices",
            "category": "09_Denk_Hearpiece",
            "dataset": "Denk Hearpiece Device Catalog Metadata (c_devices.mat)",
            "license": "CC-BY-SA-4.0",
            "asset_type": "metadata_mat",
            "filename": "denk_hearpiece_c_devices.mat",
            "method": "direct_url",
            "url": DENK_DEVICES_MAT,
        },
        {
            "key": "denk_hearpiece_c_subjects",
            "category": "09_Denk_Hearpiece",
            "dataset": "Denk Hearpiece Subject Catalog Metadata (c_subjects.mat)",
            "license": "CC-BY-SA-4.0",
            "asset_type": "metadata_mat",
            "filename": "denk_hearpiece_c_subjects.mat",
            "method": "direct_url",
            "url": DENK_SUBJECTS_MAT,
        },
        # 10. OpenSLR SLR28 Real 8-ch RIRs + AISHELL-3 Mandarin + LibriSpeech English dry speech
        {
            "key": "zh_male_1",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "AISHELL-3 Mandarin Dry Speech (Male SSB00730202)",
            "license": "Apache-2.0",
            "asset_type": "audio_continuous",
            "filename": "zh_male_1_SSB00730202.wav",
            "method": "direct_url",
            "url": f"https://huggingface.co/datasets/AISHELL/AISHELL-3/resolve/{AISHELL3_REV}/test/wav/SSB0073/SSB00730202.wav",
        },
        {
            "key": "zh_female_1",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "AISHELL-3 Mandarin Dry Speech (Female SSB00050353)",
            "license": "Apache-2.0",
            "asset_type": "audio_continuous",
            "filename": "zh_female_1_SSB00050353.wav",
            "method": "direct_url",
            "url": f"https://huggingface.co/datasets/AISHELL/AISHELL-3/resolve/{AISHELL3_REV}/test/wav/SSB0005/SSB00050353.wav",
        },
        {
            "key": "en_male_1",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "LibriSpeech test-clean English Dry Speech (Male 1320-122617-0005)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "en_male_1_1320-122617-0005.flac",
            "method": "hf_librispeech_row",
            "row_offset": 83,
            "utterance_id": "1320-122617-0005",
            "url": "https://www.openslr.org/12 (test-clean/1320/122617/1320-122617-0005.flac)",
        },
        {
            "key": "en_female_1",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "LibriSpeech test-clean English Dry Speech (Female 3575-170457-0051)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "en_female_1_3575-170457-0051.flac",
            "method": "hf_librispeech_row",
            "row_offset": 420,
            "utterance_id": "3575-170457-0051",
            "url": "https://www.openslr.org/12 (test-clean/3575/170457/3575-170457-0051.flac)",
        },
        {
            "key": "rir_large_8ch",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "OpenSLR SLR28 REVERB 2014 Real 8-ch Large Room RIR",
            "license": "Apache-2.0",
            "asset_type": "impulse_response",
            "filename": "rir_large_8ch_RVB2014_largeroom1_far_angla.wav",
            "method": "zip_raw_member",
            "url": SLR28_ZIP,
            "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_rir_largeroom1_far_angla.wav",
        },
        {
            "key": "rir_medium_8ch",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "OpenSLR SLR28 REVERB 2014 Real 8-ch Medium Room RIR",
            "license": "Apache-2.0",
            "asset_type": "impulse_response",
            "filename": "rir_medium_8ch_RVB2014_mediumroom1_far_angla.wav",
            "method": "zip_raw_member",
            "url": SLR28_ZIP,
            "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_rir_mediumroom1_far_angla.wav",
        },
        {
            "key": "rir_small_8ch",
            "category": "10_SLR28_AISHELL3_LibriSpeech",
            "dataset": "OpenSLR SLR28 REVERB 2014 Real 8-ch Small Room RIR",
            "license": "Apache-2.0",
            "asset_type": "impulse_response",
            "filename": "rir_small_8ch_RVB2014_smallroom1_near_angla.wav",
            "method": "zip_raw_member",
            "url": SLR28_ZIP,
            "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_rir_smallroom1_near_angla.wav",
        },
        # 11. Pyramic 48-ch Acoustic Imaging WAV (CC BY 4.0) + FAN-01 Ring64 Array XML (BSD-3-Clause)
        {
            "key": "ch12_real_imaging",
            "category": "11_Pyramic_FAN01",
            "dataset": "Pyramic 48-ch MEMS Array Real Acoustic Imaging Recording (fq_sample1_spkr1_angle14)",
            "license": "CC-BY-4.0",
            "asset_type": "audio_continuous",
            "filename": "ch12_real_imaging.wav",
            "method": "tgz_first_wav",
            "url": PYRAMIC_SAMPLE1_TGZ,
        },
        {
            "key": "fan01_ring64_xml",
            "category": "11_Pyramic_FAN01",
            "dataset": "FAN-01 Axial Fan 64-ch Spiral Array Geometry (Acoular ring64.xml)",
            "license": "BSD-3-Clause",
            "asset_type": "array_geometry_xml",
            "filename": "fan01_ring64.xml",
            "method": "direct_url",
            "url": FAN01_RING64_XML,
        },
        # 12. DREGON Real 8-ch Quadcopter Free-Flight Ego-Noise (Inria Academic Open)
        {
            "key": "dregon_robot_egonoise",
            "category": "12_DREGON",
            "dataset": "DREGON Free-Flight 8-ch Quadcopter Ego-Noise + Speech (room1, 44.1 kHz)",
            "license": "Inria-Academic-Open",
            "asset_type": "audio_continuous",
            "filename": "dregon_robot_egonoise.wav",
            "method": "wav_prefix_range",
            "url": DREGON_FREEFLIGHT_WAV,
            "max_bytes": 12 * 1024 * 1024,
        },
    ]
    return specs


def _expected_item_keys() -> list[tuple[str, str, str]]:
    """Return list of (item_key, filename, asset_type) for --check verification."""
    out: list[tuple[str, str, str]] = []
    for spec in _build_catalog_specs():
        method = str(spec["method"])
        atype = str(spec["asset_type"])
        if method in ("libriwasn_3phones", "vibravox_parquet_triplet"):
            for k, fn, _ in spec["items"]:  # type: ignore[index]
                out.append((str(k), str(fn), atype))
        else:
            out.append((str(spec["key"]), str(spec["filename"]), atype))
    return out


def fetch_all(cache_dir: Path, *, check_only: bool = False) -> dict[str, object]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = cache_dir / MANIFEST_FILENAME

    if check_only:
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Missing cache manifest: {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entries = manifest.get("datasets", {})
        for key, filename, asset_type in _expected_item_keys():
            if key not in entries:
                raise KeyError(f"Missing dataset entry in manifest: {key}")
            rec = entries[key]
            if rec.get("status") != "ok":
                raise RuntimeError(f"Dataset entry {key} is not status=ok: {rec.get('status')}")
            fpath = cache_dir / filename
            if not fpath.is_file():
                raise FileNotFoundError(f"Missing cached file: {fpath}")
            actual_sha = _sha256_file(fpath)
            if actual_sha != rec.get("sha256"):
                raise ValueError(f"SHA-256 mismatch for {fpath}: {actual_sha} != {rec.get('sha256')}")
            _verify_acoustic_authenticity(fpath, asset_type)
        return manifest

    # Load previous manifest if present to preserve provenance on cached files
    prev_entries: dict[str, dict[str, object]] = {}
    if manifest_path.is_file():
        try:
            prev_entries = json.loads(manifest_path.read_text(encoding="utf-8")).get("datasets", {})
        except Exception:
            prev_entries = {}

    zip_indices: dict[str, dict[str, tuple[int, int, int, int, int]]] = {}
    records: dict[str, dict[str, object]] = {}
    skipped: list[dict[str, object]] = []

    def get_zip_index(zurl: str) -> dict[str, tuple[int, int, int, int, int]]:
        if zurl not in zip_indices:
            print(f"[index] Loading ZIP/ZIP64 central directory: {zurl}", flush=True)
            zip_indices[zurl] = _load_remote_zip_index(zurl)
        return zip_indices[zurl]

    def finalize_entry(
        *,
        key: str,
        category: str,
        dataset: str,
        license_id: str,
        asset_type: str,
        filename: str,
        url: str,
        http_status: int,
        extra: dict[str, object] | None = None,
    ) -> None:
        fpath = cache_dir / filename
        telemetry = _verify_acoustic_authenticity(fpath, asset_type)
        rec: dict[str, object] = {
            "key": key,
            "category": category,
            "dataset": dataset,
            "license": license_id,
            "status": "ok",
            "filename": filename,
            "path": str(fpath),
            "bytes": fpath.stat().st_size,
            "sha256": _sha256_file(fpath),
            "source_url": url,
            "http_status": http_status,
            **telemetry,
        }
        if extra:
            rec.update(extra)
        records[key] = rec
        dur_str = f"{rec['duration_s']}s" if rec["duration_s"] is not None else f"{rec['bytes']}B"
        rms_str = f"{rec['rms_dbfs']}dBFS" if rec["rms_dbfs"] is not None else rec["asset_type"]
        print(f"  [ok] {key}: {filename} ({dur_str}, ch={rec['channels']}, sr={rec['sample_rate']}, {rms_str})", flush=True)

    for spec in _build_catalog_specs():
        method = str(spec["method"])
        category = str(spec["category"])
        dataset = str(spec["dataset"])
        license_id = str(spec["license"])
        asset_type = str(spec["asset_type"])
        url = str(spec["url"])

        try:
            if method == "libriwasn_3phones":
                items: list[tuple[str, str, str]] = spec["items"]  # type: ignore[assignment]
                if all((cache_dir / fn).is_file() for _, fn, _ in items):
                    print(f"[cached] libriwasn_3phones (3 files)", flush=True)
                    for k, fn, member in items:
                        prev = prev_entries.get(k, {})
                        finalize_entry(
                            key=k,
                            category=category,
                            dataset=f"{dataset} [{Path(member).name}]",
                            license_id=license_id,
                            asset_type=asset_type,
                            filename=fn,
                            url=url,
                            http_status=int(prev.get("http_status", 206)),
                            extra={
                                "archive_member": member,
                                "sro_preserved_sample_offset": prev.get("sro_preserved_sample_offset"),
                            },
                        )
                    continue

                print(f"[fetch] libriwasn_3phones -> 3 asynchronous phone streams", flush=True)
                zidx = get_zip_index(url)
                raw_sigs: list[tuple[str, str, str, np.ndarray, int, int]] = []
                for k, fn, member in items:
                    wav_bytes, st = _extract_remote_zip_member(url, zidx, member)
                    sig, sr = sf.read(io.BytesIO(wav_bytes), dtype="float32", always_2d=False)
                    raw_sigs.append((k, fn, member, sig, int(sr), st))
                # Pick active window on phone1, then slice IDENTICAL integer sample indices
                # on all 3 phones without resampling so true physical SRO drift is preserved
                min_len = min(len(x[3]) for x in raw_sigs)
                sr0 = raw_sigs[0][4]
                win_s = float(spec["window_duration_s"])
                _, start_idx = _select_active_window(raw_sigs[0][3][:min_len], sr0, max_duration_s=win_s)
                win_frames = min(min_len - start_idx, int(round(win_s * sr0)))
                for k, fn, member, sig, sr, st in raw_sigs:
                    clipped = sig[start_idx : start_idx + win_frames]
                    _atomic_write_wav(cache_dir / fn, clipped, sr, subtype="PCM_16")
                    finalize_entry(
                        key=k,
                        category=category,
                        dataset=f"{dataset} [{Path(member).name}]",
                        license_id=license_id,
                        asset_type=asset_type,
                        filename=fn,
                        url=url,
                        http_status=st,
                        extra={
                            "archive_member": member,
                            "sro_preserved_sample_offset": int(start_idx),
                        },
                    )
                continue

            if method == "vibravox_parquet_triplet":
                items_v: list[tuple[str, str, str]] = spec["items"]  # type: ignore[assignment]
                if all((cache_dir / fn).is_file() for _, fn, _ in items_v):
                    print(f"[cached] vibravox_triplet (3 files)", flush=True)
                    for k, fn, col_path in items_v:
                        prev = prev_entries.get(k, {})
                        finalize_entry(
                            key=k,
                            category=category,
                            dataset=f"{dataset} [{col_path}]",
                            license_id=license_id,
                            asset_type=asset_type,
                            filename=fn,
                            url=url,
                            http_status=int(prev.get("http_status", 206)),
                            extra={"parquet_column": col_path},
                        )
                    continue

                print(f"[fetch] vibravox_triplet via Parquet Range -> 3 synchronized sensors", flush=True)
                extracted, st = _fetch_vibravox_parquet_pair(url)
                for k, fn, col_path in items_v:
                    _atomic_write_bytes(cache_dir / fn, extracted[k])
                    finalize_entry(
                        key=k,
                        category=category,
                        dataset=f"{dataset} [{col_path}]",
                        license_id=license_id,
                        asset_type=asset_type,
                        filename=fn,
                        url=url,
                        http_status=st,
                        extra={"parquet_column": col_path},
                    )
                continue

            # Single-output specs
            key = str(spec["key"])
            filename = str(spec["filename"])
            out_path = cache_dir / filename
            extra_meta: dict[str, object] = {}

            if out_path.is_file():
                print(f"[cached] {key} -> {filename}", flush=True)
                prev = prev_entries.get(key, {})
                http_status = int(prev.get("http_status", 200))
                for ek in ("archive_member", "archive_members", "selected_channels", "utterance_id", "trim_start_sample"):
                    if ek in prev:
                        extra_meta[ek] = prev[ek]
                finalize_entry(
                    key=key,
                    category=category,
                    dataset=dataset,
                    license_id=license_id,
                    asset_type=asset_type,
                    filename=filename,
                    url=url,
                    http_status=http_status,
                    extra=extra_meta,
                )
                continue

            print(f"[fetch] {key} ({method}) -> {filename}", flush=True)
            if method == "locata_zip_4ch":
                zidx = get_zip_index(url)
                member = str(spec["member"])
                wav_bytes, http_status = _extract_remote_zip_member(url, zidx, member)
                sig, sr = sf.read(io.BytesIO(wav_bytes), dtype="float32", always_2d=True)
                ch_sel = [int(c) for c in spec["channels"]]  # type: ignore[index]
                sig = sig[:, ch_sel]
                sig, trim_start = _select_active_window(sig, int(sr), max_duration_s=float(spec["max_duration_s"]))
                _atomic_write_wav(out_path, sig, int(sr), subtype="PCM_16")
                extra_meta = {
                    "archive_member": member,
                    "selected_channels": ch_sel,
                    "trim_start_sample": int(trim_start),
                }

            elif method == "demand_zip_4ch":
                zidx = get_zip_index(url)
                members = [str(m) for m in spec["members"]]  # type: ignore[index]
                ch_tracks = []
                sr_ref = None
                http_status = 206
                for m in members:
                    wb, st = _extract_remote_zip_member(url, zidx, m)
                    http_status = st
                    s, sr = sf.read(io.BytesIO(wb), dtype="float32", always_2d=False)
                    if s.ndim > 1:
                        s = s[:, 0]
                    sr_ref = int(sr) if sr_ref is None else sr_ref
                    ch_tracks.append(s)
                assert sr_ref is not None
                min_len = min(len(t) for t in ch_tracks)
                arr = np.stack([t[:min_len] for t in ch_tracks], axis=1)
                arr, trim_start = _select_active_window(arr, sr_ref, max_duration_s=float(spec["max_duration_s"]))
                _atomic_write_wav(out_path, arr, sr_ref, subtype="PCM_16")
                extra_meta = {"archive_members": members, "trim_start_sample": int(trim_start)}

            elif method == "zip_audio_trim":
                zidx = get_zip_index(url)
                member = str(spec["member"])
                wb, http_status = _extract_remote_zip_member(url, zidx, member)
                sig, sr = sf.read(io.BytesIO(wb), dtype="float32", always_2d=True)
                sig, trim_start = _select_active_window(sig, int(sr), max_duration_s=float(spec["max_duration_s"]))
                _atomic_write_wav(out_path, sig, int(sr), subtype="PCM_16")
                extra_meta = {"archive_member": member, "trim_start_sample": int(trim_start)}

            elif method == "zip_raw_member":
                zidx = get_zip_index(url)
                member = str(spec["member"])
                raw, http_status = _extract_remote_zip_member(url, zidx, member)
                _atomic_write_bytes(out_path, raw)
                extra_meta = {"archive_member": member}

            elif method == "realman_rar_4ch":
                arr, sr, utt_id, http_status = _extract_realman_4ch_from_rar_prefix(url)
                _atomic_write_wav(out_path, arr, sr, subtype="PCM_16")
                extra_meta = {"utterance_id": utt_id, "selected_channels": [0, 1, 2, 3]}

            elif method == "direct_url":
                raw, http_status, _ = _http_get(url, timeout=90)
                _atomic_write_bytes(out_path, raw)

            elif method == "hf_librispeech_row":
                api_url = LIBRISPEECH_API.format(offset=int(spec["row_offset"]))
                payload_b, _, _ = _http_get(api_url, timeout=60)
                payload = json.loads(payload_b.decode("utf-8"))
                row = payload["rows"][0]["row"]
                if row["id"] != spec["utterance_id"]:
                    raise RuntimeError(f"LibriSpeech row mismatch: {row['id']} != {spec['utterance_id']}")
                aud_url = row["audio"][0]["src"]
                raw, http_status, _ = _http_get(aud_url, timeout=60)
                _atomic_write_bytes(out_path, raw)
                extra_meta = {"utterance_id": row["id"]}

            elif method == "tgz_first_wav":
                wav_bytes, member_name, http_status = _extract_first_wav_from_tgz_prefix(url)
                _atomic_write_bytes(out_path, wav_bytes)
                extra_meta = {"archive_member": member_name}

            elif method == "wav_prefix_range":
                sig, sr, http_status = _fetch_wav_prefix_range(url, max_bytes=int(spec["max_bytes"]))
                _atomic_write_wav(out_path, sig, sr, subtype="PCM_16")
                extra_meta = {"prefix_bytes": int(spec["max_bytes"])}

            else:
                raise ValueError(f"Unknown method: {method}")

            finalize_entry(
                key=key,
                category=category,
                dataset=dataset,
                license_id=license_id,
                asset_type=asset_type,
                filename=filename,
                url=url,
                http_status=http_status,
                extra=extra_meta,
            )

        except Exception as exc:
            print(f"[ERROR] {spec.get('key')}: {exc}", flush=True)
            skipped.append(
                {
                    "key": spec.get("key"),
                    "category": category,
                    "dataset": dataset,
                    "license": license_id,
                    "source_url": url,
                    "status": "failed",
                    "error": str(exc),
                }
            )

    manifest: dict[str, object] = {
        "schema_version": "3.0",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cache_dir": str(cache_dir),
        "ok_count": len(records),
        "failed_count": len(skipped),
        "datasets": records,
        "skipped_or_failed": skipped,
    }
    tmp_m = manifest_path.with_suffix(".json.tmp")
    tmp_m.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_m, manifest_path)
    print(
        f"[done] ok={len(records)} failed={len(skipped)} manifest={manifest_path}",
        flush=True,
    )
    if skipped:
        raise RuntimeError(f"{len(skipped)} dataset item(s) failed to fetch; see {manifest_path}")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"External cache directory (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify cached files, SHA-256 digests, and acoustic authenticity without downloading.",
    )
    args = parser.parse_args(argv)
    manifest = fetch_all(args.cache_dir, check_only=args.check)
    if args.check:
        print(
            f"[check ok] Verified {manifest['ok_count']} real dataset assets in {args.cache_dir}",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
