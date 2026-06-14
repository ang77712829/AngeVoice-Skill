# Generic Agent Usage Patterns

## User says: “语音播报这段总结”

Agent should:

1. Ensure `ANGEVOICE_BASE_URL` is configured.
2. Discover capabilities if not already cached.
3. Use `kokoro` by default.
4. Call `/v1/audio/speech`.
5. Return or attach the audio file.

Payload:

```json
{
  "model": "kokoro",
  "input": "总结正文……",
  "voice": "zm_010",
  "speed": 1.0,
  "response_format": "wav"
}
```

## User says: “用语音回复我”

Agent should synthesize the assistant's final answer. It should not synthesize hidden reasoning or private scratchpad content.

## User says: “用这个参考音频克隆声音读这段话”

Agent should:

1. Confirm the user provided or authorized the reference audio.
2. Ask for exact transcript of the reference audio if missing.
3. Use `zipvoice` if available.
4. Call `/api/tts` multipart.

Required multipart fields:

```text
model=zipvoice
text=<new text to synthesize>
prompt_text=<exact spoken text in reference audio>
prompt_audio=@reference.wav
response_format=wav
```

## User says: “用 MOSS 试试”

Agent should use `model=moss`, discover MOSS voices, and keep `speed=1.0`.

## User only says: “ZipVoice 是什么？”

Agent should answer conceptually and should not call AngeVoice.
