---
name: opencode-chat-rename
description: >-
  Rename a chat/session in opencode using the built-in Code Mode tool
  tools.opencode.session_rename: when called without sessionID, it renames the current session —
  no chat lookup, database access, or SQL needed. ALWAYS use this skill when the user asks to
  "rename the chat", "rename the session", "change the name of this chat", "name the chat after the git branch",
  "chat name = git branch" — or asks to rename the chat to any explicit title. Title RULE:
  if the user explicitly provided a name — rename immediately; if no name was provided — first
  ask the user for it, wait for their reply, and only then rename. Never invent a name yourself.
  Do not use for editing messages, chat content, or sessions from other projects.
metadata:
  author: zvmake - https://victorz.ru/about
---

# Renaming a Chat in opencode

## Purpose

A chat in opencode V2 is a session; renaming a chat means setting the `title` of the current session.
This is a built-in operation via the Code Mode tool `tools.opencode.session_rename` (namespace
`opencode`). Called **without `sessionID`**, it updates the `title` of the **current** session. The tool does not trigger a permission prompt.

## Steps

1. **Determine the name — strictly following the rule:**
   - The user **explicitly provided a name** (`name the chat "Production Postmortem"`, `name = git branch`,
     `chat name = task number` — the agent takes the task number from the conversation context) — use
     that name; for "git branch", resolve the branch yourself (`git branch --show-current`).
   - The user **did not provide a name** (`rename the chat`) — **ask the user for the name**
     (ask a question; do not substitute the branch name and do not make one up), wait for the reply, and only then
     rename.
2. **Call the tool** without `sessionID`:

   ```js
   const { sessionID, title } = await tools.opencode.session_rename({ title: "New name" });
   ```

   It returns the current session ID and the applied title — convenient for confirming the result.
3. **Confirm to the user** the new chat name in a single line.

## If the Tool Is Unavailable

This skill covers opencode V2. If the tool is unavailable (an environment without Code Mode), the same
mechanism is available via the built-in CLI:

```bash
opencode api session.update --param sessionID="$OPENCODE_SESSION_ID" --data '{"title":"New name"}'
```

`OPENCODE_SESSION_ID` is the current session ID set by opencode for commands executed from the chat.

**This skill is not intended for opencode V1:** V1 documentation has neither `session_rename` nor
the `opencode api` command, and the V1 server API is incompatible with V2. Do not invent workarounds
and do not edit the database — inform the user that a different tool is required.

## Prohibitions

- **Do not touch the database or SQL.** No `UPDATE` queries against `opencode.db`: that breaks tracking of
  concurrent chats and is unnecessary — renaming is supported natively.
- **Do not rename other sessions.** The tool can modify a session by `sessionID`,
  but this skill applies strictly to the current chat.
- **Name comes only from the user.** No auto-generated names (except `name = git branch`
  and `name = task number`, where the name is defined by conversation context).
- **If nothing worked** — inform the user; do not improvise and do not edit the DB manually.

## Examples

**Example 1 — explicit name:**
Input: `name this chat "Production Postmortem"`
Action: `tools.opencode.session_rename({ title: "Production Postmortem" })` → confirm.

**Example 2 — "name = git branch":**
Input: `rename the chat to the branch name`
Action: agent checks the branch (`git branch --show-current`) → `session_rename({ title: "feature/payments" })`.

**Example 3 — name not specified:**
Input: `rename the chat`
Action: agent asks "What should I name the chat?", waits for the answer, and renames it.

**Example 4 — "chat name = task number" pattern:**
Input: `Rename the current chat, "chat name = task number"` (number taken from conversation context)
Action: `session_rename({ title: "TASK-004" })`.
