import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score


class FailurePredictor:
    """Reproducible demonstration classifier trained on synthetic telemetry."""

    def __init__(self):
        rng = np.random.default_rng(42)
        n = 3000
        temperature = rng.normal(68, 18, n).clip(25, 140)
        vibration = rng.gamma(2.0, 2.0, n).clip(0.1, 30)
        hours = rng.uniform(100, 18000, n)
        service_age = rng.uniform(0, 600, n)
        score = (temperature - 75) / 22 + (vibration - 5) / 4 + (hours - 9000) / 10000 + (service_age - 180) / 240
        labels = (rng.random(n) < 1 / (1 + np.exp(-score))).astype(int)
        x = np.column_stack([temperature, vibration, hours, service_age])
        x_train, x_test, y_train, y_test = train_test_split(
            x, labels, test_size=0.2, random_state=42, stratify=labels
        )
        self.model = RandomForestClassifier(
            n_estimators=160, max_depth=9, min_samples_leaf=4,
            random_state=42, class_weight="balanced"
        )
        self.model.fit(x_train, y_train)
        predictions = self.model.predict(x_test)
        self.metrics = {
            "accuracy": float(accuracy_score(y_test, predictions)),
            "precision": float(precision_score(y_test, predictions, zero_division=0)),
            "recall": float(recall_score(y_test, predictions, zero_division=0)),
            "f1_score": float(f1_score(y_test, predictions, zero_division=0)),
            "confusion_matrix": confusion_matrix(y_test, predictions, labels=[0, 1]).tolist(),
        }

    @property
    def validation_accuracy(self):
        return self.metrics["accuracy"]

    def predict(self, asset):
        x = [[asset["temperature_c"], asset["vibration_mm_s"],
              asset["operating_hours"], asset["last_service_days"]]]
        return float(self.model.predict_proba(x)[0][1])


predictor = FailurePredictor()
