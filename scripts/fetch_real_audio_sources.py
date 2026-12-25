#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch curated open-licensed real speech, RIR, noise, and HRIR assets.

Downloads only the small exact files needed for the 12-group real-audio
listening clinic into an external cache directory (default:
``/tmp/masp_real_audio_cache``) so multi-gigabyte upstream archives are never
copied into the git repository.

Sources & Licenses (all permissive / attribution-only, zero ShareAlike):
1. AISHELL-3 (Apache-2.0): 2 male + 2 female Mandarin recordings (44.1 kHz).
2. LibriSpeech test-clean / OpenSLR SLR12 (CC BY 4.0): 2 male + 2 female
   English recordings (16 kHz).
3. OpenSLR SLR28 RIRS_NOISES (Apache-2.0): 3 real 8-ch REVERB 2014 room RIRs
   (T60 ~0.22 s, 0.52 s, 0.75 s) + 1 real 8-ch room noise + 3 real point-source
   noises (broadband, mechanical/fan, low-frequency wind/rumble), extracted via
   HTTP Range requests from the official ZIP without downloading the 1.3 GB pack.
4. SADIE II Database Subject D2 / KU100 Dummy Head (Apache-2.0, Zenodo 12092466):
   5 measured horizontal-plane binaural HRIRs (0, 30, 60, 300, 330 deg),
   extracted via HTTP Range requests.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import urllib.request
import zlib

import soundfile as sf

DEFAULT_CACHE_DIR = Path("/tmp/masp_real_audio_cache")
USER_AGENT = "curl/8.4.0"

AISHELL3_REV = "f20d5db4a31fe779ef07bb1af4ea92da5c786622"
SLR28_URL = "https://openslr.elda.org/resources/28/rirs_noises.zip"
SADIE_D2_URL = "https://zenodo.org/api/records/12092466/files/D2.zip/content"
LIBRISPEECH_API = (
    "https://datasets-server.huggingface.co/rows"
    "?dataset=openslr/librispeech_asr&config=clean&split=test&offset={offset}&length=1"
)

