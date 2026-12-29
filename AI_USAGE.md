# Generative AI use (M1–M4)

This file lists every generative AI tool we used in the project, what we used it for, and how we
checked its output. The team decided what to build and how, gave the tool the task, the rules and the
data layout, and reviewed every result before keeping it. We used the tool to write code faster and
to understand concepts better. All decisions, checks and the final content are ours.

## Tools

| Milestone | Tool | Used by |
|---|---|---|
| M1 | Claude Code (Anthropic) | team |
| M2 | Claude Code (Anthropic) | team |
| M3 | Claude Sonnet 5.6 (Anthropic), Claude app | Lokman Örküt |
| M3–M4 | Claude Code with Claude Opus 5.5 (Anthropic) | Muhammed Yıldız, Ayşe Atik |
| M4 | GitHub Copilot | Ayşe Atik (notebook 10) |

## How we worked with the tool

1. **We set the task.** We wrote what the code should do: which files to read, which years to train
   and validate on, which models to compare, and the rules it must follow (no 2025 data before the
   final test, methods from the course only, every number saved to `results/`).
2. **It wrote a draft.** The tool wrote code or text for that task.
3. **We reviewed and ran it.** We read the code, ran the notebooks ourselves and checked the outputs
   against the checks below. Code we did not understand was explained to us before we kept it.
4. **We asked about concepts.** We also used it like a tutor, to explain ideas we then applied
   ourselves.

## What it helped with

| Milestone | Task | Our part | How we checked it |
|---|---|---|---|
| M2 | Data audit, year-based split, baselines B0–B3, EDA notebooks | Chose the split by year, the baselines and what to inspect in each file | Notebooks rerun, numbers compared with the raw files, references checked against their DOI records |
| M3 | First pipeline (`m3_first_pipeline/`): random search, prequential check, experiments E1–E3, first report draft | Set an equal search budget per model family and the experiments to run | Notebook run twice with the same metrics, 2025 excluded by an assertion, M2 scores rerun unchanged |
| M3 | `src/preprocess.py` and notebook 05 | Decided every row and column rule, the 120-day weather window and which columns are leakage | Quality checks in the notebook, row counts checked step by step |
| M3 | `src/models.py`, `src/experiments.py`, notebook 06 (bagging, random forest, boosting, voting, stacking) | Chose the models, the forward-chaining CV and the paired bootstrap | Every number generated from executed notebooks and saved CSVs |
| M3 | English translation of notebooks 01–02 | Reviewed the wording | Notebooks rerun after translation with identical results |
| M4 | Notebook 07 (MLP and model combinations), notebook 08 (2026 submission) | Chose the MLP grid on the inner split 2014–2019 → 2020 and the final model from CV only | Submission file checked for 9,489 rows and no missing values before upload |
| M4 | Notebook 09 (three new features), notebook 11 (locked 2025 test, error analysis) | Proposed the feature ideas from the data and froze the model before 2025 was opened | 2025 scored once, notebook 11 rerun with identical numbers, results saved to `results/` |
| M4 | Notebook 10 (Voting4: GBLUP as a fourth model, earlier-years-only history, dominance and reaction-norm features), written with GitHub Copilot | Ayşe chose the strategy and the added model, Copilot helped write the code | Six executable leakage checks in the notebook, all PASS. 2025 cell locked to one run |
| M4 | Side experiment: rule-based 2025 predictions written by Claude, scored against our models | Designed the test: answers hidden, predictions frozen with a checksum before scoring | Checksum verified before scoring. Run after the model was locked, not used for any choice |
| M4 | Report and slide drafts | Decided the content and the message, edited the text | Every number cross-checked against `results/*.csv` |

## Representative prompts (translated from Turkish)

- "Add the MLP to the models and try voting and stacking combinations, with the same CV."
- "Run the locked 2025 test once with the frozen model and report it next to the baseline."
- "Explain adversarial validation. Would it cause overfitting?"
- "Is this data a time series?"
- "Why did we not get a better score?"
- "Translate the notebooks to English without changing any code."

## Checks that apply to everything

- Every number in the report and slides comes from an executed notebook and a CSV in `results/`.
- The locked test year 2025 is filtered out of EDA and training, with assertions in the modelling
  notebooks (06, 07, 09).
- References were checked against their DOI records.
- Every team member reviewed the code and the text and is responsible for the content.
