# antigravity-chat-rename

A skill for an AI agent that renames the current chat in **Antigravity** through the local HTTP+JSON API `ConversationService/UpdateConversation` — without manually searching for identifiers or editing internal files.

## The problem it solves

Antigravity provides the agent with no built-in tool or `agentapi` subcommand for changing the conversation title, so without the skill the agent considers renaming impossible. Yet the agent's shell environment exposes the variables `ANTIGRAVITY_LS_ADDRESS`, `ANTIGRAVITY_CSRF_TOKEN`, and `ANTIGRAVITY_CONVERSATION_ID`, through which the current chat's `annotations.title` can be updated.

The skill works cross-platform (Linux, macOS, Windows — via a POSIX shell with `curl` and PowerShell), and defines safe UTF-8 JSON serialization (including non-ASCII characters and special symbols), HTTP error checking, and behavior when localhost is blocked by a sandbox.

## Name selection rules

1. **The user named the title explicitly** ("name the chat 'Production incident review'") — the agent renames right away.
2. **The name is defined by the conversation context** — two patterns are allowed:
   - "chat name = git branch" → the agent determines the branch itself (`git branch --show-current`);
   - "chat name = task number" → the number is taken from the conversation context or `.memory/HANDOFF.md`.
3. **No name is given** ("rename the chat") — the agent **asks the user for the name first**, waits for the answer, and only then renames. There are no automatic substitutions or invented names.

After a successful rename, the agent concisely confirms the result in one line.

## Invocation triggers

The skill is activated by the phrases:
* *"rename the chat"* / *"rename the session"*;
* *"change the name of this chat"*;
* *"name the chat after the git branch"* / *"chat name = git branch"*;
* *"chat name = task number"*;
* any direct request to give the current chat a specific title.

## Scope

The skill works exclusively with the current chat's title (`ANTIGRAVITY_CONVERSATION_ID`):
* it does not touch message text or the conversation history;
* it does not rename chats of other projects or parallel conversations.
