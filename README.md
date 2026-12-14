# Gemma Developer Agent

Проект агента для Kaggle Gemma 4 Developer Agent Competition. Рабочий uv-project находится в этой папке; конфигурация отправляемого агента — в `submission/`.

## Структура

```
kaggle/
├── submission/        текущая конфигурация агента (YAML, prompts, sampling, sample LoRA adapters)
├── versions/          конфиги всех отправленных версий v01–v15 + таблица scores
├── scripts/           build_submission.py — статическая проверка и воспроизводимая сборка ZIP
├── docs/              отчёты по фазам A1–A6, ревью B3–B7, аудит адаптеров, журнал отправок, docs/v6/
├── showcase/          офлайн-демо проекта (index.html + DEMO_GUIDE.md)
├── pyproject.toml     uv-проект (группа validation: PyYAML)
└── main.py            заглушка uv
```

Не входят в Git (лежат рядом, в родительской папке):

- `../data/` — данные соревнования: `gemma4-data/` (snapshots, graphs, embeddings, wheels, tasks.jsonl) и исходный `gemma-4-developer-agent.zip`, ~42 ГБ.
- `../archive/` — оригинальные `submission.zip` всех версий, evidence-архивы B4–B7, старые копии worktree.
- `dist/`, `results/`, `runs/` — локальные артефакты сборки и прогонов.

Ветки: `main`, `a4-v2-budget-tools`, `a6-v3-finalize`, `a6-v4-thinking`, `a6-v5-no-lora`.

## Статус v1

Используется `gemma-4-31b-it-qat-w4a16-ct`. Оба sample adapters сохранены без изменений.
Analyzer работает read-only; его instruction и sampling размещены inline, parent traversal в includes устранён.
Evaluation budgets: 120 секунд на команду, 50 tool calls, 4 минуты, 80 turns.

Проверены YAML syntax, references, единственная модель и SHA-256 неизменённых файлов.
**Official compiler и runtime evaluation не запускались**: harness отсутствует в проверенных environments. Совместимость adapters при загрузке модели и качество решения задач не подтверждены.
В A3 выполнены статическая проверка и воспроизводимая сборка локального ZIP. По сообщению пользователя, первая отправка v1 на Kaggle выполнена 30.10.2026 около 18:02 по Астане; последний сообщённый статус — Notebook Running, score пока нет. Подробности: [журнал отправок](docs/SUBMISSIONS.md).

Не коммитьте `.env`, credentials, токены, приватные ключи и локальные данные.

## Статическая проверка и сборка ZIP

Зависимость проверки объявлена в `pyproject.toml`: группа `validation`, `PyYAML==6.0.3`.
Команда из корня проекта для environment с этой группой (uv может синхронизировать dependency environment):

```powershell
uv run --group validation python -B scripts/build_submission.py
```

В A3 фактически выполнено с уже установленным PyYAML 6.0.3 и системным Python 3.14.0:

```powershell
python -B -X utf8 scripts/build_submission.py
```

Скрипт проверяет submission, дважды строит ZIP с фиксированными timestamps и сортировкой entries,
сравнивает SHA-256, проверяет CRC через `testzip()` и побайтовое равенство исходникам.
Результат: `dist/submission.zip`; `agent.yaml` расположен в корне архива.
В ZIP входят только файлы `submission/`; используется `ZIP_STORED` без сжатия.

Существующий output не перезаписывается. Для повторного запуска выберите новое имя:

```powershell
python -B -X utf8 scripts/build_submission.py --output dist/submission-recheck.zip
```

Это **статическая проверка v1**, не official compilation и не runtime validation.
Проверяются LlmAgent и ссылки config_path; YAML aliases/merge keys, skills и другие agent classes
консервативно отклоняются. Подробнее: `docs/PHASE_A3_REPORT.md`.
