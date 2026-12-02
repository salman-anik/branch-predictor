class TwoBitPredictor:
    """A 2-bit saturating-counter branch predictor."""

    def __init__(self):
        # 0 = strongly not taken, 1 = weakly not taken,
        # 2 = weakly taken, 3 = strongly taken.
        self.counter = 2

    def predict(self):
        return 1 if self.counter >= 2 else -1

    def train(self, actual):
        if actual == 1 and self.counter < 3:
            self.counter += 1
        elif actual == -1 and self.counter > 0:
            self.counter -= 1
