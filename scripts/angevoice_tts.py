#!/usr/bin/env python3
"""Minimal AngeVoice TTS helper.

This helper intentionally uses only Python standard library.
It calls POST /v1/audio/speech for simple text-to-speech and saved profiles.
For temporary reference-audio clone workflows, use the multipart curl examples.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _join_url(base_url: str, path: str) -> str:
    return base_url.rstrip("/") + "/" + path.lstrip("/")


def _expected_suffix(response_format: str) -> str:
    mapping = {
        "wav": ".wav",
        "pcm": ".pcm",
        "pcm_s16le": ".pcm",
        "mp3": ".mp3",
        "m4a": ".m4a",
        "ogg_opus": ".ogg",
        "telegram_voice": ".ogg",
    }
    return mapping.get(response_format, "")


def _normalize_output_path(out_path: str, response_format: str) -> str:
    expected = _expected_suffix(response_format)
    if not expected:
        return out_path

    path = Path(out_path)
    current = path.suffix.lower()
    if current == expected:
        return str(path)

    if current:
        corrected = path.with_suffix(expected)
    else:
        corrected = Path(str(path) + expected)

    print(
        f"WARNING: --output extension {current or '(none)'} does not match "
        f"--response-format {response_format}; writing to {corrected}",
        file=sys.stderr,
    )
    return str(corrected)


def synthesize(args: argparse.Namespace) -> int:
    base_url = args.base_url or _env("ANGEVOICE_BASE_URL")
    if not base_url:
        print("ERROR: missing ANGEVOICE_BASE_URL or --base-url", file=sys.stderr)
        return 2

    token = args.api_key or _env("ANGEVOICE_API_KEY")
    model = args.model or _env("ANGEVOICE_DEFAULT_MODEL", "kokoro") or "kokoro"
    voice = args.voice or _env("ANGEVOICE_DEFAULT_VOICE", "")
    response_format = args.response_format or _env("ANGEVOICE_DEFAULT_FORMAT", "wav") or "wav"

    payload = {
        "model": model,
        "input": args.text,
        "speed": args.speed,
        "response_format": response_format,
        "response_encoding": "binary",
    }
    if voice:
        payload["voice"] = voice
    if args.zipvoice_num_steps is not None or args.zipvoice_remove_long_sil is not None:
        payload["engine_params"] = {}
        if args.zipvoice_num_steps is not None:
            payload["engine_params"]["zipvoice_num_steps"] = args.zipvoice_num_steps
        if args.zipvoice_remove_long_sil is not None:
            payload["engine_params"]["zipvoice_remove_long_sil"] = args.zipvoice_remove_long_sil

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(
        _join_url(base_url, "/v1/audio/speech"),
        data=data,
        headers=headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            audio = response.read()
            content_type = response.headers.get("Content-Type", "audio/wav")
            request_id = response.headers.get("X-Request-ID", "")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"ERROR: HTTP {exc.code}: {body}", file=sys.stderr)
        if "FFMPEG_DISABLED" in body:
            print(
                "Hint: enable FFmpeg transcoding in AngeVoice Admin: "
                "管理控制台 -> 配置 -> 运行配置 -> 格式转码 -> 启用 FFmpeg 转码, "
                "or retry with --response-format wav.",
                file=sys.stderr,
            )
        return 1
    except urllib.error.URLError as exc:
        print(f"ERROR: request failed: {exc}", file=sys.stderr)
        return 1

    out_path = _normalize_output_path(args.output, response_format)
    out = Path(out_path)
    out.write_bytes(audio)
    print(f"Wrote {len(audio)} bytes to {out}")
    if request_id:
        print(f"X-Request-ID: {request_id}")
    print(f"Content-Type: {content_type}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Call AngeVoice /v1/audio/speech")
    parser.add_argument("text", help="Text to synthesize")
    parser.add_argument("--base-url", default="", help="AngeVoice base URL; defaults to ANGEVOICE_BASE_URL")
    parser.add_argument("--api-key", default="", help="Bearer token; defaults to ANGEVOICE_API_KEY")
    parser.add_argument("--model", default="", help="kokoro, moss, or zipvoice; defaults to ANGEVOICE_DEFAULT_MODEL or kokoro")
    parser.add_argument("--voice", default="", help="Voice ID or saved profile ID")
    parser.add_argument("--speed", type=float, default=1.0, help="Speed 0.5-2.0; keep 1.0 for MOSS")
    parser.add_argument("--response-format", default="", help="wav, pcm, mp3, ogg_opus, telegram_voice, or m4a if supported")
    parser.add_argument("--output", "-o", default="angevoice-output.wav", help="Output audio path")
    parser.add_argument("--timeout", type=float, default=300.0, help="HTTP timeout seconds")
    parser.add_argument("--zipvoice-num-steps", type=int, default=None, help="Optional ZipVoice steps, 1-32")
    parser.add_argument("--zipvoice-remove-long-sil", action="store_true", default=None, help="Ask ZipVoice to remove long silences")
    args = parser.parse_args()
    return synthesize(args)


if __name__ == "__main__":
    raise SystemExit(main())
