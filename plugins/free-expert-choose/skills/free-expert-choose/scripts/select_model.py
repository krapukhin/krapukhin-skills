#!/usr/bin/env python3
"""Выбрать первую бесплатную модель рейтинга с поддержкой инструментов."""

import json
import logging
import re
from urllib.request import Request, urlopen

RANKING_URL = "https://shir-man.com/api/free-llm/top-models"
CATALOG_URL = "https://openrouter.ai/api/v1/models"
MAX_JSON_BYTES = 4 * 1024 * 1024
FREE_ID = re.compile(r"[A-Za-z0-9._~-]+/[A-Za-z0-9._~-]+:free")
ZERO_PRICE = re.compile(r"0(?:\.0+)?")

logger = logging.getLogger(__name__)


def fetch_rows(url: str, key: str) -> list[object]:
    """Получить публичный список, не передавая учётные данные."""
    request = Request(
        url, headers={"Accept": "application/json", "User-Agent": "pi-free-expert/1.0"}
    )
    try:
        with urlopen(request, timeout=8) as response:
            raw = response.read(MAX_JSON_BYTES + 1)
    except OSError as error:
        raise ValueError(f"Не удалось прочитать {url}: {error}") from error
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"Слишком большой ответ: {url}")
    data = json.loads(raw)
    rows = data.get(key) if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise ValueError(f"В ответе {url} нет списка {key}")
    return rows


def select_model(ranking: list[object], catalog: list[object]) -> str:
    """Проверить цену и инструменты по каталогу, сохраняя порядок рейтинга."""
    official = {
        row["id"]: row
        for row in catalog
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    }
    for candidate in ranking:
        model_id = candidate.get("id") if isinstance(candidate, dict) else None
        if not isinstance(model_id, str) or not FREE_ID.fullmatch(model_id):
            continue
        row = official.get(model_id, {})
        pricing = row.get("pricing")
        parameters = row.get("supported_parameters")
        if (
            isinstance(pricing, dict)
            and {"prompt", "completion"} <= pricing.keys()
            and all(ZERO_PRICE.fullmatch(str(price)) for price in pricing.values())
            and isinstance(parameters, list)
            and "tools" in parameters
        ):
            return f"openrouter/{model_id}"
    raise ValueError("В рейтинге нет модели с нулевой ценой и поддержкой tools")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        model = select_model(
            fetch_rows(RANKING_URL, "models"), fetch_rows(CATALOG_URL, "data")
        )
    except (OSError, ValueError) as error:
        logger.error("Free Expert не запущен: %s", error)
        return 1
    print(model)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
