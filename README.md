# krapukhin-skills

Личный каталог скилов (skills) Dmitry Krapukhin. Pi читает скиллы напрямую,
Codex устанавливает их через маркетплейс. У каждого скилла один исходный
`SKILL.md`. Манифесты Claude Code сохранены для прежних установок.

## Список скилов

| Плагин    | Скил      | Когда срабатывает                                                                                      | Что делает                                                                                              |
| --------- | --------- | ------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `starter` | `hello`   | Пользователь просит проверить/протестировать, что маркетплейс работает.                                   | Отвечает "Marketplace works!" и называет плагин и маркетплейс, из которых загружен скил.                   |
| `handoff` | `handoff` | В конце задачи: `/skill:handoff` в Pi, `$handoff` в Codex или просьба подготовить новый чат. | Сверяет результат, обновляет заметки активного проекта без дублей и готовит первый запрос для нового чата с учётом Git, Flow и состояния ноутбука. |
| `ml-project` | `ml-project-setup` | Старт нового ML/DS-проекта, либо работа с кодом внутри уже такого проекта. | Разворачивает окружение через `uv` (+ `nbformat`) и структуру `data/input`, `data/output`, `src` (адаптеры/модели/постобработка), `notebooks`, `logs`, `prompts`; следит за `logging` вместо `print`, кредами только в `.env`, промптами в `prompts/*.yaml`, логом работы в `history.md` и комментариями в стиле Ильяхова. |
| `conventions-check` | `conventions-check` | Явный запрос проверить/провести аудит проекта на соответствие ML-конвенциям. | Сверяет проект с правилами `ml-project-setup` (окружение, структура, логирование, секреты, промпты, history.md, стиль комментариев) и показывает список нарушений перед тем, как что-то чинить. |
| `obsidian` | `obsidian-import-article` | Сохранить статью по URL или из Markdown; перевести обзор Андрея Лукьяненко. | Импортирует без сокращений: сохраняет структуру, формулы, код, подписи и локальные картинки. Для Лукьяненко — перевод и шаблон `11-Arxiv`; у обычных статей язык не меняет без запроса. |
| `obsidian` | `obsidian-edit-text` | Почистить расшифровку, вычитать статью или исправить перевод. | Обрабатывает расшифровку по главам или вычитывает связный текст в стиле Ильяхова. При исправлении перевода сверяется с источником. |
| `obsidian` | `obsidian-llm-gallery-card` | Сверить модели Raschka с vault и Anki. | Показывает план; после подтверждения создаёт карточки с оригиналами схем, обновляет индексы и догружает пропуски в AnkiConnect. |
| `anki` | `anki-english-words` | Пользователь присылает список английских слов или фраз для `Self_Eng_HW`. | Проверяет дубли, создаёт карточки с переводом, примером, произношением, мнемоникой и иллюстрацией. |
| `anki` | `anki-kindle-db` | Пользователь передаёт Kindle `vocab.db` или выгрузку Kmate. | Сверяет слова с исторической выгрузкой и текущей Anki, добавляет только новые карточки с книжной цитатой, мнемоникой и картинкой. |
| `flow` | `flow-spec` | Оформить требования | Создаёт или уточняет `spec.md`. |
| `flow` | `flow-plan` | Спланировать работу по спецификации | Разбивает работу на проверяемые фазы в `plan.md`. |
| `flow` | `flow-tasks` | Подготовить задачи фазы | Создаёт карточки в `tasks.md`. |
| `flow` | `flow-work` | Выполнить задачу или фазу | Проверяет результат и сохраняет прогресс. |
| `flow` | `flow-review` | Проверить приёмку | Пишет `review.md`, создаёт карточки только по выбору пользователя. |
| `procommit` | `procommit` | Сообщение коммита, `check` или `mr` | Проверяет состав коммита или готовит текст коммита и MR без изменения Git. |
| `weekly-review` | `weekly-review` | Разобрать неделю работы | Сводит локальные журналы Pi, Oh My Pi и Codex, расходы и рекомендации. |
| `free-expert-choose` | `free-expert-choose` | Выбрать бесплатную модель для `free-expert` | Сверяет публичный рейтинг с OpenRouter. |
| `fix-pi-open-tui` | `fix-pi-open-tui` | Вернуть компактную панель Pi | Проверяет и восстанавливает локальную правку `pi-open-tui`. |

## Скиллы в Pi

Из этого каталога для глобального подключения выбраны пять скиллов Flow,
`handoff`, `procommit`, `weekly-review`, `free-expert-choose` и `fix-pi-open-tui`.
В `dotfiles` остаются настройки Pi, эксперты и команды. Не подключай весь
`plugins/` глобально: Obsidian и Anki нужны только в соответствующих проектах.
Пока активны прежние копии, не добавляй вторую ссылку с тем же именем.

- Для Flow подключай все пять папок из `plugins/flow/skills/` под исходными именами. `flow-review` читает соседний `flow-tasks`. Без `ask_user` агент спрашивает в чате. Для независимого мнения нужны доступные эксперты.
- `weekly-review` ищет и сохраняет отчёты в `~/snowball_claude`. Для другой папки задай `WEEKLY_REVIEW_DIR` до запуска агента. Укажи абсолютный путь к существующему каталогу.
- `free-expert-choose` требует Python 3.9+ и доступа к публичным рейтингам. Для запуска эксперта нужны Pi, `pi-subagents` и профиль `free-expert`. `fix-pi-open-tui` применим только к локальной установке `pi-open-tui`.

