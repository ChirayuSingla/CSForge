"""Small numerical ML procedures with no external package or training service."""

import math


def linear_transform(matrix, vector, axis):
    if len(axis) != len(vector) or any(len(row) != len(vector) for row in matrix):
        raise ValueError("incompatible dimensions")
    denominator = math.fsum(value * value for value in axis)
    if denominator == 0:
        raise ValueError("projection axis must be nonzero")
    dot = math.fsum(left * right for left, right in zip(vector, axis))
    return {
        "transformed": [math.fsum(left * right for left, right in zip(row, vector)) for row in matrix],
        "dot": dot,
        "projection": [dot / denominator * value for value in axis],
    }


def discrete_statistics(values, weights, observations):
    total = math.fsum(weights)
    if not values or len(values) != len(weights) or total <= 0 or any(value < 0 for value in weights):
        raise ValueError("invalid distribution")
    probabilities = [weight / total for weight in weights]
    likelihood = (
        None
        if any(probabilities[index] == 0 for index in observations)
        else math.fsum(math.log(probabilities[index]) for index in observations)
    )
    return {
        "probabilities": probabilities,
        "expectation": math.fsum(value * probability for value, probability in zip(values, probabilities)),
        "log_likelihood": likelihood,
    }


def training_scaler(train, test):
    if not train or not train[0]:
        raise ValueError("training data must be nonempty")
    columns = len(train[0])
    if any(len(row) != columns for row in [*train, *test]):
        raise ValueError("incompatible dimensions")
    means = []
    for column in range(columns):
        observed = [row[column] for row in train if row[column] is not None]
        if not observed:
            raise ValueError("training column has no observed values")
        means.append(math.fsum(observed) / len(observed))
    imputed = [[means[column] if value is None else value for column, value in enumerate(row)] for row in train]
    scales = [
        math.sqrt(math.fsum((row[column] - means[column]) ** 2 for row in imputed) / len(imputed)) or 1.0
        for column in range(columns)
    ]

    def transform(rows):
        return [
            [
                ((means[column] if value is None else value) - means[column]) / scales[column]
                for column, value in enumerate(row)
            ]
            for row in rows
        ]

    return {"means": means, "scales": scales, "train": transform(train), "test": transform(test)}


def fit_linear(points, queries):
    if not points:
        raise ValueError("training data must be nonempty")
    mean_x = math.fsum(point[0] for point in points) / len(points)
    mean_y = math.fsum(point[1] for point in points) / len(points)
    denominator = math.fsum((x - mean_x) ** 2 for x, _ in points)
    if denominator == 0:
        raise ValueError("x values must have positive variance")
    slope = math.fsum((x - mean_x) * (y - mean_y) for x, y in points) / denominator
    intercept = mean_y - slope * mean_x
    return {"slope": slope, "intercept": intercept, "predictions": [slope * x + intercept for x in queries]}


def binary_metrics(truth, scores, threshold=0.5):
    if not truth or len(truth) != len(scores):
        raise ValueError("labels and scores must have the same positive length")
    predicted = [int(score >= threshold) for score in scores]
    tp = sum(y == 1 and p == 1 for y, p in zip(truth, predicted))
    tn = sum(y == 0 and p == 0 for y, p in zip(truth, predicted))
    fp = sum(y == 0 and p == 1 for y, p in zip(truth, predicted))
    fn = sum(y == 1 and p == 0 for y, p in zip(truth, predicted))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "accuracy": (tp + tn) / len(truth),
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "brier": math.fsum((score - y) ** 2 for y, score in zip(truth, scores)) / len(truth),
    }


def kmeans_step(points, centers):
    if not points or not centers:
        raise ValueError("points and centers must be nonempty")
    dimensions = len(centers[0])
    labels = [
        min(
            range(len(centers)),
            key=lambda index: (math.fsum((x - center) ** 2 for x, center in zip(point, centers[index])), index),
        )
        for point in points
    ]
    groups = [[] for _ in centers]
    for point, label in zip(points, labels):
        groups[label].append(point)
    updated = [
        [math.fsum(point[column] for point in group) / len(group) for column in range(dimensions)]
        if group
        else list(centers[index])
        for index, group in enumerate(groups)
    ]
    return {"labels": labels, "centers": updated}


def ridge_scalar(points, penalty, queries):
    if penalty < 0:
        raise ValueError("penalty must be nonnegative")
    numerator = math.fsum(x * y for x, y in points)
    denominator = math.fsum(x * x for x, _ in points) + penalty
    weight = numerator / denominator if denominator else 0.0
    objective = math.fsum((weight * x - y) ** 2 for x, y in points) + penalty * weight * weight
    return {"weight": weight, "objective": objective, "predictions": [weight * x for x in queries]}


