from pathlib import Path
import json, joblib, mlflow
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from src.contracts import RawEcommerceSchema
from sklearn.linear_model import LogisticRegression

RAW = Path("data/raw/ecommerce_events.csv")
OUT = Path("data/processed")
ART = Path("artifacts")
OUT.mkdir(parents=True, exist_ok=True)
ART.mkdir(parents=True, exist_ok=True)

def main():
    raw = pd.read_csv(RAW, parse_dates=["timestamp"])
    validated = RawEcommerceSchema.validate(raw)
    clean = validated.drop_duplicates().copy()
    clean = clean.sort_values("timestamp")

    split_at = int(len(clean) * 0.8)
    train_df, test_df = clean.iloc[:split_at].copy(), clean.iloc[split_at:].copy()

    num = ["price", "user_age"]
    cat = ["category"]

    preprocessor = ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat)
    ])

    x_train = preprocessor.fit_transform(train_df[num + cat])
    x_test = preprocessor.transform(test_df[num + cat])

    y_train = train_df["is_purchased"]
    y_test = test_df["is_purchased"]

    # === ОБУЧЕНИЕ МОДЕЛИ ===
    model = LogisticRegression(random_state=42, class_weight="balanced")
    model.fit(x_train, y_train)
    joblib.dump(model, ART / "model.joblib")
    # ========================

    names = preprocessor.get_feature_names_out()
    train_out = pd.DataFrame(x_train, columns=names)
    test_out = pd.DataFrame(x_test, columns=names)

    train_out["user_id"] = train_df["user_id"].to_numpy()
    train_out["is_purchased"] = train_df["is_purchased"].to_numpy()
    test_out["user_id"] = test_df["user_id"].to_numpy()
    test_out["is_purchased"] = test_df["is_purchased"].to_numpy()

    train_out.to_parquet(OUT / "train.parquet", index=False)
    test_out.to_parquet(OUT / "test.parquet", index=False)
    joblib.dump(preprocessor, ART / "preprocessor.joblib")

    report = {
        "raw_rows": len(raw), "clean_rows": len(clean),
        "train_rows": len(train_out), "test_rows": len(test_out),
        "dropped_rows": len(raw) - len(clean)
    }
    (OUT / "validation_report.json").write_text(json.dumps(report, indent=2))

    mlflow.set_tracking_uri("http://127.0.0.1:5000")
    mlflow.set_experiment("lab4-ecommerce-pipeline")
    with mlflow.start_run():
        mlflow.log_params({"split_strategy": "time_ordered", "train_share": 0.8})
        mlflow.log_metrics(report)
        mlflow.log_artifact(str(OUT / "validation_report.json"))
        mlflow.log_artifact(str(ART / "preprocessor.joblib"))
        mlflow.log_artifact(str(ART / "model.joblib"))  # логируем и модель

if __name__ == "__main__":
    main()