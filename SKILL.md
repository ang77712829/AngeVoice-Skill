---
name: AngeVoice
description: Call an existing AngeVoice service for speech synthesis, voice replies, narration, audio-file generation, chat-app voice-message formats, and supported voice-clone workflows. Use when the user asks to read aloud, speak, broadcast, generate audio, return a voice message, or convert text into speech.
version: 0.1.0
license: Apache-2.0
requires:
  env:
    - ANGEVOICE_BASE_URL
  optional_env:
    - ANGEVOICE_API_KEY
    - ANGEVOICE_DEFAULT_MODEL
    - ANGEVOICE_DEFAULT_VOICE
    - ANGEVOICE_DEFAULT_FORMAT
compatible_angevoice: ">=2.6.613"
---

# AngeVoice Skill

This skill teaches an agent how to call an existing AngeVoice server. It does **not** install, deploy, upgrade, or configure the AngeVoice server itself.

## Core decision rules

1. Use AngeVoice only when the user wants actual speech output, an audio file, a voice reply, a voice message, narration, or reference-audio voice synthesis.
2. If `ANGEVOICE_BASE_URL` or a required API key is missing, ask only for the missing connection configuration, validate it, then continue.
3. After the connection is validated, use AngeVoice for requests that clearly match this skill's scope, or when the user explicitly asks to use AngeVoice.
4. Do not globally replace, disable, or override a host/platform built-in TTS tool. AngeVoice should coexist with host TTS tools unless the user explicitly asks otherwise.
5. For ordinary reading, narration, spoken replies, and most “语音播报/朗读/读给我听” tasks, use `kokoro` with `POST /v1/audio/speech`.
6. For saved voice profiles or reference-audio cloning, prefer `zipvoice` when the service reports it as available.
7. Use `moss` only when the user explicitly asks for MOSS or needs a compatible MOSS workflow.
8. For chat-app voice bubbles, do not just request `wav`; first discover `/v1/audio/formats`, then prefer `telegram_voice`, `ogg_opus`, or `m4a` when supported by the target platform.
9. If a compressed format fails with `FFMPEG_DISABLED`, guide the user to enable FFmpeg transcoding in AngeVoice Admin instead of repeatedly retrying.
10. Never print or persist the API key.

## When to use this skill

Use AngeVoice when the user explicitly wants speech output or an audio file, for example:

- “语音播报一下” / “读给我听” / “朗读这段文字”
- “用语音回复我” / “发一条语音” / “生成语音文件”
- “把这段内容转成音频/MP3/WAV/OGG/M4A”
- “发成气泡语音/语音消息/telegram voice”
- “用 Kokoro/MOSS/ZipVoice 读这段话”
- “用这个参考音频克隆声音读这段话”

Do **not** call AngeVoice when the user is only discussing TTS concepts, comparing models, debugging unrelated code, or asking how voice synthesis works without requesting actual audio.

## Required configuration

The user or host agent must provide:

```text
ANGEVOICE_BASE_URL=http://host:port
ANGEVOICE_API_KEY=YOUR_TOKEN_IF_REQUIRED
ANGEVOICE_DEFAULT_MODEL=kokoro
ANGEVOICE_DEFAULT_VOICE=YOUR_VOICE_ID_IF_NEEDED
ANGEVOICE_DEFAULT_FORMAT=wav
```

`ANGEVOICE_API_KEY` is the client-side variable used by this skill. It maps to AngeVoice HTTP/WebSocket Bearer auth. AngeVoice server deployments may call the server-side key `KOKORO_API_KEY`; clients still send it as `Authorization: Bearer <token>`.

## First-run discovery

Before choosing a voice, model, or compressed output format, discover the target service:

1. `GET {BASE_URL}/health`
2. `GET {BASE_URL}/v1/audio/formats`
3. `GET {BASE_URL}/v1/tts/capabilities?include_voices=false`
4. `GET {BASE_URL}/v1/audio/voices?model=kokoro`
5. Only query `moss` or `zipvoice` voices when the user needs them or capabilities say they are available.

If the service returns `401`, ask the user for the AngeVoice API key or use `ANGEVOICE_API_KEY` if already configured.

## Host TTS coexistence policy

Many agent platforms already include a generic `tts` tool. This skill should coexist with those tools.

- Do not claim that AngeVoice must replace every TTS tool on the platform.
- Use AngeVoice when the user explicitly asks for AngeVoice, or when a validated AngeVoice connection exists and the request clearly matches this skill's scope: reading aloud, voice reply, speech broadcast, audio-file generation, voice message format, or supported voice cloning.
- If the user asks for the host platform's built-in TTS, use the host platform's tool instead.
- If AngeVoice is not configured, unreachable, or cannot produce the requested format/model, ask for the missing configuration or explain the fallback briefly.
- For any host platform with a built-in `tts` tool, follow this coexistence policy; do not assume AngeVoice must replace it.

## Model selection rules

Choose exactly one public model ID: `kokoro`, `moss`, or `zipvoice`.

### Default: `kokoro`

Use `kokoro` for normal speech, quick replies, live assistant responses, narration, and most “read this aloud” tasks.

