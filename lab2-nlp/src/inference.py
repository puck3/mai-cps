"""Скрипт инференса LLM через Ollama API.

Отправляет запросы к серверу Ollama с моделью Qwen2.5:0.5B,
собирает ответы и формирует отчёт инференса.
"""

import json
import argparse
from pathlib import Path

import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:0.5b"


def send_query(prompt: str, model: str = DEFAULT_MODEL, temperature: float = 0.7) -> str:
    """Отправляет запрос к Ollama серверу и возвращает ответ модели.

    Args:
        prompt: Текст запроса к модели.
        model: Название модели на сервере Ollama.
        temperature: Температура генерации (0.0 — детерминированный, 1.0 — креативный).

    Returns:
        Полный текст ответа модели.

    Raises:
        requests.RequestException: При ошибке соединения с сервером.
        ValueError: При некорректном ответе от сервера.
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
        },
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()

    data = response.json()
    if "response" not in data:
        raise ValueError(f"Некорректный ответ от сервера: {data}")

    return data["response"]


def load_queries(path: str) -> list[dict]:
    """Загружает список запросов из JSON-файла.

    Args:
        path: Путь к JSON-файлу с запросами.

    Returns:
        Список словарей с полями 'id' и 'prompt'.
    """
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_inference(queries: list[dict], model: str = DEFAULT_MODEL, temperature: float = 0.7) -> list[dict]:
    """Прогоняет список запросов через модель и собирает результаты.

    Args:
        queries: Список словарей с полями 'id' и 'prompt'.
        model: Название модели на сервере Ollama.
        temperature: Температура генерации.

    Returns:
        Список словарей с полями 'id', 'prompt' и 'response'.
    """
    results = []
    for q in queries:
        print(f"[{q['id']}/10] Отправка запроса: {q['prompt'][:50]}...")
        try:
            answer = send_query(q["prompt"], model=model, temperature=temperature)
        except requests.RequestException as e:
            answer = f"ОШИБКА: {e}"
        results.append({
            "id": q["id"],
            "prompt": q["prompt"],
            "response": answer,
        })
        print(f"  -> Ответ получен ({len(answer)} символов)")
    return results


def generate_report(results: list[dict], output_path: str) -> None:
    """Генерирует Markdown-отчёт инференса в виде таблицы.

    Args:
        results: Список результатов инференса.
        output_path: Путь к выходному .md файлу.
    """
    lines = [
        "# Отчёт инференса LLM",
        "",
        f"**Модель:** {DEFAULT_MODEL}",
        "",
        "| № | Запрос к LLM | Ответ LLM |",
        "|---|---|---|",
    ]

    for r in results:
        prompt = r["prompt"].replace("|", "\\|").replace("\n", " ")
        response = r["response"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {r['id']} | {prompt} | {response} |")

    lines.append("")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"\nОтчёт сохранён: {output_path}")


def main():
    """Точка входа: загружает запросы, выполняет инференс, сохраняет отчёт."""
    parser = argparse.ArgumentParser(description="Инференс LLM через Ollama API")
    parser.add_argument("--queries", default="queries.json", help="Путь к JSON с запросами")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Модель Ollama")
    parser.add_argument("--temperature", type=float, default=0.7, help="Температура генерации")
    parser.add_argument("--output", default="report/inference_report.md", help="Путь к отчёту")
    args = parser.parse_args()

    queries = load_queries(args.queries)
    print(f"Загружено {len(queries)} запросов. Модель: {args.model}\n")

    results = run_inference(queries, model=args.model, temperature=args.temperature)
    generate_report(results, args.output)


if __name__ == "__main__":
    main()
