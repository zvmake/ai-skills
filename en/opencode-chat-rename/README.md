# opencode-chat-rename

An AI agent skill for renaming the current chat (session) in **opencode V2** using the built-in mechanism — without direct database access, SQL queries, or unnecessary session ID lookups.

## What Problem It Solves

In opencode, a chat is represented by a session object, and its visible title is stored in the `title` field. The built-in Code Mode tool is `tools.opencode.session_rename` (`opencode` namespace). When called **without the `sessionID` parameter**, it immediately updates the title of the **current** session without extra permission prompts.

This skill prevents the agent from reaching directly into `opencode.db` via SQL: manual database edits corrupt data integrity, break tracking of parallel sessions, and are simply unnecessary here.

## Naming Rules

1. **The user explicitly provided a name** (`name the chat "Production Postmortem"`) — the agent
   renames it immediately.
2. **The name is defined by conversation context** — two patterns are supported:
   - "name = git branch" → the agent resolves the branch itself (`git branch --show-current`);
   - "name = task number" → the number is taken from the conversation context.
3. **No name was provided** (`rename the chat`) — the agent **asks the user for the name first**,
   waits for the reply, and only then renames it.
   There are no auto-substitutions or invented names.

After a successful rename, the agent concisely confirms the result in a single line.

## Invocation Triggers

The skill activates on phrases such as:
* *"rename the chat"* / *"rename the session"*;
* *"change the name of this chat"*;
* *"name the chat after the current git branch"* / *"chat name = branch name"*;
* *"chat name = task number"*;
* any direct request to assign a specific title to the chat.

## Scope Limits

The skill operates exclusively on the title of the current session:
* does not modify message text or conversation history;
* does not rename sessions in other projects or parallel chats.
