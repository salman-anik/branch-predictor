# CSE360 – Dynamic Branch Predictor Simulator: Project Report

## 1. Introduction & Objective

Branch prediction is a core microarchitectural technique in modern pipelined processors that reduces control hazards by predicting the direction of conditional branches (`Taken` or `Not Taken`) before the branch outcome is resolved. This project implements and compares two dynamic branch prediction algorithms in Python:

1. **2-Bit Saturating Counter (`TwoBitPredictor`)** — a classic finite-state machine predictor that tracks recent branch outcomes without storing branch history.
2. **Perceptron Branch Predictor (`Perceptron`)** — a neural-inspired predictor that uses a global branch-history vector and trainable integer weights to learn correlations between past branches and the current branch outcome.

Both predictors are evaluated on five synthetic branch-outcome patterns, and their accuracy is recorded in `results/experiment_results.csv` and visualized in `results/accuracy_comparison.png`.

---

## 2. Project Architecture & Implementation

### 2.1 Branch Outcome Representation

Across the simulator, branch outcomes are encoded as bipolar integers:
- `1`: **Taken**
- `-1`: **Not Taken**

### 2.2 File Structure

| File | Purpose |
| :--- | :--- |
| `src/two_bit.py` | Implements `TwoBitPredictor` (4-state saturating counter). |
| `src/perceptron.py` | Implements `Perceptron` (dot-product prediction and weight/bias updates). |
| `src/compare.py` | Defines the 5 branch patterns, runs both predictors, prints metrics, and writes `results/experiment_results.csv`. |
| `src/visualize.py` | Reads `results/experiment_results.csv` and generates the grouped bar chart `results/accuracy_comparison.png`. |
| `src/main.py` | Entry point that executes `compare.main()` followed by `visualize.main()`. |

### 2.3 Algorithm Details

#### 2-Bit Saturating Counter (`src/two_bit.py`)
The `TwoBitPredictor` maintains a 2-bit integer state `counter` in `{0, 1, 2, 3}`:
- `0`: Strongly Not Taken
- `1`: Weakly Not Taken
- `2`: Weakly Taken *(initial state)*
- `3`: Strongly Taken

- **Prediction (`predict`)**: Returns `1` (Taken) if `counter >= 2`, otherwise `-1` (Not Taken).
- **Training (`train(actual)`)**: Increments `counter` by `1` (up to `3`) when `actual == 1`, and decrements `counter` by `1` (down to `0`) when `actual == -1`.

#### Perceptron Predictor (`src/perceptron.py`)
The `Perceptron` predictor is initialized with `history_size` weights set to `0` and `bias = 0`.
- **Prediction (`predict(history)`)**: Computes the linear score:
  $$\text{score} = \text{bias} + \sum_{i=0}^{n-1} w_i \cdot h_i$$
  where $h_i \in \{1, -1\}$ is the global branch history. It predicts `1` (Taken) if `score >= 0`, otherwise `-1` (Not Taken).
- **Training (`train(history, actual)`)**: Updates every weight and the bias unconditionally after each branch:
  $$w_i \leftarrow w_i + \text{actual} \cdot h_i, \qquad \text{bias} \leftarrow \text{bias} + \text{actual}$$

---

## 3. Experimental Setup

In `src/compare.py`, `run_experiment(branches, history_size=4)` initializes:
- A fresh `Perceptron(history_size=4)` and `TwoBitPredictor()`.
- A global history buffer `history = [-1, -1, -1, -1]` (4 Not-Taken entries).

For each branch outcome `actual` in the test pattern:
1. Both predictors generate a prediction before seeing `actual`.
2. Correct predictions are tallied.
3. Both predictors are trained using `actual`.
4. `history` shifts out the oldest entry and appends `actual`.

### Test Patterns

| Pattern Name | Sequence Definition | Length |
| :--- | :--- | :---: |
| **Always Taken** | `[1] * 24` | 24 |
| **Always Not Taken** | `[-1] * 24` | 24 |
| **Alternating** | `[1, -1] * 12` | 24 |
| **Loop Pattern** | `[1, 1, 1, 1, -1] * 5` | 25 |
| **Mixed Pattern** | `[1, -1, -1, 1, 1, -1] * 4` | 24 |

---

## 4. Experimental Results

The table below summarizes the recorded results from `results/experiment_results.csv`:

