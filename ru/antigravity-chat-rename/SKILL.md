---
name: antigravity-chat-rename
description: >-
  Используй этот скилл ВСЕГДА, когда пользователь или сценарий просит переименовать
  текущий чат в Antigravity: «переименуй чат», «переименуй сессию», «смени имя этого чата»,
  «назови чат как ветку git», «имя чата = ветка git», «имя чата = номер задачи» или просит
  задать чату любое явное название. Не используй для редактирования сообщений, истории
  диалога или чатов других проектов.
metadata:
  author: zvmake - https://victorz.ru/about
---

# Переименование чата в Antigravity

## Назначение

В Antigravity нет встроенного инструмента или подкоманды `agentapi` для смены заголовка беседы. Агент переименовывает текущий чат через локальный HTTP+JSON API `ConversationService/UpdateConversation`.

## Правила выбора имени

1. **Имя указано явно** («назови чат "Разбор продакшена"») — сразу переименуй в указанное имя.
2. **Имя задано контекстом**:
   - «имя чата = ветка git» → узнай текущую ветку через `git branch --show-current` и используй её.
   - «имя чата = номер задачи» → возьми номер задачи (например, `TASK-004`) из контекста диалога или `.memory/HANDOFF.md`.
3. **Имя не указано** («переименуй чат») — сначала спроси у пользователя, какое имя задать, дождись ответа и только потом переименовывай. Не придумывай имя сам.

## Реализация

Выбери способ под текущую ОС и оболочку. Обязательные переменные окружения из shell-сессии агента: `ANTIGRAVITY_LS_ADDRESS`, `ANTIGRAVITY_CSRF_TOKEN`, `ANTIGRAVITY_CONVERSATION_ID`.

### Linux / macOS / POSIX shell (`bash`, `zsh`, `sh`, WSL, Git Bash)

Собери JSON доступным сериализатором (`jq`, `python3`, `python` или `node`) в переменную `PAYLOAD` и только при успехе (`&&`) передай его через `printf '%s'` в `curl -fsS --data-binary @-`:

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

- Если `python3` недоступен (в Git Bash на Windows `command -v python3` может находить заглушку Microsoft Store — проверяй запуск, а не `command -v`), используй один из вариантов для `PAYLOAD`:
  - `python`: та же команда с `python` вместо `python3`;
  - `node`: `PAYLOAD=$(ANTIGRAVITY_TITLE="$TITLE" node -e 'console.log(JSON.stringify({conversationId:process.env.ANTIGRAVITY_CONVERSATION_ID,annotations:{title:process.env.ANTIGRAVITY_TITLE}}))')`;
  - `jq`: `PAYLOAD=$(jq -nc --arg id "$ANTIGRAVITY_CONVERSATION_ID" --arg t "$TITLE" '{conversationId:$id,annotations:{title:$t}}')`;
  - без утилит (однострочный заголовок): экранируй `\` и `"` и передай валидный JSON через `printf '%s' ... | curl ... --data-binary @-`.
- Передача заголовка через `ANTIGRAVITY_TITLE` и тела через `printf '%s' "$PAYLOAD" | curl --data-binary @-` защищает от кавычек, спецсимволов shell и искажения кодировки (включая `zsh` и Git Bash).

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

После переименования подтверди пользователю новое имя чата одной строкой.

## Запреты и частые ошибки

- **Не трогай чужие чаты:** всегда передавай `ANTIGRAVITY_CONVERSATION_ID` из окружения.
- **Не правь вручную файлы состояния и транскрипты.**
- **Безопасный JSON и UTF-8:** в POSIX-оболочках не подставляй заголовок в JSON-строку без экранирования (`"`, `\`, управляющие символы) и не используй `echo` в `zsh` (он искажает `\\`); в Windows PowerShell 5.1 передавай `-Body` как `[System.Text.Encoding]::UTF8.GetBytes($body)`, иначе кириллица исказится.
- **Проверка переменных и HTTP-ошибок:** не вызывай API с пустыми `ANTIGRAVITY_*` переменными; в `curl` обязательно передавай `-fsS` (без `-f` HTTP 4xx/5xx вернут код `0`).
- **Блокировка localhost песочницей** (`Port ... not allowed for HTTP` / HTTP 403 / `connection refused` / `Failed to connect`): перезапусти команду вне песочницы (при запросе подтверди у пользователя).
