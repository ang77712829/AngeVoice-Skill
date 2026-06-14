# AngeVoice Minimal API for Agents

This file only contains the contracts an agent needs to call AngeVoice correctly. For full server documentation, use the main AngeVoice repository.

## Auth

If the server requires an API key, send:

```http
Authorization: Bearer <token>
```

The skill variable is `ANGEVOICE_API_KEY`. The server-side deployment variable may be named `KOKORO_API_KEY`.

## Discovery

```http
GET /health
GET /v1/audio/formats
GET /v1/tts/capabilities?include_voices=false
GET /v1/audio/voices?model=kokoro
GET /v1/audio/voices?model=moss
GET /v1/audio/voices?model=zipvoice
GET /v1/engines/parameter-schema
```

Use discovery instead of hard-coding all voices and formats. Query `/v1/audio/formats` before requesting `mp3`, `ogg_opus`, `telegram_voice`, or `m4a`.

## Simple TTS: POST /v1/audio/speech

Use this for normal text-to-speech and saved voice profiles.

```json
{
  "model": "kokoro",
  "input": "要朗读的文字",
  "voice": "zm_010",
  "speed": 1.0,
  "response_format": "wav",
  "response_encoding": "binary"
}
```

Fields:

| Field | Required | Notes |
|---|---:|---|
| `model` | no | `kokoro`, `moss`, or `zipvoice`; default should usually be `kokoro` |
| `input` | yes | Text to synthesize. `text` is accepted as an alias by AngeVoice. |
| `voice` | no | Voice ID or saved voice profile ID. Discover first. |
| `speed` | no | `0.5` to `2.0`; use `1.0` for MOSS. |
| `response_format` | no | Safe default: `wav`; other formats depend on server capabilities. |
| `response_encoding` | no | `binary` for audio bytes, `base64` for JSON. |
| `engine_params` | no | Model-specific controls, currently useful for ZipVoice. |

### Kokoro example

```bash
curl -X POST "$BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY" \
  -d '{"model":"kokoro","input":"你好世界","voice":"zm_010","speed":1.0,"response_format":"wav"}' \
  --output kokoro.wav
```

### MOSS preset example

```bash
curl -X POST "$BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY" \
  -d '{"model":"moss","input":"这是一段 MOSS 预设音色测试。","voice":"Junhao","speed":1.0,"response_format":"wav"}' \
  --output moss.wav
```

### ZipVoice saved profile example

```bash
curl -X POST "$BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY" \
  -d '{"model":"zipvoice","input":"这是已保存 ZipVoice 音色测试。","voice":"voice_001","response_format":"wav","engine_params":{"zipvoice_num_steps":8,"zipvoice_remove_long_sil":false}}' \
  --output zipvoice.wav
```

## Reference-audio clone: POST /api/tts multipart

Use this only when uploading reference audio.

### MOSS temporary clone

```bash
curl -X POST "$BASE_URL/api/tts" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY" \
  -F model=moss \
  -F text="这是 MOSS 参考音频克隆测试。" \
  -F voice=Junhao \
  -F prompt_audio=@reference.wav \
  -F response_format=wav \
  --output moss-clone.wav
```

### ZipVoice temporary clone

```bash
curl -X POST "$BASE_URL/api/tts" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY" \
  -F model=zipvoice \
  -F text="这是 ZipVoice 临时参考音频克隆测试。" \
  -F voice=voice_001 \
  -F prompt_text="这是一段参考音频中实际朗读的文字。" \
  -F prompt_audio=@reference.wav \
  -F response_format=wav \
  --output zipvoice-clone.wav
```

For ZipVoice, `prompt_text` must match the reference audio content. Ask the user for the exact spoken text if it is unknown.

## Base64 JSON response

Use when the host agent cannot receive binary output:

```json
{
  "model": "kokoro",
  "input": "返回 JSON base64 音频。",
  "voice": "zm_010",
  "response_format": "wav",
  "response_encoding": "base64"
}
```

Response contains `audio` as bare base64 and `audio_base64` as a data URL.

## WebSocket streaming

Connect to:

```text
/ws/v1/tts
```

First message:

```json
{
  "model": "kokoro",
  "text": "这是一段流式语音。",
  "voice": "zm_010",
  "speed": 1.0,
  "format": "pcm_s16le",
  "binary": false,
  "token": "optional-api-key"
}
```

Use WebSocket only when the host can handle streamed audio chunks. For normal files, prefer HTTP.

## Format selection

| Desired output | Prefer | Notes |
|---|---|---|
| Safest file | `wav` | Always supported in normal deployments |
| Raw HTTP PCM | `pcm` | Raw PCM bytes |
| Low-level streaming | `pcm_s16le` over WebSocket | Do not use WebSocket for compressed formats |
| Chat-app voice message | `telegram_voice` or `ogg_opus` | Requires FFmpeg transcoding and platform adapter support |
| General compressed audio | `mp3` | Requires FFmpeg transcoding |
| Apple/mobile container | `m4a` | Requires FFmpeg transcoding |

If a compressed format fails with `FFMPEG_DISABLED`, guide the user to enable FFmpeg transcoding in AngeVoice Admin: `管理控制台 → 配置 → 运行配置 → 格式转码 → 启用 FFmpeg 转码 → 保存配置`. If the user accepts a plain file instead of a voice bubble, retry with `wav`.

See `references/FORMATS_AND_VOICE_MESSAGES.md` for voice-bubble and FFmpeg guidance.
