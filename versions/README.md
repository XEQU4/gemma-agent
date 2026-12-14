# История версий

Конфигурации всех отправленных вариантов агента, распакованные из `submission.zip`.
Бинарные LoRA-веса (`*.safetensors`) не дублируются: у всех версий с adapters это те же файлы,
что в `submission/adapters/`.

| Версия | Public score | Что менялось |
|---|---:|---|
| v01 | 0.10 | baseline: главный агент + read-only sub-agent `code_analyzer`, LoRA adapters |
| v02 | 0.08 | бюджеты времени и уточнённые контракты tools |
| v02_checkpoints | — | вариант v2 с проверкой времени перед дорогими вызовами |
| v03_finalize | 0.06 | финальный ответ сразу после `submit_patch`, без повторных submit |
| v04_thinking | 0.08 | изменённый thinking budget |
| v05_no_lora | — | без LoRA adapters |
| v06_original | — | первая сборка v6 |
| v06_revised | 0.06 | доработанная v6 (аудит: `docs/v6/`) |
| v07 | 0.13 | |
| v08 | 0.10 | |
| v09_budget_fit | **0.18** | минималистичный агент без sub-agent; бюджет 28 tool calls / 8 мин, targeted tests only |
| v10_temp04 | **0.18** | то же без графовых tools, temperature 0.4 |
| v11 | — | `issue_repair_agent`, temperature 0.2 |
| v12 | — | на основе v10: доработанный prompt и бюджеты |
| v13 | — | на основе v09: доработанный prompt |
| v14 | — | v13 + temperature 0.4 |
| v15 | — | новый prompt: «smallest correct change», issue как спецификация для скрытых тестов |

«—» — score не записан. Итог соревнования: public 0.18, private 0.12.