SOURCE_SPECS: list[dict[str, object]] = [
    # --- Real Mandarin Speech: AISHELL-3 (Apache-2.0) ---
    {
        "key": "zh_male_1",
        "kind": "speech",
        "language": "zh",
        "gender": "male",
        "dataset": "AISHELL-3",
        "utterance_id": "SSB00730202",
        "speaker_id": "SSB0073",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Beijing Shell Shell Technology Co., Ltd. (AISHELL-3, OpenSLR SLR93 / HuggingFace AISHELL/AISHELL-3)",
        "method": "direct_url",
        "url": f"https://huggingface.co/datasets/AISHELL/AISHELL-3/resolve/{AISHELL3_REV}/test/wav/SSB0073/SSB00730202.wav",
        "filename": "zh_male_1_SSB00730202.wav",
    },
    {
        "key": "zh_male_2",
        "kind": "speech",
        "language": "zh",
        "gender": "male",
        "dataset": "AISHELL-3",
        "utterance_id": "SSB01390432",
        "speaker_id": "SSB0139",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Beijing Shell Shell Technology Co., Ltd. (AISHELL-3, OpenSLR SLR93 / HuggingFace AISHELL/AISHELL-3)",
        "method": "direct_url",
        "url": f"https://huggingface.co/datasets/AISHELL/AISHELL-3/resolve/{AISHELL3_REV}/test/wav/SSB0139/SSB01390432.wav",
        "filename": "zh_male_2_SSB01390432.wav",
    },
    {
        "key": "zh_female_1",
        "kind": "speech",
        "language": "zh",
        "gender": "female",
        "dataset": "AISHELL-3",
        "utterance_id": "SSB00050353",
        "speaker_id": "SSB0005",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Beijing Shell Shell Technology Co., Ltd. (AISHELL-3, OpenSLR SLR93 / HuggingFace AISHELL/AISHELL-3)",
        "method": "direct_url",
        "url": f"https://huggingface.co/datasets/AISHELL/AISHELL-3/resolve/{AISHELL3_REV}/test/wav/SSB0005/SSB00050353.wav",
        "filename": "zh_female_1_SSB00050353.wav",
    },
    {
        "key": "zh_female_2",
        "kind": "speech",
        "language": "zh",
        "gender": "female",
        "dataset": "AISHELL-3",
        "utterance_id": "SSB01220090",
        "speaker_id": "SSB0122",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Beijing Shell Shell Technology Co., Ltd. (AISHELL-3, OpenSLR SLR93 / HuggingFace AISHELL/AISHELL-3)",
        "method": "direct_url",
        "url": f"https://huggingface.co/datasets/AISHELL/AISHELL-3/resolve/{AISHELL3_REV}/test/wav/SSB0122/SSB01220090.wav",
        "filename": "zh_female_2_SSB01220090.wav",
    },
    # --- Real English Speech: LibriSpeech test-clean (CC BY 4.0) ---
    {
        "key": "en_male_1",
        "kind": "speech",
        "language": "en",
        "gender": "male",
        "dataset": "LibriSpeech test-clean (OpenSLR SLR12)",
        "utterance_id": "1320-122617-0005",
        "speaker_id": "1320",
        "license": "CC-BY-4.0",
        "license_file": "LICENSE-CC-BY-4.0.txt",
        "attribution": "Vassil Panayotov, Guoguo Chen, Daniel Povey, Sanjeev Khudanpur (LibriSpeech ASR Corpus, OpenSLR SLR12)",
        "method": "hf_librispeech_row",
        "row_offset": 83,
        "canonical_url": "https://www.openslr.org/12 (test-clean/1320/122617/1320-122617-0005.flac)",
        "filename": "en_male_1_1320-122617-0005.flac",
    },
    {
        "key": "en_male_2",
        "kind": "speech",
        "language": "en",
        "gender": "male",
        "dataset": "LibriSpeech test-clean (OpenSLR SLR12)",
        "utterance_id": "7176-92135-0041",
        "speaker_id": "7176",
        "license": "CC-BY-4.0",
        "license_file": "LICENSE-CC-BY-4.0.txt",
        "attribution": "Vassil Panayotov, Guoguo Chen, Daniel Povey, Sanjeev Khudanpur (LibriSpeech ASR Corpus, OpenSLR SLR12)",
        "method": "hf_librispeech_row",
        "row_offset": 702,
        "canonical_url": "https://www.openslr.org/12 (test-clean/7176/92135/7176-92135-0041.flac)",
        "filename": "en_male_2_7176-92135-0041.flac",
    },
    {
        "key": "en_female_1",
        "kind": "speech",
        "language": "en",
        "gender": "female",
        "dataset": "LibriSpeech test-clean (OpenSLR SLR12)",
        "utterance_id": "3575-170457-0051",
        "speaker_id": "3575",
        "license": "CC-BY-4.0",
        "license_file": "LICENSE-CC-BY-4.0.txt",
        "attribution": "Vassil Panayotov, Guoguo Chen, Daniel Povey, Sanjeev Khudanpur (LibriSpeech ASR Corpus, OpenSLR SLR12)",
        "method": "hf_librispeech_row",
        "row_offset": 420,
        "canonical_url": "https://www.openslr.org/12 (test-clean/3575/170457/3575-170457-0051.flac)",
        "filename": "en_female_1_3575-170457-0051.flac",
    },
    {
        "key": "en_female_2",
        "kind": "speech",
        "language": "en",
        "gender": "female",
        "dataset": "LibriSpeech test-clean (OpenSLR SLR12)",
        "utterance_id": "1284-1180-0024",
        "speaker_id": "1284",
        "license": "CC-BY-4.0",
        "license_file": "LICENSE-CC-BY-4.0.txt",
        "attribution": "Vassil Panayotov, Guoguo Chen, Daniel Povey, Sanjeev Khudanpur (LibriSpeech ASR Corpus, OpenSLR SLR12)",
        "method": "hf_librispeech_row",
        "row_offset": 853,
        "canonical_url": "https://www.openslr.org/12 (test-clean/1284/1180/1284-1180-0024.flac)",
        "filename": "en_female_2_1284-1180-0024.flac",
    },
    # --- Real Multichannel Room RIRs: OpenSLR SLR28 / REVERB 2014 (Apache-2.0) ---
    {
        "key": "rir_large_8ch",
        "kind": "rir",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (REVERB 2014 Real RIR)",
        "utterance_id": "RVB2014_type1_rir_largeroom1_far_angla",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_rir_largeroom1_far_angla.wav",
        "filename": "rir_large_8ch_RVB2014_largeroom1_far_angla.wav",
    },
    {
        "key": "rir_medium_8ch",
        "kind": "rir",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (REVERB 2014 Real RIR)",
        "utterance_id": "RVB2014_type1_rir_mediumroom1_far_angla",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_rir_mediumroom1_far_angla.wav",
        "filename": "rir_medium_8ch_RVB2014_mediumroom1_far_angla.wav",
    },
    {
        "key": "rir_small_8ch",
        "kind": "rir",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (REVERB 2014 Real RIR)",
        "utterance_id": "RVB2014_type1_rir_smallroom1_near_angla",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_rir_smallroom1_near_angla.wav",
        "filename": "rir_small_8ch_RVB2014_smallroom1_near_angla.wav",
    },
    # --- Real Ambient / Mechanical / Wind Noises: OpenSLR SLR28 (Apache-2.0) ---
    {
        "key": "noise_room_8ch",
        "kind": "noise",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (REVERB 2014 Real Isotropic Room Noise)",
        "utterance_id": "RVB2014_type1_noise_largeroom1_1",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/real_rirs_isotropic_noises/RVB2014_type1_noise_largeroom1_1.wav",
        "filename": "noise_room_8ch_RVB2014_largeroom1_1.wav",
    },
    {
        "key": "noise_mid_steady",
        "kind": "noise",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (Pointsource Real Noise)",
        "utterance_id": "noise-free-sound-0003",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/pointsource_noises/noise-free-sound-0003.wav",
        "filename": "noise_mid_steady_0003.wav",
    },
    {
        "key": "noise_fan_mech",
        "kind": "noise",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (Pointsource Real Mechanical/Fan Noise)",
        "utterance_id": "noise-free-sound-0017",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/pointsource_noises/noise-free-sound-0017.wav",
        "filename": "noise_fan_mech_0017.wav",
    },
    {
        "key": "noise_wind_low",
        "kind": "noise",
        "dataset": "OpenSLR SLR28 RIRS_NOISES (Pointsource Real Low-Frequency Rumble/Wind Noise)",
        "utterance_id": "noise-free-sound-0029",
        "license": "Apache-2.0",
        "license_file": "LICENSE-APACHE-2.0.txt",
        "attribution": "Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur (OpenSLR SLR28 RIRS_NOISES, Apache-2.0)",
        "method": "zip_range",
        "url": SLR28_URL,
        "member": "RIRS_NOISES/pointsource_noises/noise-free-sound-0029.wav",
        "filename": "noise_wind_low_0029.wav",
    },
    # --- Real Measured Binaural HRIRs: SADIE II Subject D2 KU100 (Apache-2.0) ---
    *[
        {
            "key": f"hrir_{az:03d}",
            "kind": "hrir",
            "dataset": "SADIE II Database Subject D2 (KU100 Dummy Head)",
            "utterance_id": f"D2_HRIR_48K_azi_{az},0_ele_0,0",
            "license": "Apache-2.0",
            "license_file": "LICENSE-APACHE-2.0.txt",
            "attribution": "Calum Armstrong, Lewis Thresh, Damian Murphy, Gavin Kearney (University of York SADIE II Database, Zenodo 12092466, Apache-2.0)",
            "method": "zip_range",
            "url": SADIE_D2_URL,
            "member": f"D2/D2_HRIR_WAV/48K_24bit/azi_{az},0_ele_0,0.wav",
            "filename": f"hrir_sadie_d2_azi_{az:03d}.wav",
        }
        for az in (0, 30, 60, 300, 330)
    ],
]