Подключи нужные папки скиллов ссылками в `.agents/skills/` проекта или
`~/.agents/skills/` для всех проектов. Например, из корня Obsidian vault:

```bash
mkdir -p .agents/skills
ln -s /путь/к/krapukhin-skills/plugins/obsidian/skills/obsidian-edit-text .agents/skills/obsidian-edit-text
```

В Pi запусти `/reload`, затем `/skill:obsidian-edit-text`. Для импорта
и галереи подключи `obsidian-import-article` и `obsidian-llm-gallery-card`
тем же способом. Для галереи нужна запущенная Anki с AnkiConnect. Путь
к vault и имя колоды можно передать скрипту. Оставь по одной копии скилла:
`obsidian-edit-text` заменяет `obsidian-clean-transcript` и `obsidian-fix-article`.

## Плагины в Codex (macOS и Ubuntu)

В терминале macOS или Ubuntu с установленным Codex CLI команды одинаковые.
Добавьте маркетплейс и установите нужные плагины:

```bash
codex plugin marketplace add krapukhin/krapukhin-skills
codex plugin add starter@krapukhin-skills
codex plugin add handoff@krapukhin-skills
codex plugin add flow@krapukhin-skills
codex plugin add procommit@krapukhin-skills
codex plugin add weekly-review@krapukhin-skills
codex plugin add ml-project@krapukhin-skills
codex plugin add conventions-check@krapukhin-skills
codex plugin add obsidian@krapukhin-skills
codex plugin add anki@krapukhin-skills
```

Чтобы проверить неопубликованные изменения, добавь локальную копию вместо
GitHub: `codex plugin marketplace add /путь/к/krapukhin-skills`.

Устанавливайте только те плагины, которые нужны. В новом чате вызывайте
`$handoff` или попросите завершить задачу и подготовить новый чат.

Для `anki` нужен доступ агента к запущенной локальной Anki через AnkiConnect
и возможность генерировать изображения. В Codex слова можно отправлять списком
по одному на строке; для Kindle передайте `vocab.db`. Если эти скиллы уже
установлены вручную в `~/.codex/skills`, оставьте один источник перед
использованием плагина, чтобы избежать дублей.

Когда опубликована новая версия плагина, обновите снимок маркетплейса и
переустановите нужный плагин, чтобы убрать прежнюю локальную копию (пример для
`obsidian`):

```bash
codex plugin marketplace upgrade krapukhin-skills
codex plugin remove obsidian@krapukhin-skills
codex plugin add obsidian@krapukhin-skills
```

Проверить установку можно командой
`codex plugin list --marketplace krapukhin-skills`. Если любой из скиллов уже
установлен вручную как отдельная копия, она может конфликтовать с версией из
плагина; оставьте только один источник перед использованием.

`handoff` следует правилам активного проекта. Если путь не задан, использует
существующий `history.md` или `HISTORY.md` без переименования. Если журнала нет,
создаёт `history.md` при первом новом результате. Повторный вызов без новой
работы выдаёт блок для чата, но не меняет файлы. В новых ML-проектах
`ml-project-setup` использует `history.md`.

## Прежние установки Claude Code

Ниже – справка для проектов, которые раньше подключали этот маркетплейс
через Claude Code.

### Как убрать старые скилы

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

### Как подключались скилы в старом проекте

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

### Где хранятся настройки в старом проекте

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
.agents/plugins/marketplace.json  # каталог Codex с теми же плагинами
plugins/
  <plugin-name>/
    .claude-plugin/plugin.json    # манифест плагина
    plugin.json                   # переносимый манифест для Codex
    skills/
      <skill-name>/SKILL.md       # скилы плагина
      <skill-name>/scripts/       # вспомогательные скрипты, если нужны
```

## Как добавить новый плагин

1. Создать папку `plugins/<plugin-name>/` (kebab-case).
2. Добавить манифест `plugins/<plugin-name>/.claude-plugin/plugin.json` с
   полями `name`, `version`, `description`.
3. Добавить в `.claude-plugin/marketplace.json` запись в массив `plugins`:
   `{ "name": "<plugin-name>", "source": "<plugin-name>" }`.

Добавьте `plugins/<plugin-name>/plugin.json` и запись в
`.agents/plugins/marketplace.json` с путём `./plugins/<plugin-name>`.

## Как добавить новый скил в существующий плагин

Создать новую папку `plugins/<plugin-name>/skills/<skill-name>/` с файлом
`SKILL.md` внутри. Манифест плагина и `marketplace.json` трогать не нужно —
скилы плагина подхватываются автоматически из его `skills/`.

Каждый `SKILL.md` начинается с YAML-фронтматтера (`name`, `description`).
В `description` явно указывайте условие срабатывания ("Use when...") — по
этому полю модель решает, когда подключать скил.

Не забудьте добавить новую строку в таблицу [Список скилов](#список-скилов) выше.

## Совместимость с другими инструментами

Скиллы используют формат [agentskills.io](https://agentskills.io). Оба каталога
перечисляют одни и те же плагины, но установка плагина не добавляет инструменты
Pi в другой клиент. Если нужного инструмента нет, используй описанную в скилле
альтернативу или сообщи об ограничении.

Всё специфичное для Claude Code (хуки, субагенты, MCP-конфигурация и т.п.)
живёт вне папок `skills/` (на верхнем уровне плагина), чтобы не ломать
переносимость самих скилов между инструментами.
