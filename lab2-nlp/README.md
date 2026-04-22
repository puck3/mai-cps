# Лабораторная работа 2: Инференс LLM (NLP)

Курс "Кибер-физические системы", МАИ.

## Описание

Развёртывание локального LLM-сервера на базе Ollama с моделью Qwen2.5:0.5B и отправка к нему 10 разнообразных запросов через Python-скрипт. Результаты сохраняются в Markdown-отчёт.

Модель: Qwen2.5:0.5B -- компактная языковая модель (500M параметров) от Alibaba Cloud. Сервер: Ollama -- локальный инференс-сервер с REST API.

## Что сделано

Написан скрипт `src/inference.py`, который:
- загружает 10 запросов из `queries.json`
- отправляет каждый запрос к Ollama API (POST /api/generate)
- сохраняет все пары запрос--ответ в `report/inference_report.md`

Запросы охватывают разные типы задач: объяснение понятий, перевод, генерация кода, математика, творческие задания.

## Результаты

Модель справляется с простыми запросами (перевод, математика, генерация кода на Python), но на сложных структурированных вопросах (типы нейронных сетей) даёт нечёткие и повторяющиеся ответы -- ожидаемо для модели в 0.5B параметров.

Полные ответы: [`report/inference_report.md`](report/inference_report.md).

## Запуск

### 1. Установить Ollama

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Скачать модель и запустить сервер

```bash
ollama pull qwen2.5:0.5b
ollama serve
```

### 3. Установить зависимости Python

```bash
pip install -r requirements.txt
```

### 4. Запустить инференс

```bash
python src/inference.py
```

Отчёт сохранится в `report/inference_report.md`.

Дополнительные параметры:

```bash
python src/inference.py --queries queries.json --model qwen2.5:0.5b --temperature 0.7 --output report/inference_report.md
```

## Структура проекта

```
lab2-nlp/
├── README.md
├── requirements.txt
├── queries.json           # 10 запросов к модели
├── src/
│   └── inference.py       # скрипт инференса
└── report/
    └── inference_report.md # отчёт с ответами модели
```
