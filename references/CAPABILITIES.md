# AngeVoice Model Capabilities for Agents

Agents should treat `kokoro`, `moss`, and `zipvoice` as product-level public model IDs. Do not expose provider internals such as CPU/CUDA variants unless the user is debugging the server.

## Summary

| Model | Best for | Clone support | Speed | Default agent behavior |
|---|---|---:|---:|---|
| `kokoro` | Fast normal TTS, spoken replies, narration | No | Yes | Default choice |
| `moss` | Compatible/legacy MOSS voice clone workflows | Yes | No, keep `1.0` | Use only when requested or needed |
| `zipvoice` | Higher-quality clone, saved profiles, longer cloned narration | Yes | Yes | Preferred clone model when available |

## Kokoro

Choose Kokoro when the user asks for ordinary speech:

- “朗读这段”
- “语音播报”
- “用语音回复我”
- “生成一个 WAV/MP3”
- “把总结读出来”

Rules:

- Use `model="kokoro"`.
- Use a discovered voice from `/v1/audio/voices?model=kokoro`.
- If no voice is specified and discovery is unavailable, try the service default or `zm_010`.
- Speed can be adjusted from `0.5` to `2.0`.
- Do not attach reference audio to Kokoro; it does not clone from reference audio.

## MOSS

Choose MOSS when:

- The user explicitly says “MOSS”.
- The user wants to test/compare MOSS.
- The target deployment has MOSS enabled and the user wants compatible clone behavior.

Rules:

- Use `model="moss"`.
- Keep `speed=1.0`.
- Discover voices with `/v1/audio/voices?model=moss`.
- For reference-audio clone, use `/api/tts` multipart with `prompt_audio`.
- Do not assume MOSS is faster or higher quality than ZipVoice. Treat it as a compatibility/alternative backend.

## ZipVoice

Choose ZipVoice when:

- The user asks for saved voice profile synthesis.
- The user provides reference audio and exact spoken text.
- The user wants higher-quality cloned narration and the service reports ZipVoice available.
- The user asks for “克隆音色”, “参考音频”, “用这个声音读”.

Rules:

- Use `model="zipvoice"`.
- Do not use `zipvoice-cpu` or `zipvoice-cuda` as public IDs.
- For saved profile: call `/v1/audio/speech` and set `voice` to the saved profile ID.
- For temporary clone: call `/api/tts` multipart with `prompt_audio` and `prompt_text`.
- Ask for exact `prompt_text` if the reference audio transcript is unknown.
- Optional generation parameters:

```json
{
  "engine_params": {
    "zipvoice_num_steps": 8,
    "zipvoice_remove_long_sil": false
  }
}
```

## Discover before hard-coding

Use:

```http
GET /v1/audio/formats
GET /v1/tts/capabilities?include_voices=false
GET /v1/audio/voices?model=<model>
GET /v1/engines/parameter-schema
```

If the desired model is not enabled, explain that the AngeVoice server does not currently expose that model and offer to use an available model instead.

## Agent fallback behavior

1. If chosen model fails because it is unavailable, discover capabilities again.
2. If `moss` or `zipvoice` is unavailable and the user only needs ordinary speech, fall back to `kokoro`.
3. If the user specifically requested cloning and no clone-capable model is available, do not silently use Kokoro; tell the user cloning is unavailable on the current server.
4. If the user needs a chat-app voice bubble, discover `/v1/audio/formats` and prefer `telegram_voice`, `ogg_opus`, or `m4a` when supported by the platform.
5. If a compressed format fails with `FFMPEG_DISABLED`, guide the user to enable FFmpeg transcoding in Admin instead of silently downgrading; retry with `wav` only if a normal file is acceptable.
6. If authentication fails, ask for the token; do not keep retrying with guessed credentials.
