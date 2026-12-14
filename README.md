# Gemma Agent

An autonomous coding agent built on **Gemma 4 31B** for the Kaggle
[Google — The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent).
The agent receives an issue from a real-world Python repository (FastAPI, Requests, Rich, etc.),
locates the relevant code, implements a fix, verifies it with a targeted test and submits a patch.
The score is the fraction of tasks where the hidden tests pass.

## Results

| Leaderboard | Score | Rank |
|---|---:|---:|
| Public | **0.18** | 1824 |
| Private (final) | **0.12** | 4825 |

The competition is over; 14 submissions in total. Per-version breakdown: [`versions/`](versions/README.md).

## How the agent works

The agent is defined declaratively in YAML and executed by the competition harness
(an ADK-style `LlmAgent`). There is no custom agent loop in the submission: behaviour is
controlled by the prompt, the tool set, sampling parameters and execution budgets.

```
submission/
├── agent.yaml                     main agent: model, LoRA adapter, tools, sub-agent
├── prompts/system.md              system prompt: "locate → fix → targeted test → submit"
├── prompts/analyzer.md
├── sub_agents/code_analyzer.yaml  read-only sub-agent for code-graph analysis
├── configs/sampling.yaml          temperature, top_p, thinking budget
├── eval_config.yaml               budgets: per-command timeout, tool calls, minutes, turns
└── adapters/                      sample LoRA adapters (main_lora, tool_lora)
```

- **Model:** `gemma-4-31b-it-qat-w4a16-ct`, thinking budget 4096.
- **Tools:** `run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`,
  plus graph tools `get_code_neighbors` / `search_similar_code` / `get_code_subgraph`.
- **`code_analyzer` sub-agent:** read-only; returns a report with paths, root cause, minimal fix and a verification step.

## Experiments

Main hypotheses (details in `docs/PHASE_A*.md`):

- **Budgets and time checkpoints (v2):** the agent checks remaining time before expensive calls.
- **Finalization after `submit_patch` (v3):** no repeated submits, no stray files.
- **Thinking budget (v4)** and **no LoRA (v5):** the audit showed the sample adapters have practically no effect (`docs/ADAPTER_AUDIT.md`).
- **Minimal configs without a sub-agent (v9–v15):** short prompt, targeted tests only,
  full test suite runs forbidden, 28 tool calls / 8 minutes budget. Best public score: 0.18.

Key takeaway: on this task, strict budget discipline and preventing the agent from wandering
around the repository matter far more than a complex multi-agent architecture.

## Repository layout

```
├── submission/   current agent configuration
├── versions/     configs of every submitted version v01–v15 + score table
├── scripts/      build_submission.py — static validation and reproducible ZIP build
├── docs/         phase reports A1–A6, trace reviews, harness and adapter audits, submission log (in Russian)
└── showcase/     offline project demo (open showcase/index.html)
```

Competition data (snapshots, code graphs, embeddings, ~42 GB) is not included.

## Building the submission

Requires [uv](https://docs.astral.sh/uv/) and Python ≥ 3.13.

```bash
uv run --group validation python -B scripts/build_submission.py
```

The script:
- validates YAML, `!include` / `config_path` references and that a single model is used;
- builds `dist/submission.zip` twice with fixed timestamps and compares SHA-256 (reproducible build);
- checks CRC and byte-for-byte equality with the sources.

`agent.yaml` sits at the archive root. Existing output is never overwritten — use `--output dist/<name>.zip` for a new name.

This is static validation only: the official compiler and runtime harness were not run locally.

## Branches

`main` is the final state. Experiment branches: `a4-v2-budget-tools`, `a6-v3-finalize`,
`a6-v4-thinking`, `a6-v5-no-lora`.
