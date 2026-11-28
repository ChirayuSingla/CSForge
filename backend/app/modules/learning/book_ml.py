"""Authored machine-learning chapters with bounded numerical exercises."""

from . import models_ml as m
from .chapter import Model, chapter

FOUNDATIONS = [
    {"title": "Stanford CS229: course notes", "url": "https://cs229.stanford.edu/materials.html-withcomments"}
]
PITFALLS = [
    {
        "title": "scikit-learn: common pitfalls and leakage",
        "url": "https://scikit-learn.org/stable/common_pitfalls.html",
    }
]
INSPECTION = [
    {
        "title": "scikit-learn: permutation feature importance",
        "url": "https://scikit-learn.org/stable/modules/permutation_importance.html",
    }
]
QUANTIZATION = [
    {"title": "PyTorch: quantization in practice", "url": "https://pytorch.org/blog/quantization-in-practice/"}
]


def spec(fn, contract, cases, steps, time, space, size, derivation):
    return Model(
        fn,
        contract,
        cases,
        steps,
        time,
        space,
        size,
        derivation,
        "The stated bounds describe this complete reference procedure, including its materialized result. Valid inputs of the same dimensions traverse the stated loops; numerical values affect results and selected error branches, not a claim about a production training system.",
        "Inputs contain finite numbers within the explicit bounds. Floating arithmetic has fixed machine precision and math.fsum reduces selected summation errors; this is not exact real arithmetic. No external dataset, service, accelerator or third-party ML package is used.",
        example_checker="json",
    )