def _http_get(
    url: str,
    *,
    byte_range: tuple[int, int] | None = None,
    timeout: int = 90,
    retries: int = 3,
) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    if byte_range is not None:
        headers["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                print(f"[retry {attempt}/{retries}] {url}: {exc}", flush=True)
    assert last_err is not None
    raise last_err


def _http_content_length(url: str, timeout: int = 30) -> int:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return int(resp.headers["Content-Length"])


def _load_remote_zip_index(url: str) -> dict[str, tuple[int, int, int, int, int]]:
    total_len = _http_content_length(url)
    tail_start = max(0, total_len - 65536)
    tail = _http_get(url, byte_range=(tail_start, total_len - 1), timeout=60)
    eocd_pos = tail.rfind(b"PK\x05\x06")
    if eocd_pos < 0:
        raise RuntimeError(f"ZIP EOCD not found in {url}")
    cd_size, cd_offset = struct.unpack("<II", tail[eocd_pos + 12 : eocd_pos + 20])
    cd = _http_get(url, byte_range=(cd_offset, cd_offset + cd_size - 1), timeout=120)
    index: dict[str, tuple[int, int, int, int, int]] = {}
    pos = 0
    while pos + 46 <= len(cd):
        if cd[pos : pos + 4] != b"PK\x01\x02":
            break
        cm, _, _, crc, cs, us, nl, el, cl = struct.unpack("<HHHIIIHHH", cd[pos + 10 : pos + 34])
        ro = struct.unpack("<I", cd[pos + 42 : pos + 46])[0]
        name = cd[pos + 46 : pos + 46 + nl].decode("utf-8", errors="replace")
        pos += 46 + nl + el + cl
        index[name] = (cm, cs, us, ro, crc)
    return index


def _extract_remote_zip_member(
    url: str,
    index: dict[str, tuple[int, int, int, int, int]],
    member: str,
) -> bytes:
    if member not in index:
        raise KeyError(f"ZIP member not found: {member}")
    cm, cs, us, ro, expected_crc = index[member]
    lh = _http_get(url, byte_range=(ro, ro + 29))
    nl, el = struct.unpack("<HH", lh[26:30])
    data_start = ro + 30 + nl + el
    raw = _http_get(url, byte_range=(data_start, data_start + cs - 1), timeout=45)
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
    return data


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_all(cache_dir: Path, *, check_only: bool = False) -> dict[str, object]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = cache_dir / "SOURCES_CACHE_MANIFEST.json"

    if check_only:
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Missing cache manifest: {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entries = manifest.get("sources", {})
        for spec in SOURCE_SPECS:
            key = str(spec["key"])
            if key not in entries:
                raise KeyError(f"Missing entry in cache manifest: {key}")
            fpath = cache_dir / str(spec["filename"])
            if not fpath.is_file():
                raise FileNotFoundError(f"Missing cached audio file: {fpath}")
            actual = _sha256_file(fpath)
            expected = entries[key]["sha256"]
            if actual != expected:
                raise ValueError(f"SHA-256 mismatch for {fpath}: {actual} != {expected}")
        return manifest

    zip_indices: dict[str, dict[str, tuple[int, int, int, int, int]]] = {}
    records: dict[str, dict[str, object]] = {}

    for spec in SOURCE_SPECS:
        key = str(spec["key"])
        filename = str(spec["filename"])
        out_path = cache_dir / filename
        method = str(spec["method"])

        transcript = None
        if not out_path.is_file():
            print(f"[fetch] {key} ({method}) -> {filename}", flush=True)
            if method == "direct_url":
                data = _http_get(str(spec["url"]))
            elif method == "hf_librispeech_row":
                api_url = LIBRISPEECH_API.format(offset=int(spec["row_offset"]))
                payload = json.loads(_http_get(api_url).decode("utf-8"))
                row = payload["rows"][0]["row"]
                if row["id"] != spec["utterance_id"]:
                    raise RuntimeError(
                        f"LibriSpeech row mismatch at offset {spec['row_offset']}: "
                        f"got {row['id']}, expected {spec['utterance_id']}"
                    )
                transcript = str(row["text"])
                aud_url = row["audio"][0]["src"]
                data = _http_get(aud_url)
            elif method == "zip_range":
                zurl = str(spec["url"])
                if zurl not in zip_indices:
                    print(f"[index] Loading ZIP central directory from {zurl}", flush=True)
                    zip_indices[zurl] = _load_remote_zip_index(zurl)
                data = _extract_remote_zip_member(zurl, zip_indices[zurl], str(spec["member"]))
            else:
                raise ValueError(f"Unknown fetch method: {method}")

            tmp = out_path.with_suffix(out_path.suffix + ".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, out_path)
        else:
            print(f"[cached] {key} -> {filename}", flush=True)
            if method == "hf_librispeech_row":
                # Keep transcript if previously cached
                if manifest_path.is_file():
                    old = json.loads(manifest_path.read_text(encoding="utf-8")).get("sources", {})
                    transcript = old.get(key, {}).get("transcript")

        info = sf.info(str(out_path))
        sha = _sha256_file(out_path)
        rec: dict[str, object] = {
            "key": key,
            "kind": spec["kind"],
            "dataset": spec["dataset"],
            "utterance_id": spec["utterance_id"],
            "license": spec["license"],
            "license_file": spec["license_file"],
            "attribution": spec["attribution"],
            "filename": filename,
            "bytes": out_path.stat().st_size,
            "sha256": sha,
            "sample_rate": int(info.samplerate),
            "channels": int(info.channels),
            "frames": int(info.frames),
            "duration_s": round(float(info.duration), 4),
            "source_url": spec.get("canonical_url") or spec.get("url"),
        }
        if "member" in spec:
            rec["archive_member"] = spec["member"]
        if "language" in spec:
            rec["language"] = spec["language"]
        if "gender" in spec:
            rec["gender"] = spec["gender"]
        if "speaker_id" in spec:
            rec["speaker_id"] = spec["speaker_id"]
        if transcript:
            rec["transcript"] = transcript
        records[key] = rec

    manifest = {
        "schema_version": 1,
        "cache_dir": str(cache_dir),
        "count": len(records),
        "sources": records,
    }
    tmp_m = manifest_path.with_suffix(".json.tmp")
    tmp_m.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_m, manifest_path)
    print(f"[done] Cached {len(records)} real audio source files in {cache_dir}", flush=True)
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
        help="Verify cached files and SHA-256 digests without downloading.",
    )
    args = parser.parse_args(argv)
    manifest = fetch_all(args.cache_dir, check_only=args.check)
    if args.check:
        print(f"[ok] Verified {manifest['count']} cached real audio sources in {args.cache_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