def ensemble_average(predictions, weights):
    total = math.fsum(weights)
    if not predictions or len(predictions) != len(weights) or total <= 0 or any(weight < 0 for weight in weights):
        raise ValueError("invalid ensemble weights")
    probabilities = [
        math.fsum(weight * row[column] for weight, row in zip(weights, predictions)) / total
        for column in range(len(predictions[0]))
    ]
    return {"probabilities": probabilities, "labels": [int(value >= 0.5) for value in probabilities]}


def sigmoid_step(features, weights, bias, target, rate):
    if len(features) != len(weights):
        raise ValueError("incompatible dimensions")
    logit = math.fsum(x * weight for x, weight in zip(features, weights)) + bias
    exponential = math.exp(-abs(logit))
    probability = 1 / (1 + exponential) if logit >= 0 else exponential / (1 + exponential)
    loss = max(logit, 0) - target * logit + math.log1p(exponential)
    gradient = probability - target
    return {
        "probability": probability,
        "loss": loss,
        "weights": [weight - rate * gradient * x for weight, x in zip(weights, features)],
        "bias": bias - rate * gradient,
    }


def permutation_importance(rows, targets, weights, bias, feature, permutation):
    n = len(rows)
    if not n or len(targets) != n or len(permutation) != n or set(permutation) != set(range(n)):
        raise ValueError("invalid paired permutation")
    baseline = (
        math.fsum(
            (math.fsum(x * weight for x, weight in zip(row, weights)) + bias - target) ** 2
            for row, target in zip(rows, targets)
        )
        / n
    )
    permuted_loss = 0.0
    for index, (row, target) in enumerate(zip(rows, targets)):
        changed = list(row)
        changed[feature] = rows[permutation[index]][feature]
        prediction = math.fsum(x * weight for x, weight in zip(changed, weights)) + bias
        permuted_loss += (prediction - target) ** 2
    permuted_loss /= n
    return {"baseline_mse": baseline, "permuted_mse": permuted_loss, "importance": permuted_loss - baseline}


def paired_bootstrap(baseline, treatment, resamples):
    if not baseline or len(baseline) != len(treatment) or not resamples:
        raise ValueError("nonempty paired observations and resamples required")
    differences = [right - left for left, right in zip(baseline, treatment)]
    means = [math.fsum(differences[index] for index in sample) / len(sample) for sample in resamples]
    ordered = sorted(means)
    lower = ordered[max(0, math.ceil(0.025 * len(ordered)) - 1)]
    upper = ordered[math.ceil(0.975 * len(ordered)) - 1]
    return {
        "effect": math.fsum(differences) / len(differences),
        "resampled_means": means,
        "percentile_interval": [lower, upper],
    }


def versioned_inference(model, requests):
    output = []
    names = model["features"]
    for request in requests:
        if request["version"] != model["version"]:
            output.append({"status": "version-mismatch"})
        elif set(request["features"]) != set(names):
            output.append({"status": "feature-mismatch"})
        else:
            value = (
                math.fsum(request["features"][name] * weight for name, weight in zip(names, model["weights"]))
                + model["bias"]
            )
            output.append({"status": "ok", "prediction": value})
    return output


def histogram_drift(baseline, current):
    if len(baseline) != len(current) or any(value < 0 for value in [*baseline, *current]):
        raise ValueError("incompatible nonnegative histograms")
    before_total = sum(baseline)
    after_total = sum(current)
    if before_total == 0 or after_total == 0:
        return {"status": "insufficient-data"}
    before = [value / before_total for value in baseline]
    after = [value / after_total for value in current]
    return {
        "status": "ok",
        "baseline": before,
        "current": after,
        "total_variation": math.fsum(abs(left - right) for left, right in zip(before, after)) / 2,
    }


def subgroup_accuracy(truth, predictions, groups):
    if not truth or len(truth) != len(predictions) or len(truth) != len(groups):
        raise ValueError("nonempty aligned arrays required")
    counts = {}
    correct = 0
    for target, prediction, group in zip(truth, predictions, groups):
        row = counts.setdefault(group, {"count": 0, "correct": 0})
        row["count"] += 1
        row["correct"] += target == prediction
        correct += target == prediction
    report = {name: {**row, "accuracy": row["correct"] / row["count"]} for name, row in counts.items()}
    return {
        "groups": report,
        "overall_accuracy": correct / len(truth),
        "worst_group_accuracy": min(row["accuracy"] for row in report.values()),
    }


def symmetric_quantization(weights, bits):
    if not weights or not 2 <= bits <= 8:
        raise ValueError("nonempty weights and 2..8 bits required")
    maximum = max(abs(value) for value in weights)
    bound = 2 ** (bits - 1) - 1
    scale = maximum / bound if maximum else 1.0
    quantized = [max(-bound, min(bound, round(value / scale))) for value in weights]
    restored = [value * scale for value in quantized]
    return {
        "scale": scale,
        "quantized": quantized,
        "restored": restored,
        "mse": math.fsum((left - right) ** 2 for left, right in zip(weights, restored)) / len(weights),
        "estimated_stored_bits": len(weights) * bits + 32,
    }
