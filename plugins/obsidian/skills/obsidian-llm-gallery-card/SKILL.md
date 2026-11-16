---
name: obsidian-llm-gallery-card
description: "Создание карточки модели из LLM Architecture Gallery (Sebastian Raschka)
в формате заметки Obsidian.
Используй когда нужно сделать заметку по конкретной LLM из галереи
https://sebastianraschka.com/llm-architecture-gallery/ — на одну модель или массово
по списку. Фетчит страницу галереи, вытаскивает Show details, создаёт файл
с фронтматтером и embed картинки архитектуры."
---

# LLM Gallery Card — карточка модели из галереи

## Источник

Канонический URL: `https://sebastianraschka.com/llm-architecture-gallery/`
Автор: Sebastian Raschka.

## Что делать

1. Если пользователь передал имя модели — работай с ней. Если передал несколько или сказал «по списку» — открой `10-Knowledge/82-llm-gallery/models-list.md` и иди по моделям, которые ещё не имеют файла.
2. Для каждой модели сделай **один** WebFetch к URL галереи. Из ответа извлеки все поля из блока Show details именно для запрошенной модели.
3. Определи slug картинки. Шаблон URL: `https://sebastianraschka.com/llm-architecture-gallery/images/architectures/<slug>.webp`
   - slug — имя в нижнем регистре, пробелы и `(`, `)`, `.` заменены на `-`, лишние дефисы схлопнуть. Примеры: `GPT-2 XL (1.5B)` → `gpt-2-xl`, `Llama 3 (8B)` → `llama-3-8b`, `DeepSeek V3 (671B)` → `deepseek-v3`, `Qwen3 (235B-A22B)` → `qwen3-235b-a22b`.
   - Не угадывай — проверь через `curl -sI <url> | head -1`, что отдаётся HTTP 200. Если 404, попробуй варианты (без размера, с размером, с/без точек). Если ничего не работает — впиши URL по основному шаблону и пометь `[?]` рядом в заметке.
4. Создай файл `10-Knowledge/82-llm-gallery/<Имя модели как в галерее>.md`. Имя файла = title в галерее **с круглыми скобками и размером**, без переименований. Примеры: `GPT-2 XL (1.5B).md`, `Qwen3 (235B-A22B).md`, `MiniMax M2.7 (230B).md`.
5. После создания файла Obsidian-плагин сам подтянет картинку в `attachments/` и добавит во фронтматтер поля `feature:` и `thumbnail:` — это нормально, ничего не трогай.

## Шаблон заметки

```markdown
---
type: model-card
title: <Имя модели как в галерее>
organization: <организация>
release_date: <YYYY-MM-DD>
parameters: <напр. 1.5B или 671B>
active_parameters: <если MoE, напр. A22B; иначе убери поле>
license: <лицензия>
source: https://sebastianraschka.com/llm-architecture-gallery/
tags:
  - llm
  - gallery
  - <organization-slug>
  - <dense | moe>
---

# <Имя модели как в галерее>

Запись из [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/) (Sebastian Raschka).

![Архитектура <Имя модели>](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/<slug>.webp)

## Основные параметры

- **Организация**: <…>
- **Дата релиза**: <…>
- **Параметров (всего)**: <…>
- **Active params** (если MoE): <…>
- **Лицензия**: <…>

## Архитектура

- **Тип декодера**: Dense / MoE
- **Слоёв всего**: <…>
- **Состав слоёв**: <напр. 48 × MHA, или 3 × dense + 58 × MoE>
- **Тип attention**: MHA / GQA / MLA / MQA / sliding-window / hybrid
- **KV heads / Q heads / head dim**: <если указаны>
- **Positional encoding**: RoPE / learned absolute / NoPE / …
- **Нормализация**: LayerNorm / RMSNorm / QK-norm
- **Активация / FFN**: GELU / SwiGLU / GeGLU / …
- **MoE**: число экспертов / активных экспертов / shared experts / роутер (если применимо)
- **Прочее**: dropout, MTP, MLA latents и т.п.

## Контекст и память

- **Context window**: <…>
- **Vocab size**: <…>
- **KV cache на токен (bf16)**: <…>

## Заметки

- <Короткие тезисы из секции описания/комментариев Raschka — своими словами, не копировать дословно>
- <Чем эта модель примечательна в галерее>

## Ссылки

- <Технический отчёт / paper>
- <Config на HF>
- <Model card / репозиторий>

## Связанные концепции

- [[<релевантный термин>]] — напр. [[MHA]], [[GQA]], [[MoE]], [[RoPE]], [[SwiGLU]], [[MLA]]
```

## Правила

### Поля frontmatter
- `type` всегда `model-card`.
- `release_date` — формат `YYYY-MM-DD`. Если в галерее указан только месяц — `YYYY-MM-01` и пометь `[?]` в теле заметки.
- `parameters` — то число, что в скобках названия модели (`1.5B`, `671B`, `30B-A3B` целиком).
- `active_parameters` — добавляй только для MoE, иначе удаляй строку.
- `tags`: минимум `llm`, `gallery`, slug организации (`openai`, `meta`, `deepseek`, `mistral`, `google`, `alibaba`, `moonshot`, `zhipu`, `xai`, `minimax`, `nvidia`, `microsoft`, `ibm`, `cohere`, `allen-ai` и т.д.) и `dense` / `moe`. Не добавляй размер тегом.

### Содержимое
- Поля, которых нет в Show details, **убирай**, а не пиши «нет данных». Заметка должна выглядеть чисто.
- Описательные комментарии Raschka **пересказывай своими словами** на русском. Не копируй прозу дословно (1–2 ключевых тезиса достаточно).
- Числа, имена параметров, лицензии, даты — переноси точно.
- Английские технические термины не переводи: dense, MoE, attention, GQA, MHA, MLA, RoPE, RMSNorm, SwiGLU, KV cache, vocab, context window, fine-tuning, inference, baseline и т.д.

### Картинка
- Полноразмерная: `…/images/architectures/<slug>.webp` (не thumbnail).
- Embed внешним URL — Obsidian-плагин сам скачает в `attachments/` и переоформит ссылку. Не предзаливай файл сам.

### Массовый прогон
- Бери модели из списка `10-Knowledge/82-llm-gallery/models-list.md` сверху вниз.
- Перед созданием файла проверь, нет ли такой заметки в папке. Если есть — пропусти.
- Одна модель = один WebFetch к галерее + один curl-чек URL картинки. Не делай лишних запросов.

### Что НЕ делать
- Не переименовывай файлы из `models-list.md` — название должно совпадать буква-в-букву, включая регистр и скобки.
- Не редактируй уже существующие файлы (там может быть ручная правка от пользователя).
- Не трогай `feature:` / `thumbnail:` во фронтматтере, если они появились — это работа Obsidian-плагина.
- Не выдумывай поля, которых нет в Show details. Лучше короткая, но честная карточка.
