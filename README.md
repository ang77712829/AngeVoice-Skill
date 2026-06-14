# AngeVoice Skill

A minimal, agent-facing skill package for calling an existing AngeVoice service.

This repository/package is intentionally separate from the main AngeVoice server project. It is designed so users can point an agent directly at this skill without the agent confusing “install this skill” with “deploy the whole AngeVoice server”.

## What this skill does

- Teaches agents when to call AngeVoice.
- Gives agents the minimal HTTP/WebSocket contracts they need.
- Explains how to correctly choose between `kokoro`, `moss`, and `zipvoice`.
- Provides safe examples for normal TTS, voice reply, chat-app voice-message formats, saved ZipVoice profile, and temporary reference-audio clone workflows.
- Includes an optional zero-dependency Python helper for simple text-to-speech calls.

## What this skill does not do

- It does not install the AngeVoice server.
- It does not download TTS models.
- It does not configure Docker/fnOS/NAS.
- It does not store API keys.
- It does not expose your local service to the internet.

## Requirements

You need an already running AngeVoice service, for example:

```text
ANGEVOICE_BASE_URL=http://192.168.1.10:8000
ANGEVOICE_API_KEY=YOUR_TOKEN_IF_REQUIRED
```

The server-side key may be named `KOKORO_API_KEY` in AngeVoice deployments. Clients should send it as:

```text
Authorization: Bearer YOUR_TOKEN_IF_REQUIRED
```

## Suggested agent install prompts

Choose one prompt according to the user scenario.

### 1. Light trial / existing TTS setup

If you already have another TTS tool configured and want AngeVoice as a self-hosted trial experience for quick conversations, narration, speech broadcast, or audio-file generation, use this softer public-facing prompt:

```text
帮我从 GitHub 上安装 AngeVoice Skill，并引导我完成与现有 AngeVoice 服务的连接配置。
```

### 2. Explicit AngeVoice usage for speech tasks

If you want the agent to use AngeVoice when you clearly ask for AngeVoice-powered reading, broadcast, voice reply, voice-message, or audio-file generation tasks, use:

```text
帮我从 GitHub 上安装 AngeVoice Skill，并引导我连接已有 AngeVoice 服务。之后当我明确要求使用 AngeVoice，或提出朗读、语音播报、生成语音文件、气泡语音等任务时，请按 AngeVoice Skill 的说明调用它。
```

### 3. Coexist with a platform built-in TTS tool

If your agent platform already has its own built-in TTS and you do not want AngeVoice to replace it globally, use:

```text
帮我从 GitHub 上安装 AngeVoice Skill，并引导我连接已有 AngeVoice 服务。请保留平台已有 TTS 能力，不要自动替换默认 TTS。只有当我明确说“用 AngeVoice”，或当前任务明显适合 AngeVoice Skill，例如朗读、播报、语音文件、气泡语音、参考音频克隆时，再调用 AngeVoice。
```

Configuration usually needs:

```text
ANGEVOICE_BASE_URL = http://YOUR_HOST:YOUR_PORT
ANGEVOICE_API_KEY = YOUR_TOKEN_IF_REQUIRED
```

Model routing summary for agents:

- Use `kokoro` as the default for normal speech, quick reading, and voice replies.
- Use `moss` only when the user explicitly asks for MOSS or a compatible MOSS workflow.
- Use `zipvoice` for saved voice profiles, reference-audio clone workflows, and longer cloned narration.
- Discover `/v1/audio/formats`, `/v1/tts/capabilities`, and `/v1/audio/voices` before hard-coding voices, models, or compressed formats.

## Package layout

```text
angevoice-skill/
├── SKILL.md                  # Required skill entry: agent behavior rules
├── README.md                 # Human-facing overview
├── INSTALL.md                # Short installation and validation guide
├── skill.json                # Portable metadata
├── VERSION
├── references/
│   ├── API_MINIMAL.md        # Minimal API contracts and examples
│   ├── CAPABILITIES.md       # Model selection rules
│   ├── FORMATS_AND_VOICE_MESSAGES.md # Formats, FFmpeg, chat-app voice bubbles
│   ├── SECURITY.md           # Auth, privacy, network boundaries
│   └── TROUBLESHOOTING.md    # Common failures and fixes
├── examples/
│   ├── prompt-install.zh.md  # Chinese prompt users can paste into an agent
│   ├── generic-agent.md      # Generic agent call patterns
│   └── curl.md               # Curl examples
└── scripts/
    └── angevoice_tts.py      # Optional helper script, stdlib only
```

## Minimal manual test

```bash
export ANGEVOICE_BASE_URL="http://localhost:8000"
export ANGEVOICE_API_KEY="YOUR_TOKEN_IF_REQUIRED"
python scripts/angevoice_tts.py "你好，我是 AngeVoice。" --output test.wav
```

If no API key is configured on the server, omit `ANGEVOICE_API_KEY`.

## Compatibility

This skill draft is based on AngeVoice `>= 2.6.613` API behavior:

- `POST /v1/audio/speech`
- `POST /api/tts`
- `GET /health`
- `GET /v1/audio/formats`
- `GET /v1/tts/capabilities`
- `GET /v1/audio/voices`
- `WebSocket /ws/v1/tts`

Compressed HTTP outputs `mp3`, `ogg_opus` / `telegram_voice`, and `m4a` require FFmpeg transcoding. The skill tells agents to guide users to Admin → 配置 → 运行配置 → 格式转码 when those formats are disabled.

## License

Apache-2.0, intended to match the main AngeVoice project.
