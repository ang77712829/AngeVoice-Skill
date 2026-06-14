# Install and Validate AngeVoice Skill

## 1. Install the skill package

Place this package where your agent expects skills. The required entry file is:

```text
SKILL.md
```

Do not point the agent at the full AngeVoice server repository if your intent is only to install the skill.

## 2. Configure connection

Provide at least:

```text
ANGEVOICE_BASE_URL=http://host:port
```

If the target AngeVoice server requires authentication, also provide:

```text
ANGEVOICE_API_KEY=YOUR_TOKEN_IF_REQUIRED
```

Optional defaults:

```text
ANGEVOICE_DEFAULT_MODEL=kokoro
ANGEVOICE_DEFAULT_VOICE=zm_010
ANGEVOICE_DEFAULT_FORMAT=wav
```

## 3. Validate service discovery

The agent should test:

```bash
curl "$ANGEVOICE_BASE_URL/health"
curl "$ANGEVOICE_BASE_URL/v1/audio/formats"
curl "$ANGEVOICE_BASE_URL/v1/tts/capabilities?include_voices=false"
```

If the server returns `401 Unauthorized`, retry with:

```bash
curl "$ANGEVOICE_BASE_URL/v1/tts/capabilities?include_voices=false" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY"
```

## 4. Validate a basic TTS request

```bash
curl -X POST "$ANGEVOICE_BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY" \
  -d '{"model":"kokoro","input":"AngeVoice skill 已安装成功。","voice":"zm_010","speed":1.0,"response_format":"wav"}' \
  --output angevoice-skill-test.wav
```

If no API key is required, omit the `Authorization` header.

## 5. Expected installed behavior

After validation, the agent should treat AngeVoice as an available self-hosted TTS backend for requests that clearly match this skill's scope, such as:

- “语音播报一下”
- “朗读这段话”
- “读给我听”
- “用 AngeVoice 语音回复我”
- “生成一个语音文件”
- “把这段文字转成音频”

If the host platform also has a built-in TTS tool, do not replace it globally. Use AngeVoice when the user explicitly asks for AngeVoice, or when the request clearly belongs to this skill's speech, voice-message, audio-file, or supported clone workflows.

The agent should not call AngeVoice when the user is only asking conceptual questions about TTS.

## 6. Optional: validate voice-message formats

If the user wants chat-app voice bubbles or compressed audio, the agent should query:

```bash
curl "$ANGEVOICE_BASE_URL/v1/audio/formats" \
  -H "Authorization: Bearer $ANGEVOICE_API_KEY"
```

If `telegram_voice`, `ogg_opus`, `mp3`, or `m4a` are missing or the server returns `FFMPEG_DISABLED`, guide the user to:

```text
AngeVoice 管理控制台 → 配置 → 运行配置 → 格式转码 → 启用 FFmpeg 转码 → 保存配置
```

The environment equivalent is:

```text
ANGEVOICE_FFMPEG_ENABLED=true
```

Then retry the compressed format. Use `wav` as the safe fallback when the user only needs an audio file.
