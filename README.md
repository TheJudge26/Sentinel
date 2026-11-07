# GemmaDev-Sentinel

An autonomous, multi-agent software engineering agent powered by Google DeepMind's **Gemma 4** open-weights architecture (`gemma-4-31b-it-qat-w4a16-ct`), architected for the [Google Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent/overview) and real-world SWE-bench repository repair.

---

## Architecture Overview

GemmaDev-Sentinel decouples repository problem solving into two interlocking loops governed by declarative Google ADK schemas, two specialized sub-agents, and four modular ADK skills:

1. **Outer Graph Localization Loop:** Leverages pre-computed AST call graphs and symbol embeddings (`search_similar_code`, `get_code_neighbors`) combined with the **AST Code Skeletonizer** (`skills/code_skeletonizer/`) to compress 2,000-line modules down to 80 tokens, isolating target functions in fewer than 2,500 tokens.
2. **Inner Test-Driven Self-Correction Loop:** Enforces a strict 4-phase protocol:
   - **Localize:** Pinpoints the faulty symbol using code graphs.
   - **Reproduce (TDD):** Synthesizes a standalone `reproduce_issue.py` script and validates failure on the unpatched codebase.
   - **Repair & Lint:** Applies surgical replacements via `edit_file` and verifies syntax in milliseconds using the **Fast AST Syntax Linter** (`skills/syntax_linter/`).
   - **Review, Guard & Submit:** Hands the diff to the **Senior Patch Verifier Sub-Agent** (`sub_agents/patch_verifier.yaml`), runs the **Pre-Submission Diff Guard** (`skills/diff_guard/`) to prevent test-file disqualifications, and finalizes via `submit_patch()`.

---

## Clean Repository Structure

```text
Sentinel/
├── agent.yaml                 # Root competition agent configuration manifest
├── eval_config.yaml           # Execution budget limits (timeouts, turns, tool calls)
├── sentinel_cli.py            # Unified command-line interface for the entire agent
├── README.md                  # Project documentation & architecture overview
├── LICENSE                    # Apache 2.0 open-source license
├── .gitignore, .env           # Environment configuration & credential protection
│
├── configs/
│   └── sampling.yaml          # Sampling temperature & 4096 thinking token budget
├── prompts/
│   ├── system.md              # Master SWE developer instructions
│   ├── analyzer.md            # Code Analyzer sub-agent prompt
│   └── verifier.md            # Patch Verifier sub-agent review checklist
├── skills/
│   ├── tdd_repair/            # Procedural TDD program repair skill
│   ├── code_skeletonizer/     # AST context compressor for multi-thousand line files
│   ├── syntax_linter/         # Millisecond AST and bytecode syntax validator
│   └── diff_guard/            # Disqualification prevention & test revert guard
├── sub_agents/
│   ├── code_analyzer.yaml     # Graph & symbol tracing sub-agent
│   └── patch_verifier.yaml    # Independent peer code reviewer sub-agent
│
├── scripts/                   # Developer & Verification Tools
│   ├── pack_and_verify.py     # Google ADK compiler validator & submission.zip packager
│   ├── grade_patch.py         # Local Phase 2 verification sandbox and test grader
│   ├── inspect_task.py        # Benchmark task inspector for data/tasks.jsonl
│   ├── simulate_agent.py      # Session simulator for prompt injection testing
│   ├── prepare_sft_data.py    # SFT trajectory generator for LoRA instruction tuning
│   └── train_lora.py          # PyTorch + PEFT QLoRA trainer for Gemma 4
│
├── integrations/              # Production API Integrations
│   └── github_bot.py          # Autonomous GitHub REST API App (Issue -> PR)
│
├── docs/                      # Research & Reference Documents
│   ├── RESEARCH_PAPER.md      # 3,000-word paper for the Kaggle Paper Track
│   └── HARNESS_README.md      # Official Kaggle competitor technical guide
│
└── data/                      # Benchmark Datasets
    ├── tasks.jsonl            # 129 real-world SWE benchmark tasks
    └── sft_dataset.jsonl      # 129 instruction-tuning conversational pairs
```

---

## Unified CLI Usage

Sentinel includes a unified Command-Line Interface (`sentinel_cli.py`) for all operations:

```bash
# Validate configuration and build submission.zip for Kaggle
python sentinel_cli.py pack

# Inspect a benchmark task from data/tasks.jsonl
python sentinel_cli.py task 0

# List all 129 available benchmark tasks
python sentinel_cli.py list

# Grade a reference or candidate patch against hidden unit tests
python sentinel_cli.py grade 0

# Run instant AST & syntax linter on modified files
python sentinel_cli.py lint

# Generate LoRA instruction tuning trajectories
python sentinel_cli.py sft

# Run the autonomous GitHub bot on an issue
python sentinel_cli.py bot TheJudge26/Sentinel 1
```

---

## Autonomous GitHub Integration

GemmaDev-Sentinel connects to GitHub via the GitHub REST API (`PyGithub`), qualifying for the **GitHub Developer Program**:
- Ingests issue titles, descriptions, and comments.
- Formats tasks into Sentinel's prompt specification.
- Creates dedicated working branches (`sentinel/fix-issue-<id>`).
- Opens automated Pull Requests with detailed diagnosis and verified patches.

### Running the GitHub Bot
Create a local `.env` file (ignored by `.gitignore`):
```env
GITHUB_TOKEN=your_personal_access_token_here
```

Run against any repository issue:
```bash
python sentinel_cli.py bot <owner/repo> <issue_number>
```

---

## Competitions & Deliverables

1. **[Google - The Gemma 4 Developer Agent Competition ($65,000 Prize Pool)](https://www.kaggle.com/competitions/gemma-4-developer-agent/overview):**
   - Main Agent Track evaluating autonomous repository-level program repair on 4x NVIDIA L4 GPUs.
   - Submission Package: `submission.zip` (compiled and verified via `python sentinel_cli.py pack`).
   - Fully compliant with Google ADK declarative YAML specifications and `< 3 GiB` limits.
2. **[Google - The Gemma 4 Developer Agent Paper Track ($35,000 Prize Pool)](https://www.kaggle.com/competitions/gemma-4-developer-agent-paper):**
   - Research Paper Track evaluating methodology, multi-agent decomposition, ablation studies, and empirical benchmarks.
   - Official Kaggle Submission Writeup: [GemmaDev-Sentinel Kaggle Writeup](https://kaggle.com/competitions/gemma-4-developer-agent-paper/writeups/new-writeup-1792194143339)
   - Local Paper Markdown: `docs/RESEARCH_PAPER.md` (3,000 words).

---

## License

This project is licensed under the Apache License, Version 2.0.
