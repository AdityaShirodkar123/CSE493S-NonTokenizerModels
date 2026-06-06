# CSE 493S — Byte-level LM Evaluation

Evaluation notebooks and test harnesses for comparing byte-level language models (Bolmo, EvaByte, HNet) against subword baselines (OLMo) on failure mode tasks and the CUTE character-level benchmark.

---

## Running on Google Colab

### 1. Upload `colab_eval/` to Google Drive

Upload the entire `colab_eval/` folder to your **My Drive** root. The folder already contains the `failure_modes/` test suite — no extra files needed.

```
colab_eval/
  failure_modes/
    arithmetic/
    character_counting/
    character_manipulation/
    format_translation/
    structured_output/
    whitespace_structured/
  bolmo.ipynb           bolmo_cute.ipynb
  olmo.ipynb            olmo_cute.ipynb
  evabyte.ipynb         evabyte_cute.ipynb
  hnet.ipynb            hnet_cute.ipynb
```

### 2. Set the folder name in each notebook

All notebooks mount Drive and save outputs there. Update `DRIVE_FOLDER` at the top if you renamed the folder in My Drive:

```python
DRIVE_FOLDER = 'colab_eval'   # must match the folder name in My Drive
```

### 3. Select the right GPU

**Runtime → Change runtime type → Hardware accelerator → for all notebooks.

| Notebook | GPU |
|---|---|
| `bolmo.ipynb`, `bolmo_cute.ipynb` | G4 High RAM |
| `olmo.ipynb`, `olmo_cute.ipynb` | G4 High RAM |
| `evabyte.ipynb`, `evabyte_cute.ipynb` | A100 High RAM |
| `hnet.ipynb`, `hnet_cute.ipynb` | A100 High RAM |


---

## Notebooks

| Notebook | What it does |
|---|---|
| `bolmo.ipynb` | Bolmo 7B on all failure mode tasks |
| `bolmo_cute.ipynb` | Bolmo 7B on all 14 CUTE tasks |
| `olmo_cute.ipynb` | OLMo 3 7B on all 14 CUTE tasks |
| `evabyte_cute.ipynb` | EvaByte 6.5B on all 14 CUTE tasks |
| `hnet_cute.ipynb` | H-Net on all 14 CUTE tasks |
| `evabyte.ipynb` | EvaByte 6.5B on failure mode tasks |
| `olmo.ipynb` | OLMo 3 7B on failure mode tasks |
| `hnet.ipynb` | HNet on failure mode tasks |

All notebooks are **resumable** — if the Colab session disconnects, re-run and already-finished examples are skipped automatically.

---

## Failure mode categories

| Category | What's tested |
|---|---|
| `arithmetic` | 2- and 3-digit addition, subtraction, multiplication |
| `character_counting` | Letter counts, vowel/consonant counts, word length |
| `character_manipulation` | Spelling, reversal, substitution, removal, contains-char |
| `format_translation` | JSON↔CSV↔YAML↔XML conversion |
| `structured_output` | HTML and Angular template generation |
| `whitespace_structured` | Structured data parsing with whitespace variants |

> **Note**: `structured_output` and `whitespace_structured` results need manual spot-checking — the automated grader can produce false positives on HTML/template tasks.

`N_SHOTS` in each notebook config controls how many few-shot examples are prepended (1–4 for simple tasks, 1–3 for structured tasks).

---

## CUTE benchmark

CUTE ([Leukas/CUTE](https://github.com/Leukas/CUTE)) tests 14 character-level tasks: spelling, detection, and character/word manipulation. Dataset: [`leukas/cute`](https://huggingface.co/datasets/leukas/cute).

Target from the [BOLMO blog](https://allenai.org/blog/bolmo): Bolmo 7B ~78.6% char aggregate vs OLMo 3 7B ~58–59%.
