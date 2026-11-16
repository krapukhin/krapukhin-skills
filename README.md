# krapukhin-skills

Личный каталог скилов (skills) Dmitry Krapukhin. Плагины распространяются
через marketplace для [Claude Code](https://code.claude.com); `handoff` также
доступен как плагин Codex из этого же репозитория.

## Список скилов

| Плагин    | Скил      | Когда срабатывает                                                                                      | Что делает                                                                                              |
| --------- | --------- | ------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `starter` | `hello`   | Пользователь просит проверить/протестировать, что маркетплейс работает.                                   | Отвечает "Marketplace works!" и называет плагин и маркетплейс, из которых загружен скил.                   |
| `handoff` | `handoff` | В конце задачи: `/handoff` в Claude Code, `$handoff` в Codex или просьба подготовить новый чат. | Записывает проверенный итог без дублей в `history.md` активного проекта и выдаёт короткий блок для следующего чата. |
| `ml-project` | `ml-project-setup` | Старт нового ML/DS-проекта, либо работа с кодом внутри уже такого проекта. | Разворачивает окружение через `uv` (+ `nbformat`) и структуру `data/input`, `data/output`, `src` (адаптеры/модели/постобработка), `notebooks`, `logs`, `prompts`; следит за `logging` вместо `print`, кредами только в `.env`, промптами в `prompts/*.yaml`, логом работы в `HISTORY.md` и комментариями в стиле Ильяхова. |
| `conventions-check` | `conventions-check` | Явный запрос проверить/провести аудит проекта на соответствие ML-конвенциям. | Сверяет проект с правилами `ml-project-setup` (окружение, структура, логирование, секреты, промпты, HISTORY.md, стиль комментариев) и показывает список нарушений перед тем, как что-то чинить. |
| `obsidian` | `obsidian-clean-transcript` | "почисти транскрипт", "причеши лекцию", длинная расшифровка видео-лекции по ML. | Переписывает файл по главам в стиле Ильяхова без подтверждений, ставит тег `clean_transcript_skill`. |
| `obsidian` | `obsidian-fix-article` | Кривой машинный перевод ML-статьи; статья на английском (например, Андрея Лукьяненко), которую нужно перевести; либо просто "почисти статью"/"улучши текст" для уже связного, но раздутого текста. | Три режима: правка перевода по оригиналу (`link:` во фронтматтере), перевод с нуля, или общая редакторская полировка без сверки с оригиналом; ставит тег `skill_improved`/`skill_translated`/`skill_polished`. |
| `obsidian` | `obsidian-llm-gallery-card` | Нужна заметка по модели из LLM Architecture Gallery (Sebastian Raschka) — одна или массово по списку. | Фетчит страницу галереи, вытаскивает Show details, создаёт файл-карточку модели по шаблону с embed картинки архитектуры. |

## Подключение

Добавить маркетплейс:

```
/plugin marketplace add krapukhin/krapukhin-skills
```

Установить плагин из него (например, `starter`):

```
/plugin install starter@krapukhin-skills
```

`krapukhin-skills` — это имя маркетплейса (поле `name` в
`.claude-plugin/marketplace.json`), а не название GitHub-репозитория; в данном
случае они совпадают, но при обращении к маркетплейсу всегда используется
именно это имя.

## Обновление

```
/plugin marketplace update krapukhin-skills
```

## Handoff в Codex (macOS и Ubuntu)

В терминале macOS или Ubuntu с установленным Codex CLI команды одинаковые.
После публикации репозитория добавьте маркетплейс и установите плагин:

```bash
codex plugin marketplace add krapukhin/krapukhin-skills
codex plugin add handoff@krapukhin-skills
```

В новом чате вызывайте `$handoff` или попросите завершить задачу и подготовить
новый чат. Claude Code использует `/handoff`. Оба агента читают один файл
`plugins/handoff/skills/handoff/SKILL.md`.

Когда в репозитории опубликована новая версия `handoff`, обновите снимок
маркетплейса и переустановите плагин, чтобы убрать прежнюю локальную копию:

```bash
codex plugin marketplace upgrade krapukhin-skills
codex plugin remove handoff@krapukhin-skills
codex plugin add handoff@krapukhin-skills
```

Проверить установку можно командой
`codex plugin list --marketplace krapukhin-skills`. Если `handoff` ранее был
установлен вручную как отдельный скилл, его копия может конфликтовать с
версией из плагина; оставьте только один источник перед использованием.

`handoff` пишет в `history.md` активного проекта (строчные буквы). Это
отдельный файл от `HISTORY.md`, который использует `ml-project-setup`.

## Как убрать старые скилы

Скилы, которые раньше лежали как обычные файлы (не через плагин) — например,
`~/.claude/skills/<name>/SKILL.md` (личные, на всех проектах) или
`<project>/.claude/skills/<name>/SKILL.md` (в конкретном проекте) — Claude Code
подхватывает автоматически по факту наличия файла, без отдельной регистрации.
Поэтому убрать такой скил — значит просто удалить его папку:

```bash
rm -rf ~/.claude/skills/<name>
rm -rf <project>/.claude/skills/<name>
```

Больше ничего чистить не нужно — никакого индекса или реестра, который бы
на него ссылался, нет.

## Как подключить скилы этого репозитория в старом проекте

В корне нужного проекта (в самом Claude Code, не в терминале):

```
/plugin marketplace add krapukhin/krapukhin-skills
/plugin install <plugin-name>@krapukhin-skills
/reload-plugins
```

При установке будет предложено выбрать scope:

- **user** (по умолчанию) — доступно вам во всех проектах, ничего не
  записывается в репозиторий проекта;
- **project** — доступно всем, кто клонирует репозиторий проекта
  (`/plugin install <plugin-name>@krapukhin-skills --scope project`);
- **local** — только у вас, но именно в этом репозитории.

`/reload-plugins` нужен, чтобы подхватить установку без перезапуска сессии.

Проверить, что установилось: `/plugin list`.

Убрать плагин из проекта:

```
/plugin uninstall <plugin-name>@krapukhin-skills
```

Удаление самого маркетплейса (`/plugin marketplace remove krapukhin-skills`)
попутно удаляет все установленные из него плагины.

## Где это видно в репозитории старого проекта

- **Scope `user`** — нигде. Всё состояние живёт вне репозитория проекта, в
  `~/.claude/settings.json` (список плагинов и маркетплейсов) и в кеше
  `~/.claude/plugins/cache/`. В git проекта ничего не меняется.
- **Scope `project`** — в `<project>/.claude/settings.json`: появляется
  запись о маркетплейсе в `extraKnownMarketplaces` и о плагине в
  `enabledPlugins`. Этот файл обычно коммитится, так что настройка
  расшарится на всех, кто клонирует репозиторий.
- **Scope `local`** — то же самое, но в `<project>/.claude/settings.local.json`,
  который обычно в `.gitignore` и виден только вам локально.

## Структура репозитория

```
.claude-plugin/marketplace.json   # описание маркетплейса и список плагинов
.agents/plugins/marketplace.json  # каталог Codex (пока только handoff)
plugins/
  <plugin-name>/
    .claude-plugin/plugin.json    # манифест плагина
    plugin.json                   # переносимый манифест, если плагин есть в Codex
    skills/
      <skill-name>/SKILL.md       # скилы плагина
```

## Как добавить новый плагин

1. Создать папку `plugins/<plugin-name>/` (kebab-case).
2. Добавить манифест `plugins/<plugin-name>/.claude-plugin/plugin.json` с
   полями `name`, `version`, `description`.
3. Добавить в `.claude-plugin/marketplace.json` запись в массив `plugins`:
   `{ "name": "<plugin-name>", "source": "<plugin-name>" }`.

## Как добавить новый скил в существующий плагин

Создать новую папку `plugins/<plugin-name>/skills/<skill-name>/` с файлом
`SKILL.md` внутри. Манифест плагина и `marketplace.json` трогать не нужно —
скилы плагина подхватываются автоматически из его `skills/`.

Каждый `SKILL.md` начинается с YAML-фронтматтера (`name`, `description`).
В `description` явно указывайте условие срабатывания ("Use when...") — по
этому полю модель решает, когда подключать скил.

Не забудьте добавить новую строку в таблицу [Список скилов](#список-скилов) выше.

## Совместимость с другими инструментами

Тела скилов (сам `SKILL.md`: фронтматтер `name`/`description` + markdown-
инструкции) пишутся инструмент-агностично и не полагаются на возможности,
специфичные для Claude Code. Формат SKILL.md — открытый стандарт
[agentskills.io](https://agentskills.io), поэтому те же скилы можно
использовать и в Codex CLI, и в OpenCode.

Всё специфичное для Claude Code (хуки, субагенты, MCP-конфигурация и т.п.)
живёт вне папок `skills/` (на верхнем уровне плагина), чтобы не ломать
переносимость самих скилов между инструментами.
