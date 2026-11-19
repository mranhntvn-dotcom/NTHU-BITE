"""Full-batch NumPy softmax regression with L2 weight regularization."""

import argparse
from pathlib import Path

import numpy as np


def softmax(logits: np.ndarray) -> np.ndarray:
    shifted = np.asarray(logits, dtype=np.float64)
    shifted = shifted - shifted.max(axis=1, keepdims=True)
    exponentials = np.exp(shifted)
    return exponentials / exponentials.sum(axis=1, keepdims=True)


def loss_and_gradients(x, y, weights, bias, l2=0.001):
    logits = x @ weights + bias
    shifted = logits - logits.max(axis=1, keepdims=True)
    log_probabilities = shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))
    loss = -log_probabilities[np.arange(len(y)), y].mean() + l2 * np.square(weights).sum() / 2
    gradient = np.exp(log_probabilities)
    gradient[np.arange(len(y)), y] -= 1
    gradient /= len(y)
    return float(loss), x.T @ gradient + l2 * weights, gradient.sum(axis=0)


def train_head(x, y, classes, steps=1000, learning_rate=0.05, l2=0.001):
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y)
    if (x.ndim != 2 or not len(x) or x.shape[1] == 0 or y.shape != (len(x),)
            or not np.isfinite(x).all() or not np.issubdtype(y.dtype, np.integer)):
        raise ValueError("Provide finite embedding rows and integer targets")
    if classes < 2 or set(y.tolist()) != set(range(classes)):
        raise ValueError("Training data must contain every class (at least two classes)")
    if (steps < 1 or not np.isfinite([learning_rate, l2]).all()
            or learning_rate <= 0 or l2 < 0):
        raise ValueError("Invalid optimization parameters")
    weights = np.zeros((x.shape[1], classes), dtype=np.float64)
    bias = np.zeros(classes, dtype=np.float64)
    for _ in range(steps):
        loss, grad_w, grad_b = loss_and_gradients(x, y, weights, bias, l2)
        if not np.isfinite(loss):
            raise ValueError("Training diverged; reduce the learning rate")
        weights -= learning_rate * grad_w
        bias -= learning_rate * grad_b
    if not np.isfinite(weights).all() or not np.isfinite(bias).all():
        raise ValueError("Training diverged; reduce the learning rate")
    return weights.astype(np.float32), bias.astype(np.float32)


def main():
    from ml.bite_vision.evaluate import split_by_day

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--embeddings", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--learning-rate", type=float, default=0.05)
    parser.add_argument("--l2", type=float, default=0.001)
    args = parser.parse_args()
    with np.load(args.embeddings, allow_pickle=False) as data:
        train, _, _ = split_by_day(data["days"])
        train = train[data["y"][train] >= 0]
        weights, bias = train_head(
            data["x"][train], data["y"][train], len(data["labels"]),
            args.steps, args.learning_rate, args.l2,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        # Carry dataset identity so evaluation refuses unrelated embeddings.
        np.savez(args.output, W=weights, b=bias, dataset_hash=data["dataset_hash"],
                 train_days=np.unique(data["days"][train]), labels=data["labels"],
                 dish_ids=data["dish_ids"], weights_hash=data["weights_hash"])
    print(f"Trained head: {args.output}")


if __name__ == "__main__":
    main()
