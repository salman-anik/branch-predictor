import csv
from pathlib import Path

from perceptron import Perceptron
from two_bit import TwoBitPredictor


DATASETS = {
    "Always Taken": [1] * 24,
    "Always Not Taken": [-1] * 24,
    "Alternating": [1, -1] * 12,
    "Loop Pattern": [1, 1, 1, 1, -1] * 5,
    "Mixed Pattern": [1, -1, -1, 1, 1, -1] * 4,
}


def run_experiment(branches, history_size=4):
    perceptron = Perceptron(history_size)
    two_bit = TwoBitPredictor()
    history = [-1] * history_size

    perceptron_correct = 0
    two_bit_correct = 0

    for actual in branches:
        p_prediction = perceptron.predict(history)
        t_prediction = two_bit.predict()

        if p_prediction == actual:
            perceptron_correct += 1

        if t_prediction == actual:
            two_bit_correct += 1

        # Train after measuring the predictions.
        perceptron.train(history, actual)
        two_bit.train(actual)

        # Shift in the latest actual branch outcome.
        history.pop(0)
        history.append(actual)

    total = len(branches)
    return {
        "total": total,
        "perceptron_correct": perceptron_correct,
        "perceptron_incorrect": total - perceptron_correct,
        "perceptron_accuracy": 100 * perceptron_correct / total,
        "two_bit_correct": two_bit_correct,
        "two_bit_incorrect": total - two_bit_correct,
        "two_bit_accuracy": 100 * two_bit_correct / total,
    }


def main():
    rows = []

    print("\\n========== BRANCH PREDICTOR EXPERIMENTS ==========")
    for name, branches in DATASETS.items():
        result = run_experiment(branches)
        result["pattern"] = name
        rows.append(result)

        print(f"\\nPattern: {name}")
        print(f"Total branches: {result['total']}")
        print(
            "Perceptron: "
            f"{result['perceptron_correct']} correct, "
            f"{result['perceptron_incorrect']} incorrect, "
            f"{result['perceptron_accuracy']:.2f}%"
        )
        print(
            "2-bit:      "
            f"{result['two_bit_correct']} correct, "
            f"{result['two_bit_incorrect']} incorrect, "
            f"{result['two_bit_accuracy']:.2f}%"
        )

    project_root = Path(__file__).resolve().parent.parent
    output_file = project_root / "results" / "experiment_results.csv"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "pattern", "total",
        "perceptron_correct", "perceptron_incorrect", "perceptron_accuracy",
        "two_bit_correct", "two_bit_incorrect", "two_bit_accuracy",
    ]

    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("\\nCSV results saved to:", output_file)
    return rows


if __name__ == "__main__":
    main()
