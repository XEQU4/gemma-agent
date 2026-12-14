# Gemma Agent

Автономный coding-агент на **Gemma 4 31B** для соревнования Kaggle
[Google — The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent).
Агент получает issue из реального Python-репозитория (FastAPI, Requests, Rich и др.),
сам находит нужный код, вносит исправление, проверяет его тестом и отправляет patch.
Оценка — доля задач, на которых проходят скрытые тесты.

## Результат

| Leaderboard | Score | Место |
|---|---:|---:|
| Public | **0.18** | 1824 |
| Private (финал) | **0.12** | 4825 |

Соревнование завершено, всего 14 отправок. По версиям — в [`versions/`](versions/README.md).

## Как устроен агент

Агент описывается декларативно, в YAML, а запускает его harness соревнования
(в духе Google ADK `LlmAgent`). Кода самого цикла агента в submission нет:
поведение задают prompt, набор tools, параметры sampling и бюджеты.

```
submission/
├── agent.yaml              главный агент: модель, LoRA adapter, tools, sub-agent
├── prompts/system.md       system prompt: workflow «найти → исправить → targeted test → submit»
├── prompts/analyzer.md
├── sub_agents/code_analyzer.yaml   read-only sub-agent для анализа кода по графу символов
├── configs/sampling.yaml   temperature, top_p, thinking budget
├── eval_config.yaml        бюджеты: время на команду, tool calls, минуты, turns
└── adapters/               sample LoRA adapters (main_lora, tool_lora)
```

- **Модель:** `gemma-4-31b-it-qat-w4a16-ct`, thinking budget 4096.
- **Tools:** `run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`,
  графовые `get_code_neighbors` / `search_similar_code` / `get_code_subgraph`.
- **Sub-agent `code_analyzer`:** только читает код и возвращает отчёт: пути, причину, минимальный фикс, способ проверки.

## Что пробовал

Основные гипотезы (подробнее в отчётах `docs/PHASE_A*.md`):

- **Бюджеты и time checkpoints (v2):** агент чаще проверяет оставшееся время перед дорогими вызовами.
- **Финализация после `submit_patch` (v3):** запрет повторных submit и лишних файлов.
- **Thinking budget (v4)** и **отказ от LoRA (v5):** аудит показал, что sample adapters практически не влияют на результат (`docs/ADAPTER_AUDIT.md`).
- **Минималистичные конфиги без sub-agent (v9–v15):** короткий prompt, только targeted tests,
  запрет на прогон полного test suite, бюджет 28 tool calls и 8 минут. Лучший public score — 0.18.

Главный вывод: на этой задаче сильнее всего влияют дисциплина бюджета и запрет «блуждания»
по репозиторию, а не сложная архитектура с sub-agent'ами.

## Структура репозитория

```
├── submission/   актуальная конфигурация агента
├── versions/     конфиги всех отправленных версий v01–v15 и таблица scores
├── scripts/      build_submission.py — статическая проверка и воспроизводимая сборка ZIP
├── docs/         отчёты по фазам A1–A6, ревью трейсов, аудит harness и adapters, журнал отправок
└── showcase/     офлайн-демо проекта (откройте showcase/index.html)
```

Данные соревнования (snapshots, графы, embeddings, около 42 ГБ) в репозиторий не входят.

## Сборка submission

Нужен [uv](https://docs.astral.sh/uv/) и Python ≥ 3.13.

```bash
uv run --group validation python -B scripts/build_submission.py
```

Скрипт:
- проверяет YAML, ссылки `!include` и `config_path` и наличие единственной модели;
- дважды собирает `dist/submission.zip` с фиксированными timestamps и сравнивает SHA-256 (воспроизводимая сборка);
- проверяет CRC и побайтовое совпадение с исходниками.

`agent.yaml` лежит в корне архива. Существующий output не перезаписывается, другое имя задаётся через `--output dist/<name>.zip`.

Это статическая проверка: официальный compiler и runtime harness локально не запускались.

## Ветки

`main` — итоговое состояние. Экспериментальные ветки: `a4-v2-budget-tools`, `a6-v3-finalize`,
`a6-v4-thinking`, `a6-v5-no-lora`.
