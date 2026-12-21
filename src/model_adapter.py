import joblib
import pandas as pd
from pathlib import Path


class ModelAdapter:
    version = "logreg-v1"

    def __init__(self):
        base = Path(__file__).resolve().parent.parent
        self.preprocessor = joblib.load(base / "artifacts" / "preprocessor.joblib")
        self.model = joblib.load(base / "models" / "model.joblib")

    def predict_probability(self, req) -> float:
        df = pd.DataFrame([{
            "price": req.price,
            "user_age": req.user_age,
            "category": req.category,
        }])
        X = self.preprocessor.transform(df)
        prob = self.model.predict_proba(X)[0, 1]
        return float(prob)