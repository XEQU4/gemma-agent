# Version history

Configurations of every submitted agent variant, unpacked from `submission.zip`.
LoRA weights (`*.safetensors`) are not duplicated: every version that uses adapters
uses the same files as `submission/adapters/`.

| Version | Public score | Changes |
|---|---:|---|
| v01 | 0.10 | baseline: main agent + read-only `code_analyzer` sub-agent, LoRA adapters |
| v02 | 0.08 | time budgets and refined tool contracts |
| v02_checkpoints | — | v2 variant with time checks before expensive calls |
| v03_finalize | 0.06 | final answer right after `submit_patch`, no repeated submits |
| v04_thinking | 0.08 | modified thinking budget |
| v05_no_lora | — | no LoRA adapters |
| v06_original | — | first v6 build |
| v06_revised | 0.06 | revised v6 (audit: `docs/v6/`) |
| v07 | 0.13 | |
| v08 | 0.10 | |
| v09_budget_fit | **0.18** | minimal agent without sub-agent; 28 tool calls / 8 min budget, targeted tests only |
| v10_temp04 | **0.18** | same without graph tools, temperature 0.4 |
| v11 | — | `issue_repair_agent`, temperature 0.2 |
| v12 | — | based on v10: refined prompt and budgets |
| v13 | — | based on v09: refined prompt |
| v14 | — | v13 + temperature 0.4 |
| v15 | — | new prompt: "smallest correct change", issue text treated as the spec for hidden tests |

"—" means the score was not recorded. Final result: public 0.18, private 0.12.
