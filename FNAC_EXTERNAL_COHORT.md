# Independent-data discovery: multicenter FNAC v3

The June 19, 2026 release by Patil, Jain and Sethi provides a promising next
research direction: [Zenodo v3, DOI 10.5281/zenodo.20763900](https://doi.org/10.5281/zenodo.20763900),
licensed CC BY 4.0. The dataset collected at tertiary centers in India
contains 321 patients, 470 whole-slide images and 7,393 selected patches.
It differs from Wisconsin WDBC in acquisition, input modality and reference
labels. It cannot directly confirm current classifier performance.

The public 32 kB metadata archive was downloaded and its published MD5
matched. The SHA-256-pinned reader independently reconciled the 321 unique
anonymized patient identifiers and 470 unique slides: all slide-to-patient
links and slide counts matched, and category/site strings agreed after
whitespace and case normalization. There are 14 distinct raw patient
site strings, 13 after formatting normalization, and nine normalized strings
with both C2 and C5 represented. These are **not** independently certified
hospital identities; alias resolution needs review.

| Cytology reference category | Patients |
|---|---:|
| C1 insufficient | 4 |
| C2 benign | 194 |
| C3 atypical | 11 |
| C4 suspicious | 11 |
| C5 malignant | 101 |

Although 295 patients have C2/C5 categories, these are cytology reference
labels, not verified final histopathological outcomes. Patch selection is
expert-enriched and not exhaustive. The public metadata does not supply WDBC's
30 morphometric features. Do not relabel C3/C4 to force a binary outcome,
use diagnosis text/patch class counts as input features, or split slides/patches
from one patient across train and test.

## Next stage, not yet performed

1. Obtain governed pathology endpoint/reference standard and confirmation of
   site and patient independence. Keep patient metadata separate from models.
2. Freeze a reproducible nucleus segmentation and comparable morphometric
   measurement pipeline, validate measurement agreement and label semantics.
   Otherwise train a distinct cytology-image model and report it separately.
3. Freeze held-out sites, grouping and C1-C5 abstention policy before training;
   evaluate patient-level predictions, subgroup/site stability and uncertainty.
4. Use an untouched external test and have a qualified cytopathologist
   independently review the protocol. The 9.6 GB patch archive and ~950 GB
   full dataset were not downloaded; no external model was fitted or tested.

Aggregate-only evidence: [fnac_eligibility.json](evidence/fnac_eligibility.json).
Reproduce with the public metadata zip from the record:
`python -m experiments.fnac_discovery metadata.zip --output results/fnac_eligibility.json`.

The research-only scope is unchanged. Do not use the model for care decisions.
