# External stress test of the review assumptions

## Breast screening

The [Miyagi secondary analysis of Japan's J-START trial](https://pubmed.ncbi.nlm.nih.gov/34406400/) is independent of the Wisconsin, Erlangen and Norwegian examples in Phase 6. [Table 2 reproduced on slide 22](https://stg.echo.cancer.org/wp-content/uploads/2025/02/Addressing-Breast-Density-and-Risk-in-Primary-Care-ECHO-Session-4-2-18-25-Slides.pdf#page=22) gives 10 interval cancers among 5,593 dense-breast participants and 9 among 3,915 nondense participants in the control arm. The ultrasound adjunct arm had 3 among 5,797 and 2 among 3,908. Both strata contain events within each arm. The denominators are screened participants. They cannot be used as counts of negative examinations. No confidence scores were available from this table. Interval cancer can arise after screening, so the counts cannot identify retrospectively detectable errors. This is an aggregate occupancy check only.

## Geographic transfer of a fixed classifier

We used the [UCI Heart Disease collection](https://archive.ics.uci.edu/dataset/45/heart+disease) (Detrano and colleagues, [DOI](https://doi.org/10.24432/C52P4X), CC BY 4.0). Only processed files were read. The archive warns of corruption in the raw Cleveland file. The binary endpoint is recorded disease status above zero. Fit standardized logistic regression on the 303 Cleveland records with 139 events, using age, recorded sex and chest pain type (indicators for categories 2–4). The selected fields and outcome were complete. No threshold, coefficient or scaler was fit at the other sites. This tests the search framework across diagnoses. It does not externally validate a breast cancer classifier.

| External cohort | Events / records | Scores below .20 | Observed positives | Mean score | Observed fraction, exact 95% interval | Positive counts below 55 / age 55+ |
|---|---:|---:|---:|---:|---:|---:|
| Hungary |106/294|117|11|8.9%|9.4% (4.8–16.2%)|9 / 2|
| Switzerland |115/123|5|3|14.1%|60.0% (14.7–94.7%)|2 / 1|
| Long Beach VA |149/200|7|0|13.4%|0% (0–41.0%)|0 / 0|

The age denominators were 108/9, 4/1 and 5/2 respectively. Both populated error pools contradict confinement to one age group. No events at the VA tells us nothing about concentration. The <50 split also divides the errors at the first two sites. At <60, every Hungarian miss is younger, but that group contains 116 of 117 records. At a less restrictive .50 score cutoff, the under-55 and older counts are 21/8, 11/10 and 9/26, respectively. Confidence here is a model score with uncertain transportability. The intervals assume independent Bernoulli records conditional on selection and the fitted model. These legacy referral cohorts have sharply different disease frequencies. They neither estimate population screening risks nor guarantee independent patients within a site. The study was exploratory, without preregistration.

## Test of two deadlines

Within a pool of N low scores containing K recorded positives, define b and c as 10% and 20% of N rounded up. Goal A is finding one by b. Goal B is finding two by c. Use every K-subset as a possible placement, without assuming a cluster. A uniform permutation produces the same outcome law at every placement. Under a uniform placement any nonrepeating adaptive plan also samples without replacement, since untested labels remain exchangeable after conditioning on the history. This verifies the two hypotheses of the reduction in PRIORITY.md for this benchmark.

For Hungary at .20, (N,K,b,c)=(117,11,12,24). The probabilities for neither, A only, B only and both are (0.182007,0.111744,0.105148,0.601101). Failing both means no success in the first b and at most one in the first c. Equivalently, the complement of simultaneous success is no success in the first b OR exactly one success in the first c with that success in the first b. Thus the probability of both is

    1 − [C(N−b,K) + b C(N−c,K−1)] / C(N,K).

Two different information questions give different answers.

- To attain P(A) ≥ .95 and P(B) ≥ .90, the optimal tilted probabilities are (0.022614,0.077386,0.027386,0.872614). Cost is **0.307025 bits**. The solver checks a feasible primal and matching dual within tolerance.
- To attain P(A and B) ≥ .95, cost is **0.477503 bits** by binary divergence. This stronger constraint requires more information.

At the Swiss .20 threshold both budgets round to one, making B impossible. At the VA there are no positives to find. At .50 the uniform chance of both exceeds 95% in all three sites. Zero required information in this setting can simply reflect a very high fraction of positive cases among low scores.

Sorting the Hungarian low-score pool by descending score gave one hit in 12 and two in 24 with archive-order tie breaking. Across every tie resolution the first count ranges from one to two and the second stays at two. One successful ordering cannot verify a repeated probability guarantee. The other two .20 pools do not admit the target. Counts K were learned retrospectively. No signal was observed that realizes the oracle tilt, no review decisions were deployed, and no evidence of patient benefit follows. A prospective test would require an available secondary measurement, blinded follow-up, prespecified groups, independent episodes and enough events to estimate both deadlines jointly.

## US diagnostic mammography

The [Breast Cancer Surveillance Consortium diagnostic benchmarks, 2007–2013](https://www.bcsc-research.org/index.php/statistics/diagnostic-performance-benchmarks/diagnostic-mammography-sensitivity-specificity) provide directly tabulated false negatives, unlike the interval-only check. I transcribed true and false negatives, then took their sum as the review pool. These are final negative interpretations under the BCSC definitions, including category 3, with no continuous confidence score. The units are examinations. Every listed indication has false negatives. The overall column includes additional exams and is analyzed separately.

For a common illustrative workload of 100 and 200 reviews, the following calculations assume a random order without replacement. The last column gives the modeled minimum capacity for one signal to guarantee a first hit by 100 with probability ≥95% and a second by 200 with probability ≥90%, separately, against every placement of the tabulated number of false negatives.

| Indication | Negative exams | False negatives | Random chance of both | Minimum bits |
|---|---:|---:|---:|---:|
| Abnormal screen workup |107,035|526|20.46%|1.598|
| Short interval follow-up |48,768|338|32.76%|1.007|
| No lump or unknown |67,485|364|23.39%|1.428|
| Palpable lump |28,693|191|31.12%|1.070|
| All indications |350,889|1,926|23.97%|1.396|

For the last row, random ordering gives marginal probabilities 42.33% and 30.03%. The fitted oracle gives 95% and 90% with 87.45% overlap. This computation uses the overall K alone, discarding group counts as prior information. Even with true endpoint counts, the figures are mathematical stress tests. Detectability on immediate rereview, repetition of individuals, competing indications, delayed ascertainment and clinical utility cannot be inferred from a table.
