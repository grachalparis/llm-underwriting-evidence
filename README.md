# How much evidence is enough? Code for the running example

Code behind the computed numbers in the paper's stylized running example: an LLM that reads medical records for a life insurer's diabetes field (CS283, Stanford, Fall 2026).

All counts are **stylized**, chosen to illustrate the procedure. They are not data from any insurer or vendor. The code recomputes each margin, confidence bound, sample size and cost from the stated inputs and checks it against the value printed in the paper.

## Files

| File | What it reproduces |
|---|---|
| `stats_core.py` | Helpers: exact (Clopper-Pearson) bounds, Wilson and Newcombe intervals (paired and unpaired), Wald gap, Nam/Connor paired sample size, exact power |
| `running_example.py` | Table D2 margins (Appendix D.3); sizing (Section 4.5, Appendix D.13) and cost (Appendix D.14); Tables D4-D6 (Appendices D.9, D.10, D.12); consistency (Section 4.2); assistive-path fairness (Appendix D.11) |
| `table_d7_sample_sizes.py` | Table D7: files needed to show an error rate below a ceiling |

## Run

Python 3.8 or later, standard library only (no packages to install).

```
python table_d7_sample_sizes.py
python running_example.py
```

Each script prints its values beside the paper's, marks each `OK` or `DIFFERS`, and exits with code 0 only if all of them match.

## Inputs not printed in the paper

- Planning error rates for sizing: 0.25% invented diabetes (1,170 non-diabetic files for the 0.88% ceiling) and 0.5% more adverse decisions (2,470 files for the 1% bound); both at 80% exact power, one-sided 97.5%, steps of 10 files.
- The paired 2x2 cell counts behind the paired differences (in `running_example.py`).
- The paper sizes with its rounded inputs: C_miss = $5,100 (exactly $5,120) and the 0.88% commission ceiling (exactly 0.882%).

## Methods

Exact one-sided binomial bounds; Newcombe (1998) hybrid score intervals, method 10 for paired proportions; Nam (1997) sample size for matched-pair non-inferiority; Wald interval for the document-type gap (90%, equivalence); normal approximation for the assistive-path change by group. Sources and assumptions are in the paper, Appendix D.

The scripts were written with AI assistance (Claude), as disclosed in the paper's AI-use appendix.
