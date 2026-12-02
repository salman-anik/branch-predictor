import csv
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    project_root = Path(__file__).resolve().parent.parent
    csv_file = project_root / "results" / "experiment_results.csv"
    image_file = project_root / "results" / "accuracy_comparison.png"

    if not csv_file.exists():
        raise FileNotFoundError(
            "Results CSV not found. Run 'python src/compare.py' first."
        )

    with csv_file.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    patterns = [row["pattern"] for row in rows]
    perceptron = [float(row["perceptron_accuracy"]) for row in rows]
    two_bit = [float(row["two_bit_accuracy"]) for row in rows]

    x = list(range(len(patterns)))
    width = 0.36

    plt.figure(figsize=(10, 6))
    plt.bar([i - width / 2 for i in x], perceptron, width, label="Perceptron")
    plt.bar([i + width / 2 for i in x], two_bit, width, label="2-bit Counter")

    plt.title("Branch Predictor Accuracy Comparison")
    plt.xlabel("Branch Pattern")
    plt.ylabel("Accuracy (%)")
    plt.xticks(x, patterns, rotation=15, ha="right")
    plt.ylim(0, 105)
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(image_file, dpi=160)
    print("Chart saved to:", image_file)
    plt.show()


if __name__ == "__main__":
    main()
