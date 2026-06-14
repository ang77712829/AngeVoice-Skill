# AngeVoice Skill Troubleshooting

## 401 Unauthorized

Cause: AngeVoice server requires API key.

Fix:

- Ask user for `ANGEVOICE_API_KEY`.
- Send `Authorization: Bearer <token>` for HTTP.
- Send `token` in the first WebSocket JSON message, or use an Authorization header if supported by the host.

## Model unavailable

Cause: The target server did not enable the requested model.

Fix:

1. Call `/v1/tts/capabilities?include_voices=false`.
2. If user only needs normal TTS, use `kokoro`.
3. If user needs cloning and no clone-capable model is enabled, explain that the server must enable `moss` or `zipvoice`.

## MOSS speed error

Cause: MOSS does not support speed adjustment.

Fix: Retry with `speed=1.0`.

## ZipVoice rejects prompt_text

Cause: `prompt_text` is missing, not natural language, or does not represent the actual reference-audio speech.

Fix: Ask the user for the exact spoken words in the reference audio and retry.

## FFMPEG_DISABLED or unsupported format

Cause: The server cannot transcode to the requested compressed format.

Fix:

1. If the user wants a chat-app voice message or compressed audio, guide them to enable FFmpeg transcoding in AngeVoice Admin: 管理控制台 → 配置 → 运行配置 → 格式转码 → 启用 FFmpeg 转码 → 保存配置.
2. If the user only needs a normal audio file, retry with `response_format="wav"`.

## NO_SYNTHESIZABLE_TEXT

Cause: Input text is code, URL, logs, symbols, or otherwise not suitable for TTS.

Fix: Convert the content into natural language before synthesis.

## WebSocket connects but no audio

Fix:

- First test HTTP `/v1/audio/speech`.
- Confirm `stream_enabled` or capabilities.
- Confirm token is sent.
- Confirm the host agent can receive and play WebSocket audio chunks.
- Use HTTP instead if the agent only needs a finished file.

## Output file is too large

Fix:

- Use shorter text chunks.
- Use compressed format only if capabilities show FFmpeg is enabled.
- Otherwise keep `wav` and let the host platform compress if needed.
