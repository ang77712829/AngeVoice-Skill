# 可复制给智能体的安装提示词

下面按使用场景选择一段即可。公开视频、教程或首次体验时，推荐使用第一段，语气更温和，也不会让智能体误以为要替换平台已有的 TTS 能力。

## 1. 轻量尝鲜 / 已有其他 TTS 配置

如果您已经配置了其他 TTS 服务，AngeVoice 只是作为自托管语音能力的尝鲜体验，或用于快速对话、语音播报、朗读、生成语音文件等场景，请使用下面这段安装引导：

```text
帮我从 GitHub 上安装 AngeVoice Skill，并引导我完成与现有 AngeVoice 服务的连接配置。
```

## 2. 明确希望语音任务使用 AngeVoice

如果您希望智能体在明确的朗读、播报、语音回复、语音文件、气泡语音任务里调用 AngeVoice，请使用：

```text
帮我从 GitHub 上安装 AngeVoice Skill，并引导我连接已有 AngeVoice 服务。之后当我明确要求使用 AngeVoice，或提出朗读、语音播报、生成语音文件、气泡语音等任务时，请按 AngeVoice Skill 的说明调用它。
```

## 3. 平台已有内置 TTS，需要温和共存

如果您的智能体平台已经有内置 TTS，只希望 AngeVoice 在指定场景下使用，而不是替换平台默认能力，请使用：

```text
帮我从 GitHub 上安装 AngeVoice Skill，并引导我连接已有 AngeVoice 服务。请保留平台已有 TTS 能力，不要自动替换默认 TTS。只有当我明确说“用 AngeVoice”，或当前任务明显适合 AngeVoice Skill，例如朗读、播报、语音文件、气泡语音、参考音频克隆时，再调用 AngeVoice。
```

## 连接配置

```text
ANGEVOICE_BASE_URL = http://你的主机:端口
ANGEVOICE_API_KEY = 如果服务需要鉴权就填这里
```

## 安装后应遵守的调用规则

- 这是“调用已有 AngeVoice 服务”的 Skill，不是部署 AngeVoice 服务本体。
- 普通朗读、语音回复、播报：默认用 `kokoro`。
- 明确指定 MOSS，或需要兼容 MOSS 流程时：用 `moss`，并保持 `speed=1.0`。
- 提供参考音频、保存音色、克隆音色、长文本克隆朗读时：优先用 `zipvoice`。
- 不要硬编码音色和格式，先调用 `/v1/tts/capabilities`、`/v1/audio/voices`、`/v1/audio/formats` 做能力发现。
- 如果没有 token、base_url、参考音频、ZipVoice prompt_text，就只问缺失的那一项。
- 如果用户只是讨论 TTS 概念、模型差异或排查无关问题，不要调用 AngeVoice。

## 气泡语音 / 语音消息

如果我要“气泡语音/语音消息”，请先查询 `/v1/audio/formats`。如果支持 `telegram_voice`、`ogg_opus` 或 `m4a`，优先返回平台可播放的语音消息格式。如果返回 `FFMPEG_DISABLED`，请指导我到 AngeVoice 管理控制台 → 配置 → 运行配置 → 格式转码，开启 FFmpeg 转码后再试，不要一直重试同一个失败请求。
