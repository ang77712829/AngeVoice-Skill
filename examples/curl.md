# Curl Examples

Set variables:

```bash
BASE_URL="http://localhost:8000"
TOKEN="YOUR_TOKEN_IF_REQUIRED"
AUTH=(-H "Authorization: Bearer $TOKEN")
```

If no API key is required, omit `${AUTH[@]}`.

## Discover capabilities

```bash
curl "$BASE_URL/health"
curl "$BASE_URL/v1/tts/capabilities?include_voices=false" "${AUTH[@]}"
curl "$BASE_URL/v1/audio/voices?model=kokoro" "${AUTH[@]}"
```

## Kokoro normal TTS

```bash
curl -X POST "$BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  "${AUTH[@]}" \
  -d '{"model":"kokoro","input":"你好，这是 Kokoro 朗读。","voice":"zm_010","speed":1.0,"response_format":"wav"}' \
  --output kokoro.wav
```

## MOSS preset TTS

```bash
curl -X POST "$BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  "${AUTH[@]}" \
  -d '{"model":"moss","input":"你好，这是 MOSS 测试。","voice":"Junhao","speed":1.0,"response_format":"wav"}' \
  --output moss.wav
```

## ZipVoice saved profile

```bash
curl -X POST "$BASE_URL/v1/audio/speech" \
  -H "Content-Type: application/json" \
  "${AUTH[@]}" \
  -d '{"model":"zipvoice","input":"这是 ZipVoice 保存音色测试。","voice":"voice_001","response_format":"wav","engine_params":{"zipvoice_num_steps":8}}' \
  --output zipvoice.wav
```

## ZipVoice temporary reference clone

```bash
curl -X POST "$BASE_URL/api/tts" \
  "${AUTH[@]}" \
  -F model=zipvoice \
  -F text="这是 ZipVoice 临时参考音频克隆测试。" \
  -F voice=voice_001 \
  -F prompt_text="这是一段参考音频中实际朗读的文字。" \
  -F prompt_audio=@reference.wav \
  -F response_format=wav \
  --output zipvoice-clone.wav
```

> **注意**：使用 `--output` 保存文件时，请根据 `response_format` 选择正确的扩展名
> （`.wav` / `.mp3` / `.ogg` / `.m4a` / `.pcm`）。如果使用附带的 `angevoice_tts.py` 脚本，
> 扩展名会自动校正。
