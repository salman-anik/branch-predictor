# CSE360 – Dynamic Branch Predictor Simulator

A small educational project comparing two branch prediction algorithms:

- **Perceptron predictor:** uses recent branch history and trainable weights.
- **2-bit saturating counter:** uses four states to predict Taken or Not Taken.

The simulator tests both predictors against the same branch-outcome patterns and compares their prediction accuracy.

## Requirements

- Python 3.10 or newer
- Matplotlib

Install the dependency:

```powershell
python -m pip install -r requirements.txt
```

## Run the project

From the project root directory:

```powershell
python src/main.py
```

This will:
1. Run the five branch-pattern experiments.
2. Print correct predictions, incorrect predictions, and accuracy.
3. Save the results to `results/experiment_results.csv`.
4. Generate `results/accuracy_comparison.png` and display the chart.

You can also run the parts separately:

```powershell
python src/compare.py
python src/visualize.py
```

Run `compare.py` before `visualize.py`, because the chart reads the CSV produced by the comparison.

## Branch outcome representation

- `1` means Taken.
- `-1` means Not Taken.

## Project structure

```text
CSE360-Branch-Predictor/
├── src/
│   ├── main.py
│   ├── perceptron.py
│   ├── two_bit.py
│   ├── compare.py
│   └── visualize.py
├── results/
│   └── (generated CSV and chart)
├── README.md
└── requirements.txt
```

## Simplifications and limitations

This is a mini-project simulator, not a model of a complete commercial CPU. It uses one global branch-history sequence and one perceptron for the tested sequence. The perceptron is trained after each prediction. The 2-bit predictor starts in the weakly-taken state.

Accuracy depends on the selected branch patterns, history length, and initial predictor states. Results from these small synthetic traces should not be treated as proof that one algorithm is always better.

## Suggested demonstration

1. Explain Taken and Not Taken.
2. Explain how the perceptron uses history and weights.
3. Explain the four states of the 2-bit counter.
4. Run the simulator.
5. Compare the printed accuracy and chart.
