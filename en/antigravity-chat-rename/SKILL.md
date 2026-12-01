---
name: antigravity-chat-rename
description: >-
  Use this skill ALWAYS when the user or a scenario asks to rename the current
  chat in Antigravity: "rename the chat", "rename the session", "change the name of this chat",
  "name the chat after the git branch", "chat name = git branch", "chat name = task number", or asks
  to give the chat any explicit title. Do not use it to edit messages, the conversation
  history, or chats of other projects.
metadata:
  author: zvmake - https://victorz.ru/about
---

# Renaming a chat in Antigravity

## Purpose

Antigravity has no built-in tool or `agentapi` subcommand for changing the conversation title. The agent renames the current chat through the local HTTP+JSON API `ConversationService/UpdateConversation`.

## Name selection rules

1. **The name is given explicitly** ("name the chat 'Production incident review'") — rename to the given name right away.
2. **The name is defined by context**:
   - "chat name = git branch" → get the current branch with `git branch --show-current` and use it.
   - "chat name = task number" → take the task number (for example, `TASK-004`) from the conversation context or `.memory/HANDOFF.md`.
3. **No name is given** ("rename the chat") — first ask the user which name to set, wait for the answer, and only then rename. Do not invent a name yourself.

## Implementation

Choose the approach that fits the current OS and shell. Required environment variables from the agent's shell session: `ANTIGRAVITY_LS_ADDRESS`, `ANTIGRAVITY_CSRF_TOKEN`, `ANTIGRAVITY_CONVERSATION_ID`.

### Linux / macOS / POSIX shell (`bash`, `zsh`, `sh`, WSL, Git Bash)

Build the JSON with an available serializer (`jq`, `python3`, `python`, or `node`) into the `PAYLOAD` variable and, only on success (`&&`), pass it via `printf '%s'` to `curl -fsS --data-binary @-`:

```bash
TITLE='feat/TASK-123'
: "${ANTIGRAVITY_LS_ADDRESS:?}" "${ANTIGRAVITY_CSRF_TOKEN:?}" "${ANTIGRAVITY_CONVERSATION_ID:?}"
PAYLOAD=$(ANTIGRAVITY_TITLE="$TITLE" python3 -c 'import json, os; print(json.dumps({"conversationId": os.environ["ANTIGRAVITY_CONVERSATION_ID"], "annotations": {"title": os.environ["ANTIGRAVITY_TITLE"]}}))') &&
printf '%s' "$PAYLOAD" | curl -fsS -o /dev/null -X POST \
  "http://${ANTIGRAVITY_LS_ADDRESS}/product.v1.ConversationService/UpdateConversation" \
  -H "Content-Type: application/json" \
  -H "Connect-Protocol-Version: 1" \
  -H "x-antigravity-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN}" \
  --data-binary @-
```

- If `python3` is unavailable (in Git Bash on Windows, `command -v python3` may find a Microsoft Store stub — check that it runs, not `command -v`), use one of the options for `PAYLOAD`:
  - `python`: the same command with `python` instead of `python3`;
  - `node`: `PAYLOAD=$(ANTIGRAVITY_TITLE="$TITLE" node -e 'console.log(JSON.stringify({conversationId:process.env.ANTIGRAVITY_CONVERSATION_ID,annotations:{title:process.env.ANTIGRAVITY_TITLE}}))')`;
  - `jq`: `PAYLOAD=$(jq -nc --arg id "$ANTIGRAVITY_CONVERSATION_ID" --arg t "$TITLE" '{conversationId:$id,annotations:{title:$t}}')`;
  - without utilities (single-line title): escape `\` and `"` and pass valid JSON via `printf '%s' ... | curl ... --data-binary @-`.
- Passing the title through `ANTIGRAVITY_TITLE` and the body through `printf '%s' "$PAYLOAD" | curl --data-binary @-` protects against quotes, shell special characters, and encoding corruption (including in `zsh` and Git Bash).

### Windows PowerShell (`powershell.exe`, `pwsh`)

```powershell
foreach ($v in "ANTIGRAVITY_LS_ADDRESS", "ANTIGRAVITY_CSRF_TOKEN", "ANTIGRAVITY_CONVERSATION_ID") {
  if (-not (Get-Item "Env:$v" -ErrorAction SilentlyContinue).Value) { throw "Missing env: $v" }
}
$title = "feat/TASK-123"
$body = @{
  conversationId = $env:ANTIGRAVITY_CONVERSATION_ID
  annotations    = @{ title = $title }
} | ConvertTo-Json -Compress
$bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
$headers = @{
  "Content-Type"             = "application/json"
  "Connect-Protocol-Version" = "1"
  "x-antigravity-csrf-token" = $env:ANTIGRAVITY_CSRF_TOKEN
}
Invoke-RestMethod -Method Post `
  -Uri "http://$($env:ANTIGRAVITY_LS_ADDRESS)/product.v1.ConversationService/UpdateConversation" `
  -Headers $headers -Body $bytes | Out-Null
```

After renaming, confirm the new chat name to the user in one line.

## Prohibitions and common mistakes

- **Do not touch other people's chats:** always pass `ANTIGRAVITY_CONVERSATION_ID` from the environment.
- **Do not edit state files or transcripts by hand.**
- **Safe JSON and UTF-8:** in POSIX shells, do not insert the title into a JSON string without escaping (`"`, `\`, control characters), and do not use `echo` in `zsh` (it corrupts `\\`); in Windows PowerShell 5.1, pass `-Body` as `[System.Text.Encoding]::UTF8.GetBytes($body)`, otherwise non-ASCII characters will be corrupted.
- **Variable and HTTP error checks:** do not call the API with empty `ANTIGRAVITY_*` variables; in `curl` always pass `-fsS` (without `-f`, HTTP 4xx/5xx return exit code `0`).
- **Localhost blocked by a sandbox** (`Port ... not allowed for HTTP` / HTTP 403 / `connection refused` / `Failed to connect`): rerun the command outside the sandbox (ask the user for confirmation when prompted).
