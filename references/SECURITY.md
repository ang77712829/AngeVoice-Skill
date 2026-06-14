# AngeVoice Skill Security Rules

This skill is a client-side calling guide. It must remain low-privilege and should not perform server installation or system changes.

## API key handling

- Read token from `ANGEVOICE_API_KEY` or a host-agent secret store.
- Send token only as `Authorization: Bearer <token>` or WebSocket `token` field.
- Do not print the token in user-visible replies.
- Do not write the token into generated scripts, markdown, logs, issue reports, or example files.
- If a request fails with `401`, ask the user to configure the API key instead of guessing.

## Network boundary

- `ANGEVOICE_BASE_URL` often points to a private LAN/NAS service.
- Do not claim that a private address is publicly reachable.
- Do not recommend exposing AngeVoice to the public internet without reverse proxy, HTTPS, API key, and rate limits.
- Prefer local/LAN use unless the user explicitly says their deployment is public and secured.

## Reference audio privacy

Reference audio may contain a person’s voice. Treat it as sensitive user-provided content.

- Upload reference audio only when the user explicitly asks for clone/reference-audio synthesis.
- Do not reuse reference audio for unrelated requests.
- Do not infer or invent the transcript for ZipVoice `prompt_text`; ask the user for the exact spoken text when needed.
- Do not promise perfect identity replication.

## Tool and script boundary

The optional helper script:

- Uses only Python standard library.
- Calls `/v1/audio/speech` for simple TTS.
- Does not install dependencies.
- Does not scan the file system.
- Does not store credentials.

Agents should not run arbitrary installation commands from this skill. Server deployment belongs to the main AngeVoice project, not this skill package.
