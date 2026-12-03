---
name: handoff
description: >
  Use when the user invokes /skill:handoff in Pi, $handoff in Codex, or
  /handoff in Claude Code, or asks to finish a task and prepare a new chat. Verify the task
  outcome, append a nonduplicate entry to the active project's history.md,
  preserve only durable rules in project instructions, and provide a short
  next-chat handoff.
---

# Handoff

Close the current task using the tools available in the active agent. Work in
the root of the **active project**, which may differ from the repository that
installed this skill. Do not write to the plugin's installation or source
unless that repository is itself the active project.

## 1. Establish what actually happened

Review the current conversation and inspect the active project's files and
change status. Separate this task's changes from pre-existing or unrelated
work. Identify the completed result, files changed for this task, decisions,
checks actually run and their outcomes, unfinished work, and the next useful
step. Verify claims against files or tool output when possible. If the active
project is ambiguous, resolve it from the task context before writing.

Do not claim that a check passed if it was not run or its result is unknown.
Describe failed checks and limitations plainly. Do not include credentials,
tokens, secret values, private data, or copied sensitive output in the log or
handoff block. Refer to sensitive files only in general terms when needed.

## 2. Record the task in `history.md`

Use the lowercase file `history.md` at the active project root. Create it if
missing; otherwise append without rewriting earlier entries. Record the
current local date and time **with a timezone offset** (for example,
`2026-11-16 18:30 +03:00`). Obtain the time from the environment; do not
guess it. Write in the user's language and use this compact format (translate
the field labels when appropriate):

```markdown
## YYYY-MM-DD HH:MM ±HH:MM — <task>
- Результат: <verified outcome>
- Изменённые файлы: <paths changed by this task, or «нет»>
- Решения: <durable or task-specific decisions, or «нет»>
- Проверки: <commands/checks and actual results, or «не запускались»>
- Незавершённое: <remaining work, or «нет»>
- Следующий шаг: <one concrete next step, or «ожидать новую задачу»>
```

Before appending, compare the proposed result, changed files, decisions,
checks, and remaining work with the latest relevant `history.md` entry and
with work done since that entry. A repeated invocation without new work must
not create another entry or alter the old timestamp. If there is no new task
work to record, leave `history.md` untouched and report that briefly. Treat
writing `history.md` itself as bookkeeping, not new task work.

## 3. Preserve only lasting project guidance

Update the active project's `AGENTS.md` for Pi and Codex or `CLAUDE.md`
for Claude Code only when this task established a genuinely durable rule or an
architectural constraint that future work must follow. Use whichever of
these files the project actually uses; if both are present, keep relevant
guidance consistent. Do not create either file merely to record this task.
Do not put dates, file lists, test results, progress notes, or next steps in
those instruction files; those belong in `history.md`. Avoid duplicate rules.

## 4. Prepare the next chat

Return a short, copyable block in the user's language:

```text
---NEXT SESSION START---
Проект: <active project>
Итог: <verified result>
Контекст: <one or two lasting decisions or constraints>
Проверки: <actual outcomes or «не запускались»>
Осталось: <unfinished work or «нет»>
Следующий шаг: <concrete next step>
---END---
```

Mention whether `history.md` was appended or left unchanged. Keep the block
brief and do not require the user to reconstruct facts from the old chat.
