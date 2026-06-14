# AngeVoice Formats and Chat-App Voice Messages

This file teaches agents how to choose output formats, including formats that can be sent as chat-app voice bubbles when the host platform supports them.

## Ground rule

Always discover the running server before promising a format:

```http
GET /v1/audio/formats
GET /v1/tts/capabilities?include_voices=false
```

If `/v1/audio/formats` is unavailable on an older server, use `wav` as the safe fallback.

## Supported response formats

| Purpose | Request value | Content type | Requires FFmpeg transcoding |
|---|---|---|---:|
| Safest downloadable file | `wav` | `audio/wav` | No |
| Raw PCM for low-level clients | HTTP: `pcm`; WebSocket: `pcm_s16le` | raw PCM bytes | No |
| General compressed audio | `mp3` | `audio/mpeg` | Yes |
| OGG Opus / voice bubble candidate | `ogg_opus` | `audio/ogg` | Yes |
| Telegram-style voice message candidate | `telegram_voice` | `audio/ogg` | Yes |
| Mobile/Apple-friendly container | `m4a` | `audio/mp4` | Yes |

Aliases such as `ogg`, `opus`, `telegram`, `tg_voice`, and `aac` may be normalized by AngeVoice, but agents should prefer the canonical request values above.

## Voice-bubble selection

When the user asks for “发一条语音”, “气泡语音”, “语音消息”, “像聊天软件那样发语音”, or a platform adapter needs a playable voice attachment:

1. Query `/v1/audio/formats`.
2. If the target platform is Telegram-like and `telegram_voice` is supported, request `response_format="telegram_voice"`.
3. If the platform accepts OGG Opus and `ogg_opus` is supported, request `response_format="ogg_opus"`.
4. If the platform prefers mobile containers and `m4a` is supported, request `response_format="m4a"`.
5. If no compressed voice-message format is supported, request `wav` and explain that the server has not enabled FFmpeg transcoding yet.

Do not claim that every chat platform will display a true voice bubble. Whether the final message becomes a bubble depends on the host agent or chat-platform adapter. AngeVoice can generate the audio format; the platform decides how to render it.

## FFmpeg is intentionally off by default

Compressed formats `mp3`, `ogg_opus` / `telegram_voice`, and `m4a` require FFmpeg transcoding and are commonly disabled by default for safety and predictability.

If the server returns `FFMPEG_DISABLED`, guide the user to enable it instead of repeatedly retrying the same compressed format.

User-facing guidance in Chinese:

```text
当前 AngeVoice 没有启用 FFmpeg 转码，所以暂时不能直接输出 mp3、ogg_opus/telegram_voice 或 m4a。

如果你想让智能体直接发送聊天气泡语音，请前往 AngeVoice 管理后台：
管理控制台 → 配置 → 运行配置 → 格式转码 → 启用 FFmpeg 转码 → 保存配置。

也可以在部署环境里设置：
ANGEVOICE_FFMPEG_ENABLED=true

启用后建议再检查 FFmpeg 路径是否为 ffmpeg，并确认容器/系统里已经安装 ffmpeg。
```

## Admin UI path

For the current AngeVoice admin UI, guide the user to:

```text
管理控制台 → 配置 → 运行配置 → 格式转码
```

Important settings:

| Setting | Common value | Notes |
|---|---|---|
| Enable FFmpeg transcoding | on | Required for `mp3`, `ogg_opus`/`telegram_voice`, `m4a` |
| FFmpeg binary/path | `ffmpeg` | Use full path only for custom deployments |
| MP3 bitrate | `192k` | Common range: `128k`–`192k` |
| Opus bitrate | `32k` | Common range: `24k`–`48k` for voice |
| AAC bitrate | `96k` | Common range: `64k`–`128k` |

Older deployments may also treat `KOKORO_MP3_ENABLED=true` as enabling FFmpeg transcoding, but new instructions should prefer `ANGEVOICE_FFMPEG_ENABLED=true`.

## Error handling

| Error code | Meaning | Agent action |
|---|---|---|
| `FFMPEG_DISABLED` | Compressed format requested but transcoding is disabled | Guide user to enable FFmpeg transcoding, or retry with `wav` if a file is acceptable |
| `FFMPEG_UNAVAILABLE` | Transcoding enabled but `ffmpeg` executable is missing | Ask user to install ffmpeg or fix the FFmpeg path in Admin settings |
| `FFMPEG_CONVERSION_FAILED` | FFmpeg ran but failed, often missing encoder support | Suggest checking `libmp3lame`, `libopus`, or `aac`; fall back to `wav` |

## WebSocket limitation

WebSocket streaming is for low-latency audio chunks and should use `pcm_s16le` or `wav`. Do not ask WebSocket to output `mp3`, `ogg_opus`, `telegram_voice`, or `m4a`; use HTTP `/v1/audio/speech` for those formats.
