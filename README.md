# Smart Ambulance Systems: A Critical Review

Data, model code, results, and figures for the review article *Smart Ambulance Systems: A Critical Review of Healthcare Data Integration, AI-Enabled Knowledge Extraction, and Intelligent Emergency Applications*.

**Contact:** Muhammad Asghar Khan ([@khayyam2302](https://github.com/khayyam2302))

The article is unpublished. The manuscript text is not included here.

## Main results

The review codes 62 evaluative studies by theme, design, endpoint, validation, and maturity. It also models the probability that a usable patient record reaches an ambulance crew.

### Record accessibility model

All values below are modeled. None is an observation.

| Scenario | Usable records per 1,000 patients |
|:--|--:|
| Crew request at the 2009 rate | 71 |
| Crew request with better matching | 91 |
| Automatic lookup | 439 |
| Automatic lookup with better matching | 562 |
| Automatic lookup with better matching and two networks | 607 |

- Monte Carlo simulation of automatic lookup (200,000 input sets): median 405 per 1,000, 95% interval 255 to 592.
- Share of variance on the log scale: matching 26%, network 26%, identification 24%, completeness 19%, retrieval 4%.
- With moderate dependence between steps (correlation 0.4), base-case accessibility rises from 0.44 to 0.55.

![Modeled accessibility of a patient record](figures/Figure_7.png)

### Evidence from the 62 studies

| Theme | Studies |
|:--|--:|
| Crew to hospital | 40 |
| Hospital choice and early treatment | 8 |
| Records to crew | 7 |
| Outcomes back | 7 |

- No study of record access measured a treatment change or patient outcome.
- Of the 18 AI studies, 7 tested performance across time, sites, or countries and 2 were randomized trials. None showed better patient outcomes.

![Landscape of the 62 studies](figures/Figure_3.png)

## Contents

| Path | What it holds |
|:--|:--|
| `code/accessibility_model.py` | Accessibility model: scenarios, sensitivity analysis, simulation, dependence |
| `results/model_results.json` | Full model output |
| `results/model_results_summary.csv` | Main model results, rounded |
| `data/extraction_matrix_62_studies.csv` | Coding of the 62 evaluative studies |
| `data/ai_studies_by_testing_level.csv` | The 18 AI studies by highest level of testing |
| `data/engineering_prototypes.csv` | Maturity of engineering prototypes |
| `data/model_inputs.csv` | Model inputs with status and source |
| `data/search_terms.csv` | Literature search terms |
| `data/references.csv` | Cited sources with links |
| `figures/` | Figures 1 to 9 |
| `supplementary/` | Supplementary File 1, the workbook behind the CSV files |

## Reproduce the model

Tested with Python 3.13.

```bash
pip install -r requirements.txt
python code/accessibility_model.py
```

The script uses a fixed random seed (20261229) and rewrites `results/model_results.json`.

## Model

*P*<sub>effective</sub> = *P*<sub>I</sub> × *P*<sub>M</sub> × *P*<sub>N</sub> × *P*<sub>R</sub> × *P*<sub>C</sub>

The terms are the probabilities that the patient is identified (I), the right record is matched (M), the network session succeeds (N), the source system answers in time (R), and the relevant facts are present (C). The result is multiplied by *q*, the share of contacts in which a lookup is started.

## Limits

- Retrieval (0.95) is an assumed value. Identification and completeness use proxies from related measurements. `data/model_inputs.csv` labels every input.
- Of the 62 studies, 32 were read in full text and 30 only as abstracts or records. The `Text read` column shows which.
- The studies were coded in one pass without duplicate coding, and no formal quality score was given.
- The sample does not cover the whole field, and the framework in Figure 9 has not been tested.