def lessons():
    out = []

    def add(topic, title, tier, sections, model, core, error, refs=None):
        out.append(chapter(topic, title, tier, sections, model, refs or FOUNDATIONS, core, error))

    add(
        "ml-linear-algebra-for-ml",
        "Vectors, linear maps and orthogonal projection",
        "beginner",
        [
            "A feature vector is an ordered collection of measurements. A matrix represents a linear map once input and output coordinate systems are fixed. Multiplying an r-by-d matrix by a length-d column vector produces r outputs, each a weighted sum of the input coordinates. The dot product of two equal-length vectors is a scalar, not another feature vector.",
            "Linear algebra packages repeated scalar equations into operations whose dimensions expose mistakes. A linear prediction uses one dot product; a batch of predictions uses a matrix product. Distances, covariance, least squares and neural-network layers build on these operations. Coordinate order matters: exchanging age and income without exchanging their weights defines a different model even though all array lengths still match.",
            "For vectors v and a, the projection of v onto a nonzero axis a is a times (v dot a)/(a dot a). This follows by minimizing the squared distance between v and a scalar multiple of a: differentiating gives a dot v minus that scalar times a dot a equal to zero. The executable implementation computes the map, dot product and projection separately.",
            "Projection isolates the component aligned with one direction and leaves an orthogonal residual. For v=(3,4) and a=(1,0), the projection is (3,0), while the residual (0,4) has zero dot product with a. This geometric operation does not by itself fit a model or select a useful feature; the chosen axis carries the modeling assumption.",
            "Dense matrix multiplication is straightforward and benefits from optimized numerical libraries at scale. Sparse representations can avoid multiplying many explicit zeros but require indexing overhead. A mathematically valid inverse may still be numerically unstable; solving a linear system with a suitable factorization is usually preferable to explicitly computing an inverse for a prediction task.",
            "An elementwise product preserves coordinate positions and differs from a dot product that sums them. Nonlinear features can be constructed before a linear map, while an affine map adds a bias after multiplication. Orthogonal projection onto a multi-dimensional subspace requires a basis or factorization; repeatedly projecting onto arbitrary nonorthogonal axes is not generally the same operation.",
            "Check every matrix row length before multiplying, and reject a zero projection axis because its denominator vanishes. A common error divides by the norm rather than the squared norm, which fails when the axis is not unit length. Another silently truncates mismatched vectors through zip; dimensional validation must happen before paired iteration.",
            "Embedding similarity, sensor transformations and linear regression all depend on dot products with explicit units and dimensions. Scaling a feature changes its geometric contribution unless weights or preprocessing compensate. Inspect coordinate meaning before interpreting a large dot product as semantic similarity, especially when vectors have very different lengths or norms.",
            "Write the dimensions beside every intermediate expression, derive the projection coefficient, and verify that its residual is orthogonal to the axis. Explain why scaling the axis by a nonzero factor leaves the projected vector unchanged. For an r-by-d dense map, count r dot products of d terms rather than calling every matrix operation constant time.",
        ],
        spec(
            m.linear_transform,
            "Read JSON matrix (r rows of d finite numbers), vector (d numbers), and axis (d numbers, nonzero squared norm). Bounds: 1<=r,d<=100 and absolute values<=1000. Return transformed=matrix*vector, dot=vector dot axis, and the orthogonal projection vector onto axis. Incompatible dimensions and a zero axis return the documented error object.",
            [
                (
                    {"matrix": [[1, 2], [0, 1]], "vector": [3, 4], "axis": [1, 0]},
                    {"transformed": [11, 4], "dot": 3, "projection": [3, 0]},
                ),
                (
                    {"matrix": [[1, 0], [0, 1]], "vector": [1, -1], "axis": [1, 1]},
                    {"transformed": [1, -1], "dot": 0, "projection": [0, 0]},
                ),
                (
                    {"matrix": [[2, -1, 0]], "vector": [1, 2, 3], "axis": [0, 0, 1]},
                    {"transformed": [0], "dot": 3, "projection": [0, 0, 3]},
                ),
                ({"matrix": [[1]], "vector": [2], "axis": [0]}, {"error": "projection axis must be nonzero"}),
            ],
            [
                [
                    "Multiply the first row: 1*3+2*4=11; the second produces 4.",
                    "The axis dot product is 3 and its squared norm is 1.",
                    "Multiply (1,0) by coefficient 3 to obtain projection (3,0).",
                ],
                [
                    "The identity map preserves (1,-1).",
                    "The dot product with (1,1) is 1-1=0.",
                    "A zero projection coefficient produces (0,0), leaving the entire vector orthogonal to the axis.",
                ],
            ],
            "O(rd+d) dense arithmetic work",
            "O(r+d) returned coordinates and bounded summation state",
            "r is the matrix row count and d is its column count and vector dimension.",
            [
                "Row validation and the dense map each inspect rd entries.",
                "Three vector passes compute the dot products and d projection coordinates.",
                "The output stores r transformed coordinates and d projected coordinates, giving O(r+d) storage.",
            ],
        ),
        "A matrix maps coordinates through row dot products; projection minimizes distance to a specified nonzero axis.",
        "Projection onto an arbitrary axis divides the dot product only by the axis norm, regardless of its length.",
    )
    add(
        "ml-probability-and-statistics",
        "Discrete distributions, expectation and log likelihood",
        "beginner",
        [
            "A discrete probability distribution assigns nonnegative probabilities to mutually exclusive outcomes whose total is one. Unnormalized weights can define such a distribution by division by their positive sum. Expectation is a probability-weighted average of outcome values. It need not equal any possible observed value, just as the mean of a binary outcome can lie strictly between zero and one.",
            "Probability distinguishes uncertainty about observations from the numerical value of an observation. Statistical learning uses a distributional model to relate parameters, data and predictions. Without a sampling assumption, a training average does not establish how a model will behave on future examples; the source population, measurement process and possible dependence between observations all matter.",
            "For weights w_i and total W, define p_i=w_i/W and E[X]=sum(v_i*p_i). Under an independent identically distributed categorical observation model, the likelihood of an index sequence is the product of its selected probabilities. Taking logs turns that product into a sum. A selected zero probability gives likelihood zero and log likelihood negative infinity; this JSON exercise represents that undefined finite result as null.",
            "Use an empirical distribution to summarize frequencies and a model distribution to express a hypothesis. With values zero and one and weights one and three, probabilities are one quarter and three quarters, so expectation is three quarters. Observing categories one then zero has likelihood 3/16 and log likelihood about -1.674, rather than the expectation of the category values.",
            "Log likelihood avoids the rapid underflow of long products, but does not solve bad modeling assumptions. Increasing sample count generally changes the total log likelihood, so compare competing models on the same observations or use an explicitly normalized metric. A probability of zero is stronger than a small probability and can rule out a whole observed sequence.",
            "Bayesian inference combines a likelihood with a prior to obtain a posterior; maximum likelihood selects parameters that maximize the likelihood. Neither turns the likelihood into the probability of the parameter without additional definitions. For dependent observations, replace the independent product by an appropriate joint or conditional factorization instead of multiplying unconditional marginals.",
            "Do not normalize negative weights or an all-zero weight list. Distinguish category index from numeric category value, and keep the value and weight arrays aligned. Returning a large finite negative number for an impossible event hides the exact zero assumption; use the specified null marker here and document what downstream code should do with it.",
            "Categorical language models, class priors and reliability estimates all use normalized counts, expectations or log scores. Smoothing can allocate positive probability to unseen categories, but its strength is a modeling choice. When reporting an empirical rate, also retain the observation count: a rate based on two events has different uncertainty from the same rate based on two million.",
            "Derive the normalization and expectation by hand, then calculate a sequence probability and its logarithm. Explain why an empty observation sequence has likelihood one and log likelihood zero. Discuss how dependence, selection bias and zero-probability assignments affect inference before choosing a fitting objective.",
        ],
        spec(
            m.discrete_statistics,
            "Read JSON values and weights (equal length k, 1..100); finite absolute values<=1000, weights>=0 and positive total. observations contains 0..1000 valid category indices, with independent categorical sampling assumed. Return normalized probabilities, expectation, and natural-log likelihood of observations; return null log_likelihood if an observed category has zero probability. Empty observations return log_likelihood 0.",
            [
                (
                    {"values": [0, 1], "weights": [1, 3], "observations": [1, 0]},
                    {"probabilities": [0.25, 0.75], "expectation": 0.75, "log_likelihood": -1.6739764335716716},
                ),
                (
                    {"values": [-1, 1], "weights": [1, 1], "observations": []},
                    {"probabilities": [0.5, 0.5], "expectation": 0, "log_likelihood": 0},
                ),
                (
                    {"values": [2, 5], "weights": [0, 2], "observations": [0]},
                    {"probabilities": [0, 1], "expectation": 5, "log_likelihood": None},
                ),
            ],
            [
                [
                    "Normalize total weight four into probabilities 0.25 and 0.75.",
                    "The weighted mean is 0*0.25+1*0.75=0.75.",
                    "Add log(0.75) and log(0.25), equivalent to log(3/16).",
                ],
                [
                    "Equal weights give each category probability one half.",
                    "The expectation is (-1)/2+1/2=0.",
                    "No observations contribute any log terms, so their sum is zero.",
                ],
            ],
            "O(k+n) normalization and observation work",
            "O(k) normalized probability output",
            "k is the number of categories and n is the number of observed category indices.",
            [
                "Weight checks, normalization and expectation scan k categories a bounded number of times.",
                "Checking zero probabilities and accumulating log terms scans at most n indices each.",
                "The retained probability list has k entries; the observation generator does not store n extra log terms.",
            ],
        ),
        "Expectation averages values under a distribution, while likelihood scores observed data under the assumed model.",
        "A likelihood is automatically the posterior probability that a chosen parameter is correct.",
    )
    add(
        "ml-ml-data-preparation",
        "Training-only imputation and standardization",
        "beginner",
        [
            "Data preparation converts measured records into a consistent representation for fitting and inference. A fitted transformation has learned state, such as an imputation mean or scaling factor. That state belongs to the training procedure. Test records are transformed with the stored training statistics; their values do not help estimate those statistics in an honest held-out evaluation.",
            "Missing values and incompatible scales can make a numerical model unusable or hard to optimize. Filling a missing measurement with a training mean provides a simple complete matrix, while scaling centers columns and controls their numerical spread. These operations do not recover the unobserved truth, and missingness itself may carry information that deserves an explicit indicator or a different model.",
            "For each column, average its observed training entries, then replace missing training values with that mean. Compute the population standard deviation of this imputed training column using divisor n. Replace a zero scale with one. Transform any row using (imputed_value-mean)/scale, where missing values use the stored mean. An entirely missing training column is rejected because this procedure has no estimate for it.",
            "Split records before fitting preprocessing. In cross-validation, refit the imputer and scaler within each training fold and apply them to that fold’s validation records. A temporal dataset may require a chronological split so that future measurements do not define past features. Grouped entities may require group-aware splits to avoid learning the same person or device on both sides.",
            "Mean imputation and standardization are cheap and interpretable, but can distort covariance and understate uncertainty about missing measurements. Outliers can dominate the mean and variance. The constant-column fallback keeps arithmetic defined; it does not make a constant feature informative. Scaling a test outlier can produce a value well outside the training range, which is valid and worth monitoring.",
            "Median imputation is more resistant to outliers, and categorical features need an explicit encoding policy. Robust scaling uses quantities such as medians and interquartile ranges. Tree models often need less feature scaling than distance-based or gradient-based methods, but still require consistent missing-value semantics and an inference-time representation compatible with training.",
            "Fitting on all rows before splitting leaks test-distribution information into training. Independently standardizing each test batch changes the model’s coordinate system from request to request. Do not quietly discard an all-missing training column at serving time while retaining its trained coefficient; persist feature order and every transformation decision with the model artifact.",
            "A production feature pipeline needs schema checks, fitted state, versioning and the same transformation logic in training and serving. Record which raw fields were available at prediction time. A future outcome accidentally included as a feature can create perfect validation results and unusable live predictions even when the scaler itself is implemented correctly.",
            "Trace fitting and transformation as separate phases. Calculate a missing-value mean, its imputed-column variance, and one held-out transformed row by hand. Explain why a test value must not alter those stored statistics and why cross-validation must repeat the fitting phase independently inside each fold.",
        ],
        spec(
            m.training_scaler,
            "Read JSON train (1..100 rows) and test (0..100 rows), each row containing d=1..30 aligned finite numbers or null, absolute values<=1000. Fit observed-column means using train only; reject a column with no observed training values. Impute with these means; compute population standard deviations on imputed train and replace zero scales by 1. Return means, scales and transformed train/test matrices.",
            [
                (
                    {"train": [[1, None], [3, 4]], "test": [[5, 6], [None, None]]},
                    {"means": [2, 4], "scales": [1, 1], "train": [[-1, 0], [1, 0]], "test": [[3, 2], [0, 0]]},
                ),
                (
                    {"train": [[2], [2]], "test": [[3]]},
                    {"means": [2], "scales": [1], "train": [[0], [0]], "test": [[1]]},
                ),
                ({"train": [[None]], "test": [[1]]}, {"error": "training column has no observed values"}),
            ],
            [
                [
                    "Observed training means are (2,4); the missing second coordinate becomes four.",
                    "Both population scales are one after the constant-column fallback.",
                    "Transform (5,6) to (3,2) and the fully missing test row to (0,0).",
                ],
                [
                    "Both training values equal two, so the learned mean is two.",
                    "Their variance is zero; the specified fallback scale is one.",
                    "The held-out value three transforms to one without changing the training mean.",
                ],
            ],
            "O((n+q)d) fitting and transformation",
            "O((n+q)d) imputed training state and returned matrices",
            "n and q are training and test row counts; d is the common feature count.",
            [
                "Training mean and variance calculations visit each of nd coordinates a bounded number of times.",
                "Training and test transformation visit (n+q)d coordinates.",
                "The implementation materializes the imputed train matrix and both transformed outputs, so storage depends on row counts as well as d.",
            ],
        ),
        "Fit preprocessing state on training records and reuse that state unchanged for held-out transformation.",
        "Each test batch should fit new means and scales so that it always has zero mean.",
        PITFALLS,
    )
    add(
        "ml-supervised-learning",
        "Least-squares regression with an intercept",
        "intermediate",
        [
            "Supervised learning uses labeled examples to fit a mapping from features to targets. Regression predicts a numerical target and classification predicts a category or its probability. For one-feature linear regression, the hypothesis is y_hat=b+w*x. Choosing w and b by least squares minimizes the sum of squared residuals on the supplied training pairs.",
            "An explicit objective turns fitting into a reproducible numerical problem instead of a visual guess about a line. Squared error penalizes large residuals strongly and leads to a convenient differentiable objective. A low training objective only describes fit to the observed pairs; generalization requires a suitable evaluation split and a plausible relationship between training and future data.",
            "Differentiating with respect to b gives b=mean(y)-w*mean(x). Substitute this into the weight derivative to obtain w=sum((x-mean(x))*(y-mean(y)))/sum((x-mean(x))^2). These are centered cross-products, not an average of per-row y/x ratios. If all x values are equal, the denominator is zero and this exercise rejects the non-identifiable slope.",
            "For pairs (0,1),(1,3),(2,5), the means are one and three. The centered numerator is four and denominator two, yielding weight two and intercept one. Predicting at x=3 gives seven. This exact fit does not establish that extrapolation to x=1000 is reliable; the data-generating relationship may stop being linear outside the observed range.",
            "A line is interpretable and inexpensive to fit, but cannot express arbitrary curvature or interactions without additional features. Squared loss is sensitive to outliers and measurement units. Coefficient interpretation is conditional on the feature representation and sampling process; a positive association does not prove that changing the feature causes the target to increase.",
            "Polynomial features can express curvature while remaining linear in coefficients. Robust losses reduce the influence of selected large residuals; regularization can stabilize a model with many correlated features. Logistic regression uses a probability link and a different likelihood objective for binary labels. Decision trees partition feature space rather than fitting one global linear relation.",
            "Do not omit the intercept formula or assume the line must pass through the origin. Never evaluate only on the fitting points and call the resulting residual a deployment estimate. Avoid dividing individual targets by features, which fails at zero and solves a different problem. Use a factorization-based solver for general multi-feature regression rather than extending this scalar formula by guesswork.",
            "Calibration curves, demand estimates and sensor baselines often start with a simple regression benchmark. Residual plots can expose curvature, changing variance or data-entry errors. Compare a learned predictor against a simple training-mean baseline using the same held-out metric before deciding that its added complexity provides practical value.",
            "Derive the normal equations for the scalar line, calculate centered sums and explain the constant-feature failure. Distinguish objective value, evaluation metric and causal effect. Then describe how multiple features change the algebra and why a stable numerical least-squares solver matters when columns are highly dependent.",
        ],
        spec(
            m.fit_linear,
            "Read JSON points (2..1000 [x,y] training pairs, finite absolute values<=1000) and queries (0..1000 finite x values). Fit a scalar least-squares line with an intercept using centered sums; return slope, intercept and query predictions. At least two distinct training x values are required; constant x returns error 'x values must have positive variance'. No train/test score is inferred from predictions alone.",
            [
                (
                    {"points": [[0, 1], [1, 3], [2, 5]], "queries": [-1, 3]},
                    {"slope": 2, "intercept": 1, "predictions": [-1, 7]},
                ),
                ({"points": [[1, 2], [2, 2]], "queries": [0, 4]}, {"slope": 0, "intercept": 2, "predictions": [2, 2]}),
                ({"points": [[1, 2], [1, 4]], "queries": [1]}, {"error": "x values must have positive variance"}),
            ],
            [
                [
                    "The feature and target means are one and three.",
                    "Centered cross-product four divided by centered square sum two gives slope two.",
                    "The intercept is 3-2*1=1; evaluate -1 and 3 to get -1 and 7.",
                ],
                [
                    "The target mean is two and every centered target is zero.",
                    "The numerator is zero while feature variance is positive, so slope is zero.",
                    "The intercept and every query prediction equal two.",
                ],
            ],
            "O(n+q) fitting and prediction",
            "O(q) returned predictions with constant scalar fitting state",
            "n is the training pair count and q is the number of scalar prediction queries.",
            [
                "A bounded number of scans computes the two means, denominator and numerator.",
                "Each of q queries requires one multiplication and one addition.",
                "No n-by-n matrix is stored; the returned prediction list accounts for O(q) output storage.",
            ],
        ),
        "Least squares chooses line parameters that minimize squared training residuals under the stated hypothesis.",
        "A perfect training fit proves both causal influence and reliable extrapolation to every future input.",
    )
    add(
        "ml-model-evaluation",
        "Binary decisions, confusion counts and probability error",
        "intermediate",
        [
            "Evaluation measures a predictor against a stated task and data sample. For binary targets, a score can be thresholded into a positive or negative decision. True positives, true negatives, false positives and false negatives count the four relationships between prediction and truth. A probability score and its thresholded decision contain different information and should not be assessed interchangeably.",
            "Accuracy alone can hide important failure patterns, especially when one class is rare or error costs differ. Precision asks which fraction of predicted positives are truly positive; recall asks which fraction of actual positives were detected. A system that predicts the majority class for every record may achieve high accuracy while missing every event the application was built to find.",
            "This exercise predicts positive when score>=threshold, then computes confusion counts. Precision is TP/(TP+FP), recall TP/(TP+FN), and F1 is their harmonic mean when its denominator is nonzero. Undefined precision or recall is assigned zero by the explicit exercise convention. Brier error averages (score-target)^2 and evaluates probability error before thresholding.",
            "With labels (1,0,1,0), scores (0.9,0.7,0.4,0.1) and threshold 0.5, every confusion category has one record. Accuracy, precision, recall and F1 are each 0.5; Brier error is (0.01+0.49+0.36+0.01)/4=0.2175. Moving the threshold changes confusion counts while leaving the original scores and their Brier error unchanged.",
            "Metrics encode different priorities and can disagree. F1 emphasizes positive-class precision and recall but omits true-negative count from its formula. A Brier average combines aspects of probability quality and the evaluated distribution; it is not a standalone proof of calibration. Metrics based on small samples can vary greatly, so uncertainty and subgroup behavior deserve separate analysis.",
            "A precision-recall curve varies a decision threshold, while ROC describes true-positive and false-positive rates. Cross-validation estimates variability across held-out partitions when those partitions reflect the task. Calibration analysis groups or models predicted probabilities against observed frequencies. Select the metric and thresholding policy using validation data, then reserve an independent final test for the agreed evaluation.",
            "Do not use test labels repeatedly to tune the threshold and still describe that same test as untouched. Report the zero-division convention when there are no predicted or actual positives. Be explicit about equality at the threshold. Scores outside the probability interval are invalid inputs for this exercise even though threshold comparison alone would still produce a class.",
            "Fraud screening, fault detection and document routing have different error costs and class distributions. Report counts alongside rates so another reader can see sample sizes. A shift in class prevalence can change precision even when conditional error rates stay similar, so a historical aggregate score is not a permanent deployment guarantee.",
            "Construct the confusion table manually, derive every denominator and separate decision metrics from probability metrics. Explain why increasing a threshold can improve precision yet reduce recall, without promising monotonic precision on every finite sample. Describe which dataset selected the threshold and which dataset provided the final evaluation.",
        ],
        spec(
            m.binary_metrics,
            "Read JSON truth (n binary 0/1 labels), scores (n finite probabilities in [0,1]) and optional threshold (default 0.5, in [0,1]), 1<=n<=10000. Positive means score>=threshold. Return tp,tn,fp,fn,accuracy,precision,recall,f1,brier. Use zero precision/recall/F1 when their denominators vanish. Brier uses the original probabilities, not thresholded labels.",
            [
                (
                    {"truth": [1, 0, 1, 0], "scores": [0.9, 0.7, 0.4, 0.1]},
                    {
                        "tp": 1,
                        "tn": 1,
                        "fp": 1,
                        "fn": 1,
                        "accuracy": 0.5,
                        "precision": 0.5,
                        "recall": 0.5,
                        "f1": 0.5,
                        "brier": 0.2175,
                    },
                ),
                (
                    {"truth": [0, 0], "scores": [0.1, 0.2]},
                    {
                        "tp": 0,
                        "tn": 2,
                        "fp": 0,
                        "fn": 0,
                        "accuracy": 1,
                        "precision": 0,
                        "recall": 0,
                        "f1": 0,
                        "brier": 0.025,
                    },
                ),
                (
                    {"truth": [1, 0], "scores": [0.8, 0.8], "threshold": 0.8},
                    {
                        "tp": 1,
                        "tn": 0,
                        "fp": 1,
                        "fn": 0,
                        "accuracy": 0.5,
                        "precision": 0.5,
                        "recall": 1,
                        "f1": 2 / 3,
                        "brier": 0.34,
                    },
                ),
            ],
            [
                [
                    "Threshold scores at 0.5 to obtain (1,1,0,0).",
                    "Count one TP, one TN, one FP and one FN; each decision metric is one half.",
                    "Square the four probability residuals and average them to get 0.2175.",
                ],
                [
                    "Both scores lie below the default threshold and both targets are zero.",
                    "There are two TNs, so accuracy is one; undefined positive-class rates use the declared zero convention.",
                    "Brier error is (0.01+0.04)/2=0.025, even though both classifications are correct.",
                ],
            ],
            "O(n) fixed-count metric scans",
            "O(n) materialized predicted-label list",
            "n is the number of aligned binary labels and probability scores.",
            [
                "Thresholding creates n labels and four count passes inspect a constant multiple of n pairs.",
                "Brier error adds one squared residual per example.",
                "This reference retains the predicted-label list; a streaming alternative could reduce auxiliary state without changing the formulas.",
            ],
        ),
        "Decision metrics depend on a threshold, while Brier error evaluates the original probability predictions.",
        "Two classifiers with identical thresholded labels necessarily have identical probability error.",
    )
    add(
        "ml-unsupervised-learning",
        "A deterministic K-means assignment and update",
        "intermediate",
        [
            "Unsupervised learning looks for structure in unlabeled measurements using a specified objective. K-means describes n points by k centers and minimizes the sum of squared distances from each point to its assigned center. The cluster labels are internal identifiers, not discovered ground-truth classes or semantic names supplied by the data.",
            "Grouping similar vectors can summarize a dataset, initialize a model or suggest records for inspection. The objective makes similarity precise: this version uses Euclidean distance in the provided coordinates. Feature scaling therefore affects the result. Two features measured in radically different units can make one dominate squared distance without reflecting the application’s notion of similarity.",
            "One Lloyd iteration has two phases. Assign every point to its nearest old center, breaking equal distances by the smaller center index. Then replace each nonempty center by the coordinate-wise mean of its assigned points. Retain the old center for an empty group in this exercise. All assignments must use the same old centers before any center is updated.",
            "With points (0,0),(2,0),(8,0) and centers (0,0),(10,0), the first two points choose center zero and the third chooses center one. Their updated centers are (1,0) and (8,0). This is one iteration; it does not claim the final clustering for an arbitrary dataset. Full fitting repeats assignment and update until a declared stopping rule is met.",
            "K-means is simple and often fast, but local solutions depend on initialization and k. Spherical squared-distance groups do not capture every shape or density. Outliers can move means substantially. The empty-cluster rule is an algorithm choice that affects behavior; other implementations may reinitialize an empty center instead of retaining it.",
            "Hierarchical clustering represents nested merges or splits rather than fixing only one partition. Density-based methods can represent irregular groups and noise using different assumptions. Principal component analysis finds directions of variation and reduces dimension, whereas clustering assigns groups. Neither a visually appealing projection nor a low K-means objective automatically establishes useful downstream categories.",
            "Updating a center immediately after assigning each point changes this batch algorithm into a different procedure. Comparing only one coordinate silently breaks multi-dimensional distance. Do not let tie behavior depend on unordered iteration. Validate that all points and centers have the same dimension before applying distance arithmetic; this exercise assumes that stated contract.",
            "Vector quantization, customer exploration and feature-space diagnostics can use clustering as an exploratory tool. Inspect representative points and group sizes, and evaluate stability across initializations. A cluster correlated with a protected or operational attribute needs careful interpretation; the objective itself only measures squared coordinate distances and makes no explanation of causation.",
            "Perform one full assignment phase and one update phase on a small two-dimensional set. Explain why a mean minimizes within-group squared error when assignments are fixed, and why alternating these steps can still reach a local optimum. Identify the tie and empty-group policies and derive the n*k*d distance work.",
        ],
        spec(
            m.kmeans_step,
            "Read JSON points (n=1..300 vectors) and centers (k=1..30 vectors), all with common dimension d=1..20 and finite absolute coordinates<=1000. Perform one Euclidean squared-distance assignment using old centers; ties choose smallest center index. Recompute nonempty centers by coordinate means; preserve empty centers. Return labels in input order and updated centers in center order. Do not iterate to convergence.",
            [
                (
                    {"points": [[0, 0], [2, 0], [8, 0]], "centers": [[0, 0], [10, 0]]},
                    {"labels": [0, 0, 1], "centers": [[1, 0], [8, 0]]},
                ),
                ({"points": [[1], [1]], "centers": [[0], [2], [5]]}, {"labels": [0, 0], "centers": [[1], [2], [5]]}),
                ({"points": [[-2], [0], [4]], "centers": [[-1], [3]]}, {"labels": [0, 0, 1], "centers": [[-1], [4]]}),
            ],
            [
                [
                    "Compare each point with both original centers using squared distances.",
                    "Assignments are (0,0,1); no center changes during assignment.",
                    "Average each group to obtain centers (1,0) and (8,0).",
                ],
                [
                    "Every point at one is equally distant from centers zero and two.",
                    "The smaller center index wins both ties, producing labels (0,0).",
                    "Center zero becomes one; the two empty centers retain their original values.",
                ],
            ],
            "O(nkd+nd+kd) for one batch iteration",
            "O(n+kd) assignment, grouping references and updated centers",
            "n points are assigned to k centers in d common coordinates.",
            [
                "Each of n points compares k centers and sums d squared coordinate differences.",
                "Across nonempty groups, recomputing means visits nd coordinates in total.",
                "Labels and grouped references store O(n) entries; updated or preserved centers store kd coordinates.",
            ],
        ),
        "A batch K-means step assigns against old centers before recomputing group means.",
        "One K-means iteration guarantees globally optimal semantic classes for every dataset.",
    )
    add(
        "overfitting",
        "Regularization through scalar ridge regression",
        "intermediate",
        [
            "Overfitting occurs when a fitted procedure captures details of the training sample that do not support equally good performance on the target population. Regularization adds a preference or constraint to fitting. Ridge regression penalizes squared coefficient magnitude. This exercise isolates one coefficient without an intercept so that the effect of the penalty can be derived exactly.",
            "Training loss usually falls as a model becomes more flexible, but held-out error can rise when that flexibility fits sampling noise. A regularizer limits selected solutions even when they improve training fit. It does not substitute for a valid split or prevent information leakage. A model trained with future target information can still be badly evaluated even if its coefficients are small.",
            "For predictions w*x, minimize J(w)=sum((w*x_i-y_i)^2)+lambda*w^2 with lambda>=0. Set its derivative to zero: w*(sum(x_i^2)+lambda)=sum(x_i*y_i). The reference therefore divides the cross-product sum by the squared-feature sum plus lambda. If both denominator terms vanish, it selects weight zero under the declared convention.",
            "For pairs (1,2),(2,4), the unpenalized coefficient is two. Adding lambda=5 changes the denominator from five to ten and yields coefficient one. Its residual sum is five and penalty is five, so objective is ten. This objective combines fit and penalty; compare prediction quality using the same held-out metric rather than equating different lambda objectives.",
            "The penalty can reduce variance but introduces bias toward smaller coefficients. Its numerical effect depends on feature scale and on whether loss uses a sum or an average. A larger training dataset changes a sum-loss objective’s balance unless the penalty convention is adjusted. Coefficient shrinkage does not imply every prediction is improved or every error decreases.",
            "Lasso penalizes absolute coefficient size and can set selected coefficients exactly to zero. Early stopping limits optimization iterations, and a simpler feature set limits expressiveness structurally. These choices impose different preferences. In a multi-feature model, ridge can stabilize correlated directions without removing all uncertainty or making coefficients causal explanations.",
            "Do not penalize an intercept accidentally when your intended model exempts it. This reference has no intercept at all, so it should not be compared to an intercept-fitting solver without stating that difference. Tune lambda with training/validation information and keep a final test independent. Scaling features after selecting lambda changes the meaning of the penalty.",
            "Regularized baselines are useful for small tabular datasets, high-dimensional measurements and correlated predictors. Plot training and validation errors against model complexity to diagnose the actual failure. A persistent error floor may reflect missing information or model misspecification rather than overfitting, and more regularization can make such underfitting worse.",
            "Differentiate the scalar penalized objective, derive its denominator and calculate how lambda changes the solution. Explain the bias-variance tradeoff without promising a universal best value. Separate model selection, parameter fitting and final evaluation, and describe how you would detect leakage that no penalty can repair.",
        ],
        spec(
            m.ridge_scalar,
            "Read JSON points (0..1000 [x,y] pairs, finite absolute values<=1000), penalty (lambda in [0,1000000]) and queries (0..1000 finite values). Fit one coefficient with NO intercept by minimizing sum squared residuals + lambda*w*w. Return weight, penalized objective and query predictions. If the denominator is zero, choose weight zero; negative penalty returns an error.",
            [
                (
                    {"points": [[1, 2], [2, 4]], "penalty": 5, "queries": [3]},
                    {"weight": 1, "objective": 10, "predictions": [3]},
                ),
                (
                    {"points": [[0, 1], [0, -1]], "penalty": 0, "queries": [2]},
                    {"weight": 0, "objective": 2, "predictions": [0]},
                ),
                (
                    {"points": [[-1, 1], [1, -1]], "penalty": 1, "queries": [-2, 2]},
                    {"weight": -2 / 3, "objective": 2 / 3, "predictions": [4 / 3, -4 / 3]},
                ),
            ],
            [
                [
                    "The feature-target product sum is ten and squared-feature sum is five.",
                    "Add penalty five to obtain denominator ten and weight one.",
                    "Residual squares sum to five; add penalty five to obtain objective ten and predict three at x=3.",
                ],
                [
                    "All features equal zero and lambda is zero, so the coefficient denominator vanishes.",
                    "The declared convention chooses weight zero without dividing by zero.",
                    "Predictions are zero and the two target residual squares sum to two.",
                ],
            ],
            "O(n+q) scalar fitting and prediction",
            "O(q) prediction output and constant fitting state",
            "n is the number of fitting pairs and q is the number of prediction queries.",
            [
                "Numerator, denominator and objective use a bounded number of n-pair scans.",
                "Each query needs a single coefficient multiplication.",
                "The fitting state is scalar; storing q predictions contributes O(q) returned storage.",
            ],
        ),
        "Ridge adds a squared-coefficient preference to the fitting objective; its strength must be selected using valid evaluation.",
        "Any positive penalty automatically removes data leakage and guarantees better held-out error.",
        PITFALLS,
    )
    add(
        "ml-ensemble-learning",
        "Weighted probability ensembles",
        "advanced",
        [
            "An ensemble combines predictions from several fitted models. A weighted probability average uses nonnegative model weights, normalizes their sum and combines each example’s scores. It is a prediction-combination rule, not a procedure for training the component models. Its output remains within the probability interval when all component scores lie there and the normalized weights are nonnegative.",
            "Models with different errors can sometimes provide a more stable combined predictor than one member alone. Diversity matters because identical predictions provide no new averaging information. The familiar variance reduction argument depends on error covariance: averaging independent errors can reduce variance substantially, while strongly correlated errors can preserve nearly the same failure.",
            "For m models with weights a_j and scores p_ji, compute p_i=sum(a_j*p_ji)/sum(a_j). Threshold that combined probability at 0.5 in this exercise, assigning equality to class one. A zero-weight model contributes nothing. The rows of the input matrix identify models and columns identify the same examples in the same order; transposing this interpretation produces a different calculation.",
            "Two models predict (0.1,0.9) and (0.9,0.1), with weights one and three. Their combined probabilities are (0.7,0.3), yielding labels (1,0). Hard voting would discard the probability magnitudes before combining. This example shows why the order of thresholding and averaging is part of the ensemble’s definition.",
            "An ensemble adds inference cost, storage and operational dependencies, and can inherit shared dataset biases. A weighted average is easy to inspect but can still be poorly calibrated. Weights selected to optimize the same test set that reports final performance leak evaluation information. More component models do not guarantee better accuracy or robustness on a changed distribution.",
            "Bagging fits models on resampled training sets and combines them; random forests add feature randomization to tree ensembles. Boosting fits a sequence under an objective whose later stages address selected residual structure. Stacking fits a combination model on appropriately held-out component predictions. These training procedures differ from merely averaging an already supplied score matrix.",
            "Reject negative weights and a zero total rather than dividing by an invalid normalization constant. Ensure every model predicts the same ordered examples and uses the same positive-class meaning. Combining class-zero probabilities from one model with class-one probabilities from another can produce numerically plausible but semantically invalid results.",
            "Forecast aggregation and classification systems can combine complementary models, provided their preprocessing and label contracts agree. Measure the marginal benefit of each component alongside latency and maintenance cost. A simpler single model may be preferable when the ensemble’s small evaluation gain does not survive repeated held-out checks or materially harms operational reliability.",
            "Calculate weighted probabilities before applying a threshold, distinguish bagging from boosting, and explain how correlated errors limit gains. Describe how you would select weights without contaminating a final test. Count m*n score contributions and account for every retained output rather than treating the combination as free inference.",
        ],
        spec(
            m.ensemble_average,
            "Read JSON predictions (m=1..100 rows, each containing the same n=1..1000 probability scores in [0,1]) and weights (m nonnegative finite numbers<=1000 with positive sum). Rows are models; columns are aligned examples. Return normalized weighted probabilities and labels using probability>=0.5. Zero-weight rows contribute nothing; there is no fitting of component models or ensemble weights.",
            [
                (
                    {"predictions": [[0.1, 0.9], [0.9, 0.1]], "weights": [1, 3]},
                    {"probabilities": [0.7, 0.3], "labels": [1, 0]},
                ),
                ({"predictions": [[0.5]], "weights": [2]}, {"probabilities": [0.5], "labels": [1]}),
                (
                    {"predictions": [[0.2, 0.8], [1, 0]], "weights": [1, 0]},
                    {"probabilities": [0.2, 0.8], "labels": [0, 1]},
                ),
            ],
            [
                [
                    "The total weight is four.",
                    "For example zero compute (0.1+3*0.9)/4=0.7; example one gives 0.3.",
                    "Apply the 0.5 threshold after averaging to obtain labels (1,0).",
                ],
                [
                    "One model has score 0.5 and weight two.",
                    "Normalization leaves its score unchanged at 0.5.",
                    "The inclusive threshold assigns class one.",
                ],
            ],
            "O(mn+m) weighted combination",
            "O(n) combined probability and label outputs",
            "m is the component model count and n is the number of aligned prediction examples.",
            [
                "Weight validation and summation inspect m entries.",
                "Each of n output probabilities sums one contribution from each of m models.",
                "Two length-n output lists are retained; the generator does not copy the whole prediction matrix.",
            ],
        ),
        "A probability ensemble averages aligned scores with explicitly normalized weights before making decisions.",
        "Adding more models guarantees lower error even when every member makes identical mistakes.",
    )
    add(
        "ml-deep-learning",
        "Backpropagation through one sigmoid output",
        "advanced",
        [
            "A neural network composes parameterized operations and nonlinear activations. Backpropagation applies the chain rule to compute derivatives efficiently through that composition. A single sigmoid output is a useful complete case: a weighted input plus bias produces a logit, sigmoid maps it to a probability, and binary cross-entropy supplies a training loss.",
            "Differentiating every parameter by independent finite differences would require many forward evaluations and introduces step-size error. Reverse-mode differentiation reuses intermediate values to propagate derivatives from a scalar loss. Larger networks repeat the same local chain-rule idea through many operations; depth changes the computation graph and expressiveness, not the definition of a derivative.",
            "Let z=w dot x+b, p=sigmoid(z), and L=-y*log(p)-(1-y)*log(1-p). Combining the sigmoid and cross-entropy derivatives gives dL/dz=p-y. Thus dL/dw_i=(p-y)*x_i and dL/db=p-y. This exercise performs one gradient step w_i<-w_i-rate*(p-y)*x_i and b<-b-rate*(p-y), returning the probability and loss BEFORE that update.",
            "At zero logit, sigmoid is 0.5 and cross-entropy is log(2). For features (1,2), zero weights, target one and rate 0.2, the logit derivative is -0.5. Updated weights are (0.1,0.2) and bias is 0.1. Recomputing the probability after updating would answer a different question from the contract’s reported pre-update probability.",
            "A nonlinear network can represent rich functions, but training can suffer from poor conditioning, unstable gradients and limited data. This one-unit procedure does not demonstrate multilayer representation learning or prove convergence. A learning rate that works for one feature scale may overshoot for another, and a low training loss does not ensure useful held-out predictions.",
            "ReLU and other hidden activations use different local derivatives; a softmax output with multiclass cross-entropy models mutually exclusive labels. Automatic differentiation tracks a graph instead of requiring every derivative to be handwritten. Numerical gradient checks remain useful on small inputs, while optimizer momentum or adaptive updates change the parameter-step rule rather than the underlying objective derivative.",
            "A direct exp(-z) can overflow for a large negative logit, and taking log of a probability rounded to zero can fail. The reference computes sigmoid using exp(-abs(z)) and loss using max(z,0)-y*z+log1p(exp(-abs(z))). Do not apply the sigmoid derivative twice after already using the simplified cross-entropy derivative p-y.",
            "Binary neural outputs appear in document relevance, detection and recommendation models, with additional evaluation and calibration requirements. Training code must retain consistent feature order, parameter version and preprocessing state. Inspect gradients and input ranges when debugging; silently clipping every numerical failure can hide a broken loss, invalid label or unit mismatch.",
            "Derive p-y from the chain rule, trace one parameter update and state whether returned metrics precede or follow the update. Explain stable logits-based loss and compare it with the naive probability-log formula. Describe how reverse-mode differentiation would extend the same reasoning to a hidden layer and its shared intermediate activations.",
        ],
        spec(
            m.sigmoid_step,
            "Read JSON features and weights (same length d=1..100, finite absolute values<=1000), bias (absolute value<=1000), target (0 or 1), and rate (0..1). Compute stable sigmoid and binary cross-entropy at the ORIGINAL logit. Perform one gradient step with derivative p-target. Return original probability, original loss, updated weights and updated bias. Use stable formulas even when the logit magnitude exceeds 1000.",
            [
                (
                    {"features": [1, 2], "weights": [0, 0], "bias": 0, "target": 1, "rate": 0.2},
                    {"probability": 0.5, "loss": 0.6931471805599453, "weights": [0.1, 0.2], "bias": 0.1},
                ),
                (
                    {"features": [2], "weights": [1], "bias": -2, "target": 0, "rate": 0.1},
                    {"probability": 0.5, "loss": 0.6931471805599453, "weights": [0.9], "bias": -2.05},
                ),
                (
                    {"features": [1], "weights": [1000], "bias": 0, "target": 1, "rate": 0.1},
                    {"probability": 1, "loss": 0, "weights": [1000], "bias": 0},
                ),
                (
                    {"features": [1], "weights": [-1000], "bias": 0, "target": 1, "rate": 0.1},
                    {"probability": 0, "loss": 1000, "weights": [-999.9], "bias": 0.1},
                ),
            ],
            [
                [
                    "Zero parameters produce logit zero, probability one half and loss log(2).",
                    "The logit derivative is 0.5-1=-0.5.",
                    "Subtract rate times each gradient to obtain weights (0.1,0.2) and bias 0.1.",
                ],
                [
                    "The original logit is 1*2-2=0.",
                    "Target zero makes the logit derivative positive one half.",
                    "Weight decreases by 0.1*0.5*2 to 0.9; bias decreases by 0.05 to -2.05.",
                ],
            ],
            "O(d) forward dot product and parameter update",
            "O(d) updated weight output",
            "d is the number of aligned feature and weight coordinates for one observation.",
            [
                "The logit sums d coordinate products once.",
                "The stable activation and loss use a fixed number of scalar operations.",
                "Updating and returning all d weights requires d further operations and d output entries.",
            ],
        ),
        "Backpropagation applies local chain-rule derivatives; sigmoid cross-entropy gives logit derivative probability minus target.",
        "After deriving probability minus target, multiply by the sigmoid derivative again to obtain the cross-entropy gradient.",
    )
    add(
        "ml-explainable-ai",
        "Held-out permutation importance for a fixed predictor",
        "advanced",
        [
            "An explanation method describes selected behavior of a fitted predictor under explicit assumptions. Permutation importance measures how an evaluation loss changes after disrupting one input feature across records. It is model- and dataset-dependent. It does not directly estimate the causal effect of changing that feature in the world or prove that the feature is intrinsically important.",
            "Prediction quality alone does not show which measurements a model relies on. Permuting one column retains its marginal values while disturbing its alignment with targets and other columns. Comparing the resulting loss with the original loss supplies an operational reliance measure that can be applied without inspecting the model’s internal coefficient structure.",
            "This exercise fixes a linear predictor, a labeled evaluation table and one explicitly supplied permutation. Compute baseline mean squared error, replace feature j of row i with feature j from row permutation[i], and recompute error. Importance is permuted MSE minus baseline MSE. A positive value means this particular disruption worsened the chosen loss; a negative value is possible.",
            "For rows (0,0),(1,0),(2,0), targets (0,2,4) and weights (2,0), baseline error is zero. Reversing feature zero produces predictions (4,2,0) against unchanged targets, giving squared errors (16,0,16) and importance 32/3. Permuting a feature with coefficient zero leaves this fixed predictor unchanged in the second worked case.",
            "Importance varies with the evaluation sample, loss and permutation. Repeating permutations can show Monte Carlo variability, but does not correct a biased sample. Correlated substitute features can make individual importance appear small because another feature retains similar information. Permutation can also create implausible feature combinations, so the intervention is a diagnostic construction rather than an observational causal experiment.",
            "Coefficient inspection describes a parametric relationship conditional on representation and scale. Partial dependence varies selected inputs while averaging predictions; local attribution methods distribute one prediction relative to a reference. These methods answer different questions and can disagree without one being arithmetically wrong. Compare their assumptions before combining them into a single explanation narrative.",
            "Do not permute targets together with the feature, which preserves the relationship the test should disrupt. Keep the fitted model and other columns fixed. A high importance on training data can reflect overfitting, so use an appropriate held-out evaluation sample. Never convert one importance score into a claim that removing the real-world feature will cause a specific outcome improvement.",
            "Model audits use reliance checks to detect accidental identifiers, unavailable future fields and fragile proxy signals. Such a check can motivate retraining without a suspect column, followed by fresh evaluation. A deployment decision should consider data provenance and subgroup behavior alongside a global reliance summary; a low average can hide dependence on a small operationally important subset.",
            "Compute original and disrupted predictions row by row, keeping targets fixed. Explain the sign of the loss difference and why an unused feature can have zero importance. Discuss correlated features, impossible perturbed rows and repeated permutations, then state precisely which explanation claim this experiment supports.",
        ],
        spec(
            m.permutation_importance,
            "Read JSON rows (n=1..300 vectors of dimension d=1..30), targets (n numbers), weights (d numbers), bias, feature (0..d-1) and permutation (each index 0..n-1 exactly once). Finite absolute numeric inputs<=1000. Evaluate the fixed linear predictor, then replace only the selected column using the given source-row permutation. Return baseline_mse, permuted_mse and their difference importance. Never refit the predictor.",
            [
                (
                    {
                        "rows": [[0, 0], [1, 0], [2, 0]],
                        "targets": [0, 2, 4],
                        "weights": [2, 0],
                        "bias": 0,
                        "feature": 0,
                        "permutation": [2, 1, 0],
                    },
                    {"baseline_mse": 0, "permuted_mse": 32 / 3, "importance": 32 / 3},
                ),
                (
                    {
                        "rows": [[1, 2], [2, 3]],
                        "targets": [1, 2],
                        "weights": [1, 0],
                        "bias": 0,
                        "feature": 1,
                        "permutation": [1, 0],
                    },
                    {"baseline_mse": 0, "permuted_mse": 0, "importance": 0},
                ),
                (
                    {
                        "rows": [[1], [2]],
                        "targets": [1, 2],
                        "weights": [1],
                        "bias": 1,
                        "feature": 0,
                        "permutation": [1, 0],
                    },
                    {"baseline_mse": 1, "permuted_mse": 2, "importance": 1},
                ),
            ],
            [
                [
                    "Original predictions exactly match targets (0,2,4), so baseline MSE is zero.",
                    "Reverse only the first feature to produce predictions (4,2,0).",
                    "Average squared errors (16,0,16), giving permuted MSE and importance 32/3.",
                ],
                [
                    "The first feature alone determines predictions (1,2).",
                    "Swap second-column values, whose coefficient is zero.",
                    "Both prediction sets still match targets, so both errors and importance are zero.",
                ],
            ],
            "O(nd+n) fixed-model evaluation and permutation validation",
            "O(n+d) permutation-validation set and one changed row",
            "n is the evaluation record count and d is the common feature dimension.",
            [
                "Validating the permutation creates index sets with n elements under expected constant-time hashing.",
                "Baseline and perturbed predictions each inspect nd feature coordinates.",
                "The changed row is copied one row at a time; the implementation does not retain an entire perturbed matrix.",
            ],
        ),
        "Permutation importance measures a fixed predictor’s loss change under a specified feature disruption on an evaluation dataset.",
        "A positive permutation score proves that the feature causally increases the target in the real world.",
        INSPECTION,
    )
    add(
        "ml-ml-experimentation",
        "Paired effects and reproducible bootstrap resampling",
        "advanced",
        [
            "An ML experiment compares procedures using a specified dataset, metric and source of variation. A paired comparison evaluates both procedures on the same units, so the per-unit difference is the natural starting point. A bootstrap resamples units with replacement to explore variability under a model in which the observed units approximate the sampling population.",
            "A single average improvement can conceal unstable performance. Pairing retains the association between two measurements from the same unit and can remove shared unit difficulty from the comparison. Resampling each procedure independently would discard that association and estimate a different variability structure. The unit might be a person, device or time block rather than an individual correlated record.",
            "Compute differences d_i=treatment_i-baseline_i and their mean. For each supplied resample index list, average the selected differences, allowing repeated indices. Sort these resampled means and report nearest-rank 2.5% and 97.5% percentiles. The exercise supplies every resample explicitly so results are reproducible; its tiny examples explain mechanics and are not enough replications for a credible uncertainty interval.",
            "For paired measurements (1,2) and (2,4), differences are (1,2) and observed mean effect is 1.5. Resamples (0,0),(0,1),(1,1) produce means 1,1.5,2. The specified percentile rule returns (1,2). Whether positive means an improvement depends on the metric: it helps a reward metric but hurts an error or latency metric.",
            "A percentile interval is an approximate sampling device, not a guarantee about every future dataset. Few units, heavy tails, selection bias and dependent records can make it misleading. A narrow interval on a biased benchmark does not establish real-world benefit. Choosing the best result from many unreported experiments introduces another selection effect that a simple paired bootstrap does not automatically correct.",
            "Ablations isolate a component by comparing controlled procedures, while repeated random seeds examine training variability. A paired analytical test or a permutation test makes its own assumptions about the observations and null hypothesis. Time-series or clustered data may need block or cluster resampling. Choose the experimental unit and test before inspecting favorable results.",
            "Keep each baseline and treatment pair together in every resample. Do not count repeated correlated records as independent evidence. Save split definitions, seed lists, metric direction and preprocessing versions. An interval crossing zero is not proof of equivalence; establishing a practically negligible difference requires an explicit equivalence margin and an appropriate analysis.",
            "Model-selection records should preserve failed runs as well as winners, resource budgets and code/data versions. A reproducible local comparison can then be repeated after a dependency or dataset change. Statistical significance alone does not decide whether an improvement justifies extra inference cost, latency or maintenance risk; practical magnitude belongs in the decision.",
            "Calculate paired differences and one repeated-index resample manually. Explain how dependence determines the resampling unit and how supplied indices make this exercise deterministic. Distinguish a confidence procedure, an observed interval and a future prediction guarantee, and state the metric direction before interpreting the effect sign.",
        ],
        spec(
            m.paired_bootstrap,
            "Read JSON baseline and treatment (same length n=1..300, finite absolute values<=1000) and resamples (B=1..1000 explicit index arrays, each of length n, indices 0..n-1; repeats allowed). Compute paired differences treatment-baseline, their effect mean, and one mean per resample. Return effect,resampled_means,percentile_interval. Sort B means and use nearest ranks ceil(.025*B),ceil(.975*B), counted from one, for interval endpoints.",
            [
                (
                    {"baseline": [1, 2], "treatment": [2, 4], "resamples": [[0, 0], [0, 1], [1, 1]]},
                    {"effect": 1.5, "resampled_means": [1, 1.5, 2], "percentile_interval": [1, 2]},
                ),
                (
                    {"baseline": [3, 5], "treatment": [3, 5], "resamples": [[0, 1], [1, 0]]},
                    {"effect": 0, "resampled_means": [0, 0], "percentile_interval": [0, 0]},
                ),
                (
                    {"baseline": [0, 0, 0], "treatment": [-1, 0, 1], "resamples": [[0, 1, 2], [2, 2, 2], [0, 0, 0]]},
                    {"effect": 0, "resampled_means": [0, 1, -1], "percentile_interval": [-1, 1]},
                ),
            ],
            [
                [
                    "Subtract paired baseline values to obtain differences (1,2).",
                    "The observed effect is 1.5 and supplied resamples give means 1,1.5,2.",
                    "The requested nearest-rank endpoints select the smallest and largest of these three means.",
                ],
                [
                    "Every paired difference is zero.",
                    "Both supplied permutations of the paired indices therefore average to zero.",
                    "Effect and both percentile endpoints are zero; this mechanical result does not establish practical equivalence beyond these observations.",
                ],
            ],
            "O(Bn+B log B+n) supplied-resample calculation",
            "O(n+B) differences, means and sorted means",
            "n is the paired unit count and B is the number of supplied length-n resamples.",
            [
                "Building and averaging paired differences costs O(n).",
                "Each of B resamples sums n selected differences, giving Bn visits.",
                "Sorting B means costs O(B log B), while the differences and two mean lists retain O(n+B) entries.",
            ],
        ),
        "A paired bootstrap resamples aligned unit differences and interprets the effect under an explicit sampling model.",
        "Resampling baseline and treatment independently always preserves the paired experimental design.",
    )
    add(
        "ml-ml-deployment",
        "Versioned feature contracts for local inference",
        "expert",
        [
            "Deployment turns a fitted predictor into a repeatable inference procedure with an input schema, model artifact and response contract. The artifact includes more than coefficients: feature names and order, preprocessing state and a version identify what those coefficients mean. This lesson uses a local deterministic inference function to isolate contract behavior without pretending to provide a hosted serving platform.",
            "Training-serving skew appears when live requests are transformed differently from the records used for fitting. Explicit contracts make selected mismatches observable before a plausible but incorrect number is returned. Two models can have the same number of weights and incompatible feature meanings. A version identifier helps coordinate a rollout, but only if the artifact and preprocessing actually correspond to that version.",
            "For each request, first compare its requested version with the model version. Next require exactly the configured feature-name set. Only then read values in the artifact’s stored feature order, compute their weighted sum and add the bias. Return version-mismatch before feature-mismatch when both are wrong. Object key insertion order must not decide which coefficient multiplies a value.",
            "A model with features (a,b), weights (2,-1) and bias three predicts three for a=2,b=4. A request listing b before a still produces three because values are looked up by name. A different version is rejected even if the feature names match. This explicit refusal prevents silent mixing of client expectations with another artifact’s coefficients.",
            "Strict contracts improve diagnosability but require rollout coordination and a policy for backward compatibility. They do not validate every semantic property, such as a field changing units while retaining its name. Real services additionally need request-size limits, numeric validation, timeouts, concurrency control and resource budgets. This bounded exercise is an inference kernel, not evidence that those operational controls have been deployed.",
            "Batch scoring processes records together on a schedule, while online serving handles request-time predictions under latency constraints. A canary sends a controlled fraction of eligible traffic to a candidate, and shadow execution compares outputs without using the candidate for decisions. Each strategy needs an explicit comparison and rollback policy; a version string alone does not implement safe rollout.",
            "Never rely on the iteration order of an incoming feature dictionary. Do not accept missing fields by silently substituting zero unless that behavior is part of the trained representation. Reject unsupported versions rather than merely logging them. Serialization that loses precision or changes categorical mappings can corrupt inference even when the model file’s coefficient array remains unchanged.",
            "A serving artifact should be linked to training code, data provenance, preprocessing and evaluation records. Monitor invalid requests separately from valid-model predictions so schema failures do not disappear inside aggregate latency. Save enough version information to reproduce a disputed prediction while following the application’s data-retention requirements.",
            "Trace version validation, schema validation and numerical inference in order. Explain the distinction between feature names, feature order and feature units. Describe how you would compare a candidate with the active artifact and recover a known version, then identify which service guarantees remain outside this local exercise.",
        ],
        spec(
            m.versioned_inference,
            "Read JSON model with version (string), features (d unique strings), weights (d finite values), and bias; requests contains at most 1000 objects with version and features (name->finite number). Bounds: 1<=d<=100, names<=40 characters, absolute numeric values<=1000. Return one response per request. Version mismatch takes precedence; an exact feature-name set is required. Valid predictions use model feature order, not incoming dictionary order.",
            [
                (
                    {
                        "model": {"version": "v1", "features": ["a", "b"], "weights": [2, -1], "bias": 3},
                        "requests": [
                            {"version": "v1", "features": {"b": 4, "a": 2}},
                            {"version": "v2", "features": {"a": 2, "b": 4}},
                        ],
                    },
                    [{"status": "ok", "prediction": 3}, {"status": "version-mismatch"}],
                ),
                (
                    {
                        "model": {"version": "v1", "features": ["x"], "weights": [2], "bias": 0},
                        "requests": [{"version": "v1", "features": {}}],
                    },
                    [{"status": "feature-mismatch"}],
                ),
                (
                    {
                        "model": {"version": "v3", "features": ["x"], "weights": [0], "bias": 7},
                        "requests": [{"version": "v3", "features": {"x": 999}}, {"version": "bad", "features": {}}],
                    },
                    [{"status": "ok", "prediction": 7}, {"status": "version-mismatch"}],
                ),
            ],
            [
                [
                    "The first request matches version v1 and has exactly names a and b.",
                    "Look up a=2 and b=4 by name to compute 2*2-4+3=3.",
                    "The second request names v2 and receives version-mismatch before numerical inference.",
                ],
                [
                    "The request names the supported version v1.",
                    "Its feature-name set is empty rather than {x}.",
                    "Return feature-mismatch without manufacturing a missing measurement or prediction.",
                ],
            ],
            "O(qd) feature checking and inference in the maximum-size valid requests",
            "O(q+d) response list and temporary feature-name sets",
            "q is the request count and d is the model feature count; each request has at most d+1 supplied names.",
            [
                "Each version comparison uses bounded strings; rejected versions avoid the dot product.",
                "Feature sets and the valid dot product inspect O(d) entries per request under expected hashing.",
                "q responses are retained while schema-checking sets use O(d) temporary storage.",
            ],
        ),
        "A versioned inference contract validates model identity and feature names before applying stored coefficients in their defined order.",
        "If two requests contain the same number of numeric values, their feature names and model versions cannot affect correctness.",
    )
    add(
        "ml-mlops",
        "Histogram drift and monitoring contracts",
        "expert",
        [
            "MLOps coordinates reproducible model artifacts, data pipelines, evaluation, deployment and monitoring over time. Monitoring compares observed service behavior with declared expectations. Feature drift means the input distribution changes; concept drift concerns a changing relationship between inputs and targets. These are different phenomena, and input histograms alone cannot determine whether prediction quality has improved or degraded.",
            "A successful deployment can become unreliable when upstream collection, user behavior or operating conditions change. Versioned data summaries provide a reference for identifying such changes before enough delayed labels arrive to estimate predictive performance. Monitoring is useful only when its bins, window boundaries, missing-value policy and response criteria are recorded consistently.",
            "This exercise compares counts in the same fixed bins. Normalize baseline counts and current counts separately to probabilities p and q, then calculate total variation TV=(1/2)*sum(abs(p_i-q_i)). It lies between zero and one for valid distributions. If either count total is zero, return insufficient-data rather than inventing a distribution or a reassuring zero drift score.",
            "Baseline counts (3,1) and current counts (1,3) normalize to (0.75,0.25) and (0.25,0.75). Absolute differences sum to one, giving TV=0.5. Counts (1,1) and (2,2) have different sample sizes but identical proportions, so TV is zero. Neither result says that the target relationship or current predictive accuracy is unchanged.",
            "Histograms are compact and privacy-conscious relative to retaining raw records, but coarse bins can hide within-bin changes and dependencies between features. Small samples create noise, and changing bin boundaries makes old and new summaries incomparable. TV is a descriptive distance here, not a significance test with a universal alert threshold.",
            "Label-based performance monitoring directly evaluates predictions when labels become available. Service monitoring tracks latency, errors and resource usage. Other distribution measures emphasize different features of a change and have their own zero-count behavior. A useful dashboard combines these signals with model and pipeline versions rather than treating one drift metric as overall model health.",
            "Do not compare raw count differences when the intended question concerns proportions across windows of different sizes. Do not renormalize after dropping a failed bin without recording that change. A drift alarm should not automatically retrain and deploy an unreviewed model: an upstream schema bug may require correcting data rather than learning its corrupted values.",
            "A monitoring workflow records which artifact produced predictions, checks data quality and routes actionable failures to an owner. Retraining should create a reproducible candidate with fresh evaluation and a rollback path. This local histogram kernel demonstrates a measurable signal; it does not claim scheduled ingestion, live alerts or automated production deployment exist in CSForge.",
            "Derive total variation from normalized counts, identify its bounds, and explain the insufficient-data state. Give an example of concept drift without an input-distribution change and of harmless input drift. Then specify which additional evidence would justify investigating, retraining or reverting a model.",
        ],
        spec(
            m.histogram_drift,
            "Read JSON baseline and current (same length b=1..1000 arrays of nonnegative integer counts<=1000000), using identical fixed bin definitions. Normalize each nonempty histogram independently. Return status='ok', normalized baseline/current and total_variation=sum(abs(p-q))/2. If either total is zero, return only status='insufficient-data'. This describes histogram distance, not prediction error or a statistical alert decision.",
            [
                (
                    {"baseline": [3, 1], "current": [1, 3]},
                    {"status": "ok", "baseline": [0.75, 0.25], "current": [0.25, 0.75], "total_variation": 0.5},
                ),
                (
                    {"baseline": [1, 1], "current": [2, 2]},
                    {"status": "ok", "baseline": [0.5, 0.5], "current": [0.5, 0.5], "total_variation": 0},
                ),
                ({"baseline": [0, 0], "current": [1, 2]}, {"status": "insufficient-data"}),
            ],
            [
                [
                    "Both count totals are four.",
                    "Normalize into (0.75,0.25) and (0.25,0.75).",
                    "Half the sum of absolute differences is (0.5+0.5)/2=0.5.",
                ],
                [
                    "The baseline total is two and current total is four.",
                    "Both normalized distributions are (0.5,0.5).",
                    "Every per-bin difference is zero, so total variation is zero despite different sample sizes.",
                ],
            ],
            "O(b) histogram validation, normalization and distance",
            "O(b) normalized output and temporary count copies",
            "b is the common number of fixed histogram bins in both observation windows.",
            [
                "Nonnegative checks and totals inspect a bounded number of b-entry arrays.",
                "Normalization and distance each perform one pass over the bins.",
                "Two normalized outputs and the concatenated validation list require storage proportional to b.",
            ],
        ),
        "A drift monitor compares compatible observation summaries; input drift and predictive degradation are separate questions.",
        "Zero histogram distance proves that prediction quality and the input-target relationship have not changed.",
    )
    add(
        "ml-advanced-evaluation",
        "Subgroup evaluation and worst-group accuracy",
        "expert",
        [
            "Aggregate evaluation pools records into one number, while subgroup evaluation conditions the metric on a declared group. A strong overall score can coexist with poor performance on a smaller group. Reporting each group’s count and correct predictions exposes that arithmetic. It is an evaluation description, not a complete definition of fairness or an automatic approval decision.",
            "Different users, environments or acquisition devices may encounter different error rates. An aggregate can conceal these failures because frequent or easy cases dominate the average. Inspecting relevant subgroups helps identify where further data collection, debugging or evaluation is needed. Group definitions and the observation process should be chosen carefully rather than searched until a favorable narrative appears.",
            "For each aligned truth, predicted label and group, increment that group’s count and correct count. Group accuracy is correct/count. Overall accuracy divides all correct predictions by all records, while worst-group accuracy takes the minimum among observed group accuracies. Overall accuracy is a count-weighted group average, not generally the unweighted average of group rates.",
            "For two records in group a with one correct and two in b with two correct, group accuracies are 0.5 and 1.0. Overall accuracy is 3/4 and worst-group accuracy is 0.5. If group a had many more records, the same two group rates could produce a different overall accuracy because the weights changed.",
            "Small groups have uncertain rates and a minimum can be unstable. A group with no observed records is absent from this report; absence must not be interpreted as perfect performance. Accuracy can still hide different false-positive and false-negative rates, and binary group labels may miss intersectional or operational differences. More detailed metrics need adequate sample sizes and an explicit evaluation question.",
            "Macro averaging weights groups equally, micro averaging pools records, and prevalence-weighted schemes use declared weights. Calibration, equalized error rates and utility-based criteria ask different questions and may conflict under a given dataset and model. Choosing among them requires application context; this exercise intentionally computes descriptive counts rather than declaring one mathematical criterion universally sufficient.",
            "Do not average group accuracies without stating whether the average is weighted. Keep labels, predictions and groups aligned after filtering or sorting. Repeated measurements from one person can create dependence and misleadingly narrow uncertainty. Never infer an unobserved person’s sensitive group simply to fill a missing evaluation field.",
            "Speech recognition across recording conditions, image models across devices and service models across regions can reveal operational gaps through subgroup reports. An identified gap should lead to investigation of data quality, representation and task validity, followed by an independent evaluation of any change. Publishing group counts can itself require appropriate data handling when groups are small.",
            "Calculate counts and rates before aggregating, prove the count-weighted identity for overall accuracy, and explain why worst-group accuracy depends on which groups were observed. Describe what accuracy fails to reveal and which uncertainty or error-type analyses you would add for the intended application.",
        ],
        spec(
            m.subgroup_accuracy,
            "Read JSON truth and predictions (aligned arrays of n=1..10000 integer class labels) and groups (n nonempty strings<=40 characters). Return groups mapping each observed name to count,correct,accuracy; overall_accuracy; and worst_group_accuracy among observed groups. Compare labels exactly. Do not invent unobserved groups, weight each record once, and keep group counts alongside rates. This output is descriptive, not a fairness certification.",
            [
                (
                    {"truth": [1, 0, 1, 0], "predictions": [1, 1, 1, 0], "groups": ["a", "a", "b", "b"]},
                    {
                        "groups": {
                            "a": {"count": 2, "correct": 1, "accuracy": 0.5},
                            "b": {"count": 2, "correct": 2, "accuracy": 1},
                        },
                        "overall_accuracy": 0.75,
                        "worst_group_accuracy": 0.5,
                    },
                ),
                (
                    {"truth": [0], "predictions": [1], "groups": ["only"]},
                    {
                        "groups": {"only": {"count": 1, "correct": 0, "accuracy": 0}},
                        "overall_accuracy": 0,
                        "worst_group_accuracy": 0,
                    },
                ),
                (
                    {"truth": [1, 0, 1], "predictions": [1, 0, 0], "groups": ["large", "large", "small"]},
                    {
                        "groups": {
                            "large": {"count": 2, "correct": 2, "accuracy": 1},
                            "small": {"count": 1, "correct": 0, "accuracy": 0},
                        },
                        "overall_accuracy": 2 / 3,
                        "worst_group_accuracy": 0,
                    },
                ),
            ],
            [
                [
                    "Group a has two records with one correct; group b has two with two correct.",
                    "Their accuracies are 0.5 and 1.0, and three of four records are correct overall.",
                    "Take the minimum observed group rate, 0.5, without replacing the count-weighted overall rate.",
                ],
                [
                    "The one observed record belongs to group only.",
                    "Its predicted label differs from truth, so correct count is zero.",
                    "The sole group, overall and worst-group accuracies are all zero.",
                ],
            ],
            "O(n+g) counting and observed-group reporting",
            "O(g) observed group counts and report",
            "n is the record count and g is the number of distinct observed group names.",
            [
                "One aligned pass processes n records using expected constant-time dictionary updates.",
                "Building group rates and taking the minimum inspect g observed groups.",
                "The implementation stores one fixed-size count and report entry per group rather than copying all n records.",
            ],
        ),
        "Subgroup reports expose conditional performance that can be hidden by a count-weighted aggregate.",
        "High overall accuracy guarantees every observed group has at least that same accuracy.",
    )
    add(
        "ml-efficient-ml",
        "Symmetric quantization and reconstruction error",
        "expert",
        [
            "Quantization represents numerical values with a restricted set of levels. A symmetric uniform weight quantizer uses an integer range centered on zero and one scale converting integers back to approximate original values. It trades representation precision for potential storage and execution benefits. This exercise simulates that transformation on a list; it does not claim Python integers are actually packed into the requested bit width.",
            "Large model artifacts and memory transfers can limit deployment even when arithmetic is available. Reducing stored precision can reduce bandwidth and enable specialized kernels. Whether latency improves depends on hardware, operator support, packing, conversion overhead and model shape. A smaller theoretical parameter representation is not a measurement of end-to-end inference speed.",
            "For b bits use Q=2^(b-1)-1 and scale=max(abs(weights))/Q, or scale one when every weight is zero. Quantize each weight with round(weight/scale), clamp to [-Q,Q], and reconstruct by multiplying its integer code by scale. The reference uses Python’s nearest-even rounding at exact halfway values. Compute mean squared reconstruction error over the original weights.",
            "Weights (-1,0,1) with three bits give Q=3, scale 1/3 and codes (-3,0,3), reconstructing the originals exactly. With two bits and weights (0.5,1), Q=1 and scale one: nearest-even rounds 0.5 to zero and one to one. Reconstruction error is (0.25+0)/2=0.125. The rounding policy is observable behavior, not an incidental formatting detail.",
            "One extreme value expands a shared scale and can waste most codes on a narrow range of ordinary weights. Per-channel scales can improve resolution with additional metadata. The symmetric range here leaves one signed integer code unused; an affine quantizer can use a zero point and a different range. Reconstruction MSE does not by itself predict downstream task loss.",
            "Post-training quantization converts a fitted model and may use calibration data; quantization-aware training simulates selected effects during optimization. Pruning removes or sparsifies parameters, distillation trains a smaller predictor against a teacher, and efficient architecture design changes the operation graph. These methods affect different costs and can be combined only after validating their actual interaction.",
            "Do not report len(weights)*bits as a complete artifact size when scale metadata, packing and container overhead remain. This exercise explicitly adds a hypothetical 32-bit scale to its estimate. A real artifact must specify scale dtype, code packing and alignment. Do not apply a quantized kernel with the wrong zero point, rounding mode or per-channel axis and expect equivalent results.",
            "Evaluate a compressed candidate on the same task metrics and representative hardware as the baseline. Measure artifact bytes, peak memory and warm/cold latency separately. Keep an unmodified artifact for comparison and recovery. This local model supports arithmetic inspection and boundary tests; deploying optimized integer operators is a separate engineering task.",
            "Derive the integer bound and scale, hand-quantize a halfway value, and calculate reconstruction MSE. Explain the all-zero fallback and the distinction between estimated packed storage and Python’s in-memory objects. Discuss per-channel scaling and why a low weight reconstruction error does not guarantee an acceptable application metric.",
        ],
        spec(
            m.symmetric_quantization,
            "Read JSON weights (n=1..10000 finite numbers, absolute values<=1000) and bits (integer 2..8). Use symmetric integer bound 2^(bits-1)-1, scale=max(abs(weights))/bound or 1 for all-zero input, nearest-even round, and clamp. Return scale,quantized,restored,mse and estimated_stored_bits=n*bits+32 for hypothetical packed codes plus one 32-bit scale. Python objects are not physically bit-packed and the estimate excludes other artifact metadata.",
            [
                (
                    {"weights": [-1, 0, 1], "bits": 3},
                    {
                        "scale": 1 / 3,
                        "quantized": [-3, 0, 3],
                        "restored": [-1, 0, 1],
                        "mse": 0,
                        "estimated_stored_bits": 41,
                    },
                ),
                (
                    {"weights": [0, 0], "bits": 2},
                    {"scale": 1, "quantized": [0, 0], "restored": [0, 0], "mse": 0, "estimated_stored_bits": 36},
                ),
                (
                    {"weights": [0.5, 1], "bits": 2},
                    {"scale": 1, "quantized": [0, 1], "restored": [0, 1], "mse": 0.125, "estimated_stored_bits": 36},
                ),
            ],
            [
                [
                    "Three bits give symmetric bound three and maximum magnitude one.",
                    "Scale is one third; integer codes are (-3,0,3).",
                    "Reconstruct exactly and estimate 3*3+32=41 stored bits under the stated packing model.",
                ],
                [
                    "All weights are zero, so use the explicit scale-one fallback.",
                    "Quantized codes and reconstructed weights remain zero.",
                    "MSE is zero and the hypothetical packed representation uses 2*2+32=36 bits.",
                ],
            ],
            "O(n) scale selection, quantization and error calculation",
            "O(n) quantized and reconstructed outputs",
            "n is the weight count; bit width is bounded between two and eight.",
            [
                "Finding maximum magnitude visits each weight once.",
                "Quantization, reconstruction and error each scan n entries with bounded-width integer codes.",
                "The two returned length-n arrays require O(n) entries; a hypothetical packed bit estimate is not their actual Python memory usage.",
            ],
        ),
        "Quantization maps weights onto discrete levels under an explicit scale and rounding rule, then validates the resulting model behavior.",
        "A theoretical reduction in parameter bit count guarantees faster inference on every hardware and operator implementation.",
        QUANTIZATION,
    )
    return out
