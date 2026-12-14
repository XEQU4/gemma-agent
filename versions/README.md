# История версий агента

Текстовые конфигурации всех отправленных на Kaggle вариантов, распакованные из `submission.zip`.
Бинарные LoRA-веса (`*.safetensors`) сюда не входят: у всех версий с адаптерами это одни и те же
sample adapters из `submission/adapters/` (см. `docs/ADAPTER_AUDIT.md`).

Оригинальные ZIP хранятся вне репозитория: `../archive/submissions/<версия>/submission.zip`,
контрольные суммы — в `../archive/submissions/SHA256SUMS.txt`.

| Версия | Public score | Что менялось |
|---|---:|---|
| v01 | 0.10 | baseline на основе sample submission |
| v02 | 0.08 | бюджеты времени и контракты tools (соответствие score сборке не подтверждено) |
| v02_checkpoints | — | альтернативная сборка v2 с time checkpoints |
| v03_finalize | 0.06 | финальный ответ после submit_patch |
| v04_thinking | 0.08 | эксперимент с thinking budget |
| v05_no_lora | — | без sample LoRA adapters |
| v06_original | — | первая сборка v6 |
| v06_revised | 0.06 | доработанная v6 (аудит: `docs/v6/`) |
| v07 | 0.13 | |
| v08 | 0.10 | |
| v09_budget_fit_thirdparty | 0.18 | публичная конфигурация Wilmer E. Henao (не моя) |
| v10_davis_temp04_thirdparty | 0.18 | публичная конфигурация shimauchu на основе davis0178 (не моя) |
| v11 | ? | `issue_repair_agent`, temperature 0.2 |
| v12 | ? | на основе v10: свой system prompt и бюджеты |
| v13 | ? | на основе v09: свой system prompt |
| v14 | ? | v13 + temperature 0.4 |
| v15 | ? | переписанный system prompt («smallest correct change»), temperature 0.2 |

Оценки v01–v10 взяты со скриншотов Kaggle; v11–v15 нужно дописать.
