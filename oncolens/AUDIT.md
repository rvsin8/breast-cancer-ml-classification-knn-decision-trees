# When agreement hides errors in breast cytology
Exploratory reproducibility study and targeted priority review, 22 December 2026

**Poster question.** When several models repeatedly classify a malignant sample as benign, does reviewing borderline scores catch it?

## Evidence
Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python repeat.py` with the pinned dependencies. The script verifies the original eight at seed 42 and uses 30 other outer splits (seeds 0–29). Each split uses all 569 cases once for held-out scoring. The original three calibrated classifiers are supplemented by a radial SVM and 50 extremely randomized trees. All five use the same scaling and four-fold sigmoid calibration design. We vary outer splits only. No tuning. Row numbers start at one in scikit-learn. A score below 0.5 is called benign.

| Original row | Simultaneous misses by original three / 30 | By all five / 30 |
|---|---:|---:|
|41|30|30|
|74|28|28|
|136|30|30|
|206|18|7|
|256|21|20|
|264|12|10|
|298|30|30|
|515|13|5|

Across repeats the original three jointly missed 3–9 malignant samples per partition. Seventeen distinct malignant rows were jointly missed at least once across all 31 partitions. See [case counts](cases.csv). Three rows consistently escaped all five classifiers. Their median original three-model average scores were 10.2%, 10.0% and 3.9% for rows 41, 136 and 298. Scores summarize model outputs, not patient risks.

### What was different about the eight?
| Median of sample means | Original eight | Other 204 malignant | 357 benign |
|---|---:|---:|---:|
|Nuclear radius|13.88|17.505|12.2|
|Texture|18.605|21.52|17.39|
|Concavity|0.0610|0.1526|0.0371|
|Concave points|0.0380|0.0867|0.0234|

All four medians are closer to the benign group. The classifier used these features, so selecting errors can itself create this pattern. No slides, pathology reassessment or independent evidence establish why. Avoid claims about subtype, stage or label quality.

### Equal review workload
Rank all held-out scores pooled within each partition by distance to 0.5, either on both sides or only below 0.5. Break ties by row order. This retrospective batch exercise differs from the dashboard's fixed cutoff intervals. The average always uses the original three classifiers.

| Model | Review slots | Eligible scores | Median missed malignancies | Median false alarms |
|---|---:|---|---:|---:|
|Average|39|Both sides|5|0|
|Average|39|Below only|4|3|
|Average|69|Both sides|4|0|
|Average|69|Below only|3|3|
|Logistic|69|Both sides|4|0|
|Logistic|69|Below only|1|1|

[All budgets](budgets.csv) · [Review frequency for persistent cases](persistent.csv)

With 69 slots, two-sided average-score review selected none of the three persistent misses in any repeat. Below-only average-score review selected rows 41, 136 and 298 in 4, 5 and 0 repeats respectively. Below-only logistic review selected them in 29, 30 and 0. The ranking matters. At the same budget, prioritizing negative calls necessarily captures at least as many false negatives as two-sided ranking on the same scores because it includes the negative calls the latter selects. The empirical question is how much changes and which cases remain. False positives may remain unattended. Deferred outcomes are unknown.

## Prior work and priority
Targeted web search of indexed publications, repositories, abstracts and preprints. Search families included WDBC misclassified samples, instance hardness, classifier double faults, breast cancer reject option, asymmetric abstention, selective prediction, and original [UCI data](https://archive.ics.uci.edu/ml/machine-learning-databases/breast-cancer-wisconsin/wdbc.data) identifiers 855167, 868202 and 892189. Not a systematic review. Papers without row identifiers or with different sample ordering may be missed.

| Prior work | What it rules out as a new claim |
|---|---|
|[Wolberg et al., 1994](https://pubmed.ncbi.nlm.nih.gov/8168063/) and [computerized FNA follow-up](https://www.biz.uiowa.edu/faculty/nstreet/research/bj97.pdf)|Automating nuclear feature classification and investigating its errors. The follow-up discusses visual context in misclassified aspirates. It does not identify our three as those cases.|
|[Smith](https://scholarsarchive.byu.edu/etd/2012/)|Asking which examples multiple algorithms get wrong.|
|[Kuncheva and Whitaker, 2003](https://machine-learning.martinsewell.com/ensembles/KunchevaWhitaker2003.pdf)|Measuring shared failures among classifiers.|
|[Gandouz et al., 2021](https://doi.org/10.1186/s12911-021-01655-y)|Using asymmetric abstention on Wisconsin diagnostic data.|
|[When abstention helps](https://quantixmind.com/bio/lab/papers/p3/), online report, peer review unverified|Studying concentration of errors at fixed coverage across repeated partitions including breast mass tasks.|

**Verdict.** Suitable for a student methods poster. No verified first discovery. The specific contribution is an auditable connection between row-level persistence and review selection at equal workloads. The exact combination was not located. Different probability models, calibration choices or partitions may change the result.

**Limitations and next test.** Splits reuse the same cases. They are neither independent validation cohorts nor additional patients. This post hoc analysis cannot establish a clinical rule. Predefine the two rankings and review fraction, lock fitted models, and test on an independent compatible cohort. Measure both missed malignancies and false alarms among automatic decisions, malignant referrals, and actual reviewer accuracy separately. Ask a cytopathologist to review blinded matched slides if legally available. Clinical benefit remains untested.
