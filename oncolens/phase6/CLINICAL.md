# Do observed errors occupy a single group?

**Conclusion.** The one-active-group model fails for the reviewed clinical partitions. Some retrospective model errors are concentrated without being confined to one group. The multiple-group, arbitrary-count game is a better mathematical stress test. These analyses do not establish its inputs for clinical deployment.

## 1. Radiologists' retrospective classifications

I reanalyzed published aggregate counts, not original images. Unlike model predictions these include expert review of the prior screen. They do not establish negligence, that a finding was prospectively detectable, or whether a missed case was initially classified with high confidence.

**Norwegian screen-detected cancers.** [Prior mammogram review, table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7979605/). Among 1,225 women subsequently diagnosed with screen-detected cancer, 266 prior screens were classified as missed on informed review. The remaining records include both true and minimal-sign categories. Density was assessed on the diagnosis mammogram. It is not a prospectively validated routing feature.

| Density at diagnosis | Classified missed | Other | Missed share within reviewed cancers |
|---|---:|---:|---:|
| BI-RADS a or b |178|632|21.98%|
| BI-RADS c or d |88|327|21.20%|

Both groups contain misses. The largest contains 66.9% of the misses and 66.1% of the sample. Two-sided Fisher exact p=0.770. This does not show equivalent risks. The denominator excludes women without a subsequent cancer and cannot estimate the overall screening false-negative rate.

**Interval cancers.** [Norwegian review, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8043922/). Among 788 interval cancers, 224 were classified as missed. Restricting to known histologic grade leaves 772 cases with 217 misses. Grade 1, 2 and 3 account for 30/99, 109/362 and 78/311, respectively. Pearson chi-square 2.365, df=2, p=0.306. The seven missed cases of unknown grade were excluded here. Grade is observed after diagnosis. It cannot guide screening triage. These are separate strata within related Norwegian literature, not independent replications pooled for inference.

## 2. Recorded assessments in Erlangen

The [UCI Mammographic Mass dataset](https://doi.org/10.24432/C53K6Z) includes physician assessments and a malignancy label. Among 961 records, 14 had category 2 (one malignant) and 36 category 3 (six malignant). For an exploratory rule flagging categories 4 and 5, the lower-category pool therefore contains seven malignant records among 50. Values outside 1–5 or missing are excluded from this definition. Category 3 involves follow-up, so the seven are threshold discordances, not adjudicated missed diagnoses. See the [American Cancer Society category descriptions](https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/mammograms/understanding-your-mammogram-report.html).

Excluding missing shape gives five discordances across three of four shapes among 40 records. All five cases with recorded density shared one density code, but that code covered 32 of 42 records. The exact maximum-count tail was 0.237. Two of the seven lacked density. With the stricter category 2 definition only a single event remains, so single-group occupancy is automatic.

## 3. Out-of-fold model errors

We repeated the [Phase 3](../phase3/README.md) procedure on 569 Wisconsin aspirates and 831 complete Erlangen mammography records. The outcome is malignant among records scored below the cutoff. Scores below 0.20 are an exploratory low-score subset. There is no claim of case-level calibration.

Partitions use no labels. We standardized the full feature matrix for descriptive grouping, fit k-means with 3, 4 or 6 centers (20 starts, seed 42), and separately sorted eligible records by the first principal component into four nearly equal groups. PC1 signs are arbitrary. Rounding to ten decimals and fixed random tie-breaking can separate identical profiles. These retrospective partitions are not part of model training and were not preregistered. The balanced sensitivity check was added after seeing uneven k-means groups.

| Cohort | Score below | Median misses | Single occupied k-means group, k=4 | Single occupied PC1 quartile | Median maximum-count tail, quartiles |
|---|---:|---:|---:|---:|---:|
| Wisconsin |0.50|14.5|1/30|0/30|0.00067|
| Wisconsin |0.20|4|30/30|9/30|0.199|
| Erlangen |0.50|69.5|0/30|0/30|8.95 × 10⁻⁹|
| Erlangen |0.20|16.5|0/30|0/30|0.132|

**Group size matters.** For Wisconsin seed 0 at 0.20, four misses shared a k-means group containing 308 of 330 eligible records. Only two of four clusters had eligible cases. Balancing by PC1 split the four misses 0,0,3,1. For Erlangen at 0.50, the four balanced groups contained 37,16,10,4 misses among 99,98,99,98 eligible records. Uneven error concentration can coexist with failures in every group.

**Null calculation.** Fix group sizes nᵢ, total errors K and observed largest group error count a. Under uniform K-subset allocation, the probability the maximum is at least a is one minus the coefficient of z^K in the product of the polynomials Σ_{j<a} C(nᵢ,j) z^j divided by C(N,K). Results are exact in integer arithmetic before decimal conversion. The null randomizes individual records, not patients or sites, and is a descriptive reference. The test is one-sided for an unusually large maximum. It does not test uniformity within the active group. Repeated splits reuse cases, so median tails are not combined p-values. Selection, multiple groupings, feature-dependent scores, tied profiles and the lack of independent replication preclude confirmatory claims.

**Decision.** Do not assume a first positive rules out every other group. Evaluate a multi-group policy using prespecified observable strata on new data with original confidence, prior imaging and blinded outcome review. No patient-level review policy was validated here.
