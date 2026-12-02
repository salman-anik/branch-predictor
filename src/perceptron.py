class Perceptron:
    """A simple perceptron branch predictor."""

    def __init__(self, history_size):
        self.weights = [0] * history_size
        self.bias = 0

    def predict(self, history):
        score = self.bias

        for i in range(len(history)):
            score += self.weights[i] * history[i]

        return 1 if score >= 0 else -1

    def train(self, history, actual):
        """Update weights using the actual branch outcome (+1 or -1)."""
        for i in range(len(history)):
            self.weights[i] += actual * history[i]

        self.bias += actual
