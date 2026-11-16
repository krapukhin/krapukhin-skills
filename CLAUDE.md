# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A personal Claude Code plugin marketplace (published as `krapukhin/krapukhin-skills`). It has no
build, lint, or repository-wide test tooling. The repository contains JSON manifests, Markdown
skills with YAML frontmatter, and optional helper scripts. Correctness means valid manifests and
skill structure, plus running any changed helper script against a representative sample.

## Verifying changes

There is no build/lint/test suite. After editing marketplace or plugin files, validate manually:

```bash
# marketplace.json and every plugin.json must be valid JSON
python3 -c "import json; json.load(open('.claude-plugin/marketplace.json'))"
python3 -c "import json; json.load(open('plugins/<plugin-name>/.claude-plugin/plugin.json'))"

# every entry in marketplace.json's "plugins" array must resolve under pluginRoot
python3 -c "
import json, os
m = json.load(open('.claude-plugin/marketplace.json'))
for p in m['plugins']:
    path = os.path.join(m['pluginRoot'], p['source'])
    assert os.path.isdir(path), path
"
```

Also parse each `SKILL.md`'s `---`-delimited YAML frontmatter and confirm it contains `name`
and `description`; a text-only check can miss unescaped quotes in a description.

## Architecture

```
.claude-plugin/marketplace.json     # marketplace manifest: name, owner, metadata, pluginRoot, plugins[]
plugins/
  <plugin-name>/
    .claude-plugin/plugin.json      # plugin manifest: name, version, description
    skills/
      <skill-name>/SKILL.md         # one skill: YAML frontmatter + markdown instructions
      <skill-name>/scripts/         # optional helpers used by that skill
```

- `marketplace.json`'s `plugins` array is the single source of truth for which plugins exist; each
  entry's `source` is a relative path under `pluginRoot` (`./plugins`) and must match a directory
  containing a `.claude-plugin/plugin.json`.
- Skills are discovered automatically from a plugin's `skills/` directory — adding a skill only
  requires a new `skills/<skill-name>/SKILL.md`; neither the plugin manifest nor `marketplace.json`
  needs to change.
- Adding a new *plugin* requires two coordinated edits: the new `plugins/<plugin-name>/` directory
  (with its manifest) and a new entry in `marketplace.json`'s `plugins` array.
- `handoff` and `anki` are also listed in `.agents/plugins/marketplace.json` for
  Codex. Their portable manifests are `plugins/<name>/plugin.json`, and both
  hosts read the same files in each plugin's `skills/` directory.
- Naming: kebab-case for both plugin names and skill names.
- Every skill's `description` must state its trigger condition explicitly (e.g. "Use when...") —
  this is the field the model uses to decide whether to load the skill, so vague descriptions make
  the skill undiscoverable in practice.

## Portability boundary

Skill bodies (`SKILL.md`: frontmatter + markdown instructions) are written tool-agnostically and
must not assume Claude Code-specific capabilities. The SKILL.md format itself is the open
[agentskills.io](https://agentskills.io) standard and is also consumed by Codex CLI and OpenCode.
Anything Claude Code-specific (hooks, subagents, MCP config, etc.) belongs at the plugin level,
outside `skills/` directories, so that the skills remain portable across tools.

## Architecture Decisions

- 2026-07-20: `starter` остаётся тестовым плагином; `handoff`, `ml-project` и
  `conventions-check` выделены в отдельные плагины. Скиллы для Obsidian
  сгруппированы в одном плагине `obsidian`.
- 2026-07-20: Общее редактирование статьи, исправление перевода и перевод с
  английского объединены в три режима `obsidian-fix-article`. Дублирующие
  `obsidian-clean-article` и `obsidian-import-article` удалены. Переписывание
  длинного транскрипта и карточка модели остались отдельными скиллами.
- 2026-07-20: `ml-project-setup` закрепляет конвенции в `CLAUDE.md` целевого
  ML-проекта при первичной настройке, поскольку скилл может не включиться при
  последующих обычных запросах по коду. Проверка конвенций вынесена в
  `conventions-check` и запускается по явному запросу.
- 2026-07-22: `README.md` описывает миграцию старых отдельных скиллов и scope
  установки плагинов (`user`, `project`, `local`). Идентификатор маркетплейса
  в командах — поле `name` из `marketplace.json`: `krapukhin-skills`.

## Known Gotchas

- После переименования Obsidian-скилла старый буквальный вызов `/имя-скилла`
  больше не указывает на него; проверяйте также такие вызовы внутри других
  скиллов и README.
- В `obsidian-fix-article` явный запрос пользователя определяет режим раньше
  языка файла; проверка тега `skill_polished` или старого `clean_skill` должна
  идти до составления списка правок.
- `handoff` использует один `SKILL.md` для Claude Code и Codex. Итоги задач
  пишет в строчный `history.md` активного проекта; устойчивые правила при
  необходимости идут в `CLAUDE.md` или `AGENTS.md`. В ML-проектах уже может
  существовать отдельный `HISTORY.md` от `ml-project-setup`.
- Для многострочного `description` с буквальными кавычками используйте YAML
  block scalar (`description: >`), иначе фронтматтер может не разбираться.

## Current State

- Шесть плагинов: `starter`, `handoff`, `ml-project`, `conventions-check`,
  `obsidian`, `anki`. Актуальных Obsidian-скиллов три: `obsidian-clean-transcript`,
  `obsidian-fix-article`, `obsidian-llm-gallery-card`.
- Главные файлы: `.claude-plugin/marketplace.json`, `README.md` и
  `plugins/*/skills/*/SKILL.md`. Подробная хронология — в `HISTORY.md`.
