# When agreement hides errors
### An exploratory study of breast mass review queues • 22 December 2026

**Abstract.** Can feature distances recover malignant samples that three models confidently call benign? We compared six review rules on 569 Wisconsin aspirates and repeated the design after retraining on 831 complete German mammography records. When 7% were deferred, combining benign distance and model score left 7.90 versus 3.83 automatic misses in Wisconsin and 51.07 versus 45.90 in Germany compared with ranking negative calls by score. A class-distance ratio showed an advantage only in Wisconsin at the largest budget. These results describe retrospective selection, with no evidence of improved patient outcomes.

## 1. Why agreement can hide a mistake
For three malignancy scores let p be their mean and s their population standard deviation. Among malignant samples, a false negative has margin 0.5 − p > 0. We call p < 0.20 a low-score miss for description, without claiming calibration at the individual level.

**Bound.** The largest score is at most p + √2 s. If its deviation from p is d, the other deviations sum to −d. Their squared sum is at least d²/2 by Cauchy–Schwarz. Hence 3s² ≥ 3d²/2. Equality occurs when the two lower scores match. This elementary bound certifies agreement only. No correctness guarantee follows.

| Wisconsin row | Median score | Median margin | Median spread | Largest bound | Median two-sided review rank |
|---|---:|---:|---:|---:|---:|
|41|0.102|0.398|0.045|0.192*|127|
|136|0.100|0.400|0.070|0.241*|131|
|298|0.039|0.461|0.019|0.264*|414.5|

*Upper bounds rounded upward after computing each split separately. Smaller ranks enter review first. These rows were selected for persistent errors in the earlier study on the same splits. They are illustrations, never training targets. If B other scores lie closer to 0.5, a queue of B borderline cases necessarily excludes the example. Even the best two-sided rank of these three was 90.

## 2. Design and algorithm
We used all 30 nuclear measurements for the Wisconsin data (212 malignant). For Erlangen we excluded BI-RADS assessment, dropped 130 records missing any predictor, and used age, one-hot shape and margin, and ordinal density (403 malignant among 831). Exact predictor profiles formed 424 groups kept together in both German cross-validation levels. These groups do not identify patients. No compatible independent cytology cohort was verified. The German analysis tests the procedure after refitting in another modality.

Each of 30 seeds (0–29) generated five stratified outer folds. Each outer training set supplied four internal folds for sigmoid calibration of standardized logistic regression, five-neighbor and decision-tree models. Each classifier averages its four calibrated predictions. The mean of the three classifiers determines the call at 0.5. For each outer test point, b and m are Euclidean distances to its fifth closest benign and malignant training examples after scaling on outer training features. Morphology in Erlangen also includes age context.

**Proposed rule.** Among negative calls, add ascending midranks of p and b, then review largest sums first. This gives equal weight to proximity to the boundary and isolation from benign examples. Comparators use largest p below 0.5, largest s, largest b, and largest b/(m + 10⁻¹²) on negatives. The ratio is inspired by class-distance trust methods [3]. A two-sided comparator takes smallest absolute margin on either side. The choice of five neighbors and equal weights was exploratory. No search for optimal parameters was performed.

Pool held-out predictions within each repeat and select exactly 3.5%, 7% or 12% of the cohort rounded to the nearest record. A shared seeded tie-breaker resolves equal priorities. These batch rankings are retrospective. Estimates across folds may be on different scales. The unit reported is the mean count per repeat. Paired counts describe sensitivity to splitting. Repeats reuse observations and cannot support independent-sample tests.

## 3. Results
At 7% review (40 and 58 records), mean residual automatic errors were as follows. FN means malignant called benign and FP means benign called malignant. Referred cases have unknown outcomes.

| Rule | Wisconsin FN | Wisconsin FP | Erlangen FN | Erlangen FP |
|---|---:|---:|---:|---:|
|No review|14.50|2.70|70.00|97.80|
|Two-sided borderline|5.13|0.17|55.73|88.20|
|Negative score|3.83|2.70|45.90|97.80|
|Model spread|5.47|2.70|52.80|97.80|
|Benign distance|13.07|2.70|55.70|97.80|
|Distance ratio|4.87|2.70|47.93|97.80|
|Combined ranks|7.90|2.70|51.07|97.80|

Combined ranks left more misses than negative score in all 30 Wisconsin repeats and in 26 German repeats (two ties, two improvements). With common tie-breaking, negative-score review includes every negative selected by two-sided review, so its FN advantage over that comparator follows by construction. It cannot intercept any false alarms.

At 12%, the ratio left 1.90 versus 2.97 misses in Wisconsin (22 improvements, eight ties) and 36.73 versus 33.03 in Erlangen (two improvements, one tie, 27 worse). It selected rows 41, 136 and 298 in 24, 14 and two repeats respectively at 68 slots. At 40 slots it selected them in zero, one and zero repeats. At 7%, the ratio selected 0.67 low-score misses per Wisconsin repeat versus 0.07 by negative score, while leaving more total misses. Different objectives yield different rankings.

Mean misses by workload for the two closest competitors at 7%.

| Review share | WI score | WI ratio | DE score | DE ratio |
|---|---:|---:|---:|---:|
|3.5%|5.77|8.07|55.07|58.00|
|7%|3.83|4.87|45.90|47.93|
|12%|2.97|1.90|33.03|36.73|

WI denotes Wisconsin and DE denotes Erlangen. Score refers to negative-score review.

## 4. Interpretation
A locally typical-looking error can evade both distance and disagreement review. Small benign distance alone does not imply correct classification. The ratio signal depended on budget and cohort. Modality, sample mix, complete-case selection, discrete features and grouping all changed together. No one factor explains the reversal. The stronger benchmark for minimizing misses here was usually negative score, with the explicit cost of unattended false positives. No rule was tested with human readers.

Prior work covers asymmetric abstention [4] and classifier trust [3]. We claim no new theorem, clinical rule or priority. Prior case selection and comparison across several budgets invite optimism. Next, freeze the preprocessing, fitted models, queue size and ranking before a compatible independent cytology study. Measure reviewer outcomes, workload and both error types. Obtain clinical and governance review before any use with patient data.

## Sources
1. Wolberg et al. [Wisconsin Diagnostic Breast Cancer](https://doi.org/10.24432/C5DW2B), UCI, via scikit-learn.
2. Elter M. [Mammographic Mass](https://doi.org/10.24432/C53K6Z), UCI, 2007. masses.csv preserves the 961 source rows with normalized newlines. Both datasets are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
3. Jiang et al. [To Trust Or Not To Trust A Classifier](https://proceedings.neurips.cc/paper/2018/hash/7180cffd6a8e829dacfc2a31b3f72ece-Abstract.html), NeurIPS 2018.
4. Gandouz et al. [Machine learning with asymmetric abstention for biomedical decision-making](https://doi.org/10.1186/s12911-021-01655-y), 2021.

## Reproduction
From this directory, Python 3.12 with ../requirements.txt and pandas 2.2.3, run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiment.py then python summary.py. No network needed. splits.csv holds 1,080 cohort, seed, policy and budget combinations. traces.csv contains the three cases across 30 seeds and six rules. summary.csv reports means and paired counts relative to negative score. In splits.csv initial_deep and reviewed_deep refer to malignant examples below 0.20. Phase 2 used fixed counts of 39 and 69. Phase 3 uses fractions giving 40 and 68 Wisconsin slots.