- Fast and lightweight.
- Uses preset Kokoro voice IDs, for example `zm_010` when available.
- Supports speed control from `0.5` to `2.0`.
- Does **not** support reference-audio cloning.

### Compatibility clone: `moss`

Use `moss` only when the user specifically asks for MOSS, asks for compatible/legacy clone behavior, or provides a reference-audio workflow that the target service supports with MOSS.

- Supports preset voice and reference-audio clone workflows.
- Keep `speed` at `1.0`; MOSS does not support speed adjustment.
- Use `/api/tts` multipart when uploading reference audio.
- Do not invent MOSS voice IDs; read `/v1/audio/voices?model=moss` first.

### Recommended clone/long text: `zipvoice`

Use `zipvoice` for higher-quality cloning, saved voice profiles, and longer cloned narration when the service reports it as available.

- Public model ID is always `zipvoice`; do not use `zipvoice-cpu` or `zipvoice-cuda`.
- For saved voice profiles, call `/v1/audio/speech` with `model="zipvoice"` and `voice="<saved_profile_id>"`.
- For temporary reference-audio cloning, call `/api/tts` multipart with `model=zipvoice`, `prompt_audio=@file`, and `prompt_text` equal to the real words spoken in the reference audio.
- `prompt_text` must be natural language actually spoken in the reference audio. Do not use URLs, logs, code, pure symbols, or guessed text.
- Optional parameters go under `engine_params`: `zipvoice_num_steps` from `1` to `32` and `zipvoice_remove_long_sil` as boolean.

## Preferred HTTP calls

For simple text-to-speech, use OpenAI-compatible HTTP:

```http
POST /v1/audio/speech
Content-Type: application/json
Authorization: Bearer <token>   # only when API key is configured
```

Minimal JSON:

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

Use `/api/tts` multipart only when uploading reference audio for MOSS or ZipVoice.

## Output format and voice-message rules

- Use `wav` as the safest default downloadable file.
- Use `pcm` for raw HTTP PCM and `pcm_s16le` for low-level WebSocket streaming.
- Use `response_encoding="binary"` when saving or attaching an audio file.
- Use `response_encoding="base64"` when the host agent cannot handle binary HTTP responses and needs JSON.
- For chat-app voice messages, query `/v1/audio/formats` first.
- Use `telegram_voice` or `ogg_opus` only if the formats endpoint reports them as supported.
- Use `mp3` or `m4a` only if the target service reports those formats as supported.
- Compressed formats require FFmpeg transcoding. If the server returns `FFMPEG_DISABLED`, guide the user to Admin → 配置 → 运行配置 → 格式转码 → 启用 FFmpeg 转码.

Read `references/FORMATS_AND_VOICE_MESSAGES.md` before deciding how to return a voice bubble or compressed attachment.

## WebSocket streaming

Use `ws://host:port/ws/v1/tts` or `wss://host:port/ws/v1/tts` only when the host platform can play streaming audio or receive audio chunks.

First JSON message:

```json
{
  "model": "kokoro",
  "text": "要流式朗读的文字",
  "voice": "zm_010",
  "speed": 1.0,
  "format": "pcm_s16le",
  "binary": false,
  "token": "YOUR_TOKEN_IF_REQUIRED"
}
```

Field note: WebSocket uses `text`; HTTP `/v1/audio/speech` uses `input`.

If the host agent only needs a file, prefer HTTP `/v1/audio/speech` instead of WebSocket. Do not use WebSocket for `mp3`, `ogg_opus`, `telegram_voice`, or `m4a` output.

## Safety and privacy rules

- Never print or persist the API key in normal chat output, logs, examples, or generated files.
- Do not expose a private LAN `BASE_URL` publicly.
- Do not upload private reference audio unless the user explicitly provides or authorizes it.
- Do not send unrelated files to `/api/tts`; reference audio must be an audio file the user intended to use.
- Do not claim that voice cloning perfectly matches a person. Describe it as “reference-audio based voice style/clone synthesis”.
- If the user asks to clone a real person’s voice, only proceed when they provide/own the reference audio and the use is authorized.

## Quick decision tree

1. User wants normal spoken reply or narration → `kokoro` + `/v1/audio/speech` + `wav`.
2. User asks for a chat-app voice message or “气泡语音” → query `/v1/audio/formats`; prefer `telegram_voice`/`ogg_opus`/`m4a` if supported, otherwise guide FFmpeg enablement or use `wav`.
3. User asks for saved cloned voice/profile → `zipvoice` + `/v1/audio/speech` with saved `voice` profile ID.
4. User provides reference audio and exact spoken text → `zipvoice` + `/api/tts` multipart with `prompt_audio` and `prompt_text`.
5. User explicitly says MOSS or needs old MOSS behavior → `moss`, keep `speed=1.0`.
6. Missing base URL or token → ask for only the missing configuration, then retry.

## User install prompt

For a copy-paste prompt that users can give another agent, read:

- `examples/prompt-install.zh.md`

## References

Read these files when more detail is needed:

- `references/API_MINIMAL.md`
- `references/CAPABILITIES.md`
- `references/FORMATS_AND_VOICE_MESSAGES.md`
- `references/SECURITY.md`
- `references/TROUBLESHOOTING.md`

Optional helper script:

- `scripts/angevoice_tts.py`