| Pattern | Total Branches | Perceptron Correct | Perceptron Incorrect | Perceptron Accuracy | 2-Bit Correct | 2-Bit Incorrect | 2-Bit Accuracy |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Always Taken** | 24 | 24 | 0 | **100.00%** | 24 | 0 | **100.00%** |
| **Always Not Taken** | 24 | 23 | 1 | **95.83%** | 23 | 1 | **95.83%** |
| **Alternating** | 24 | 23 | 1 | **95.83%** | 12 | 12 | **50.00%** |
| **Loop Pattern** | 25 | 17 | 8 | **68.00%** | 20 | 5 | **80.00%** |
| **Mixed Pattern** | 24 | 13 | 11 | **54.17%** | 8 | 16 | **33.33%** |
| **Overall Total** | **121** | **100** | **21** | **82.64%** | **87** | **34** | **71.90%** |

![Branch Predictor Accuracy Comparison](results/accuracy_comparison.png)

---

## 5. Analysis & Discussion

1. **Always Taken (Perceptron: 100.00%, 2-Bit: 100.00%)**  
   Both predictors start biased toward `Taken` (`score = 0 >= 0` for the Perceptron and `counter = 2 >= 2` for the 2-bit counter). Because every branch is `1`, neither predictor ever mispredicts.

2. **Always Not Taken (Perceptron: 95.83%, 2-Bit: 95.83%)**  
   Both predictors mispredict only the very first branch due to their initial `Taken` bias, then immediately adapt (`bias = -1` for Perceptron; `counter = 1` for 2-bit) and predict all remaining 23 branches correctly.

3. **Alternating (Perceptron: 95.83%, 2-Bit: 50.00%)**  
   - The **2-bit counter** starts at state `2` (Weakly Taken), predicts `1` (correct) and moves to `3`, then predicts `1` on `-1` (incorrect) and drops back to `2`. It oscillates between states `2` and `3` for the entire trace, always predicting `Taken` and achieving only 50.00% accuracy.
   - The **Perceptron** quickly learns the negative correlation with the most recent branch in `history`, missing only the initial branch and achieving 95.83% accuracy.

4. **Loop Pattern (Perceptron: 68.00%, 2-Bit: 80.00%)**  
   - The **2-bit counter** saturates at `3` (Strongly Taken) during the four consecutive `Taken` branches of each loop iteration, mispredicts only the single `Not Taken` loop-exit branch (dropping to `2`, still Weakly Taken), and immediately predicts `Taken` on the next iteration. This yields exactly 1 miss per 5-branch iteration (20/25 = 80.00%).
   - The **Perceptron** achieves 68.00% because `history_size=4` cannot directly see the 5-step loop period, and its unconditional `train()` updates (updating weights even on correct predictions without a saturation/threshold cap) cause the Taken bias and weights to drift.

5. **Mixed Pattern (Perceptron: 54.17%, 2-Bit: 33.33%)**  
   On this 6-branch repeating pattern (`[1, -1, -1, 1, 1, -1]`) over a short 24-branch run, the 2-bit counter lags behind rapid direction changes (33.33%), while the Perceptron leverages recent history to perform noticeably better (54.17%).

---

## 6. Limitations & Future Work

- **Single Predictor Instance**: The simulator uses one global perceptron and one 2-bit counter rather than a PC-indexed Branch History Table (BHT) or perceptron table.
- **Unconditional Training**: Unlike hardware perceptron predictors that only train on mispredictions or when `|score|` is below a threshold $\theta$, `Perceptron.train()` updates weights after every branch, which can cause weight saturation/drift on biased patterns like loops.
- **Synthetic Traces**: The 24–25 branch sequences are small synthetic benchmarks designed to illustrate behavioral differences rather than full CPU instruction traces.
- **Potential Extensions**: Adding a training threshold $\theta$ to `Perceptron.train()`, testing larger `history_size` values (e.g., 8 or 16) on longer traces, and indexing multiple predictors by simulated program counter (PC) addresses.

---

## 7. Conclusion

The experiments demonstrate the core trade-off between simple state-based predictors and history-based predictors. Across all 121 simulated branches, the **Perceptron** achieved **82.64%** overall accuracy compared to **71.90%** for the **2-bit saturating counter**, excelling particularly on correlated patterns such as `Alternating` (95.83% vs. 50.00%) and `Mixed Pattern` (54.17% vs. 33.33%), while the **2-bit counter** proved more resilient on the short `Loop Pattern` (80.00% vs. 68.00%).
