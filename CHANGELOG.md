# Changelog

## 0.1.0

- Initial standalone AngeVoice Skill package.
- Covers `kokoro`, `moss`, and `zipvoice` model selection.
- Covers `/v1/audio/speech`, `/api/tts`, discovery, auth, common output formats, safety, and troubleshooting.
- Adds explicit multi-format and chat-app voice-message guidance in `references/FORMATS_AND_VOICE_MESSAGES.md`.
- Explains that `mp3`, `ogg_opus` / `telegram_voice`, and `m4a` require FFmpeg transcoding and may be disabled by default.
- Adds Admin UI guidance: 管理控制台 → 配置 → 运行配置 → 格式转码 → 启用 FFmpeg 转码.
- Provides softer public-facing install prompts so AngeVoice can coexist with host/platform built-in TTS tools instead of claiming global default TTS behavior.
