# models/predictor.py
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

MODEL_PATH = "models/rf_predictor.joblib"

def synthesize_history(n=2000, seed=0):
    # fallback synthetic data if no CSV exists
    np.random.seed(seed)
    rows = []
    intersections = ["0_0", "0_1", "0_2"]
    directions = ["north", "east", "south", "west"]
    for i in range(n):
        inter = np.random.choice(intersections)
        for d in directions:
            cur = np.random.poisson(lam=12)
            prev = np.random.poisson(lam=12)
            count_next = max(0, int(cur + np.random.normal(0, 3)))
            avg_speed = max(5, 40 - count_next * 0.5 + np.random.normal(0, 2))
            rows.append({
                "intersection": inter,
                "direction": d,
                "count_prev": prev,
                "count_next_30s": count_next,
                "avg_speed_next_30s": avg_speed
            })
    return pd.DataFrame(rows)

def train_or_load(force_train=False):
    model_file = MODEL_PATH
    if (not force_train) and os.path.exists(model_file):
        print("Loading existing predictor:", model_file)
        return joblib.load(model_file)

    # either load real dataset or synthesize
    dfpath = "data/sample_history.csv"
    if os.path.exists(dfpath):
        df = pd.read_csv(dfpath)
        # create count_prev column by shifting per lane
        df = df.sort_values(["intersection", "lane", "timestamp"])
        df["count_prev"] = df.groupby(["intersection", "lane"])["count_next_30s"].shift(1).fillna(0)
    else:
        df = synthesize_history()

    df = df.fillna(0)

    # Features: previous count + avg_speed
    X = df[["count_prev", "avg_speed_next_30s"]].values
    y = df["count_next_30s"].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=80, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    print("Predictor trained. Test R2:", model.score(X_test, y_test))

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, model_file)
    return model

def predict_counts(model, cur_counts):
    # cur_counts: dict {intersection -> {direction: count_now}}
    # returns predicted next_30s counts in same structure
    preds = {}
    for inter, dmap in cur_counts.items():
        preds[inter] = {}
        for d, c in dmap.items():
            # use current count as proxy for count_prev, assume avg_speed=30
            X = np.array([[c, 30.0]])
            p = model.predict(X)[0]
            preds[inter][d] = max(0, float(p))
    return preds

if __name__ == "__main__":
    m = train_or_load(force_train=True)
    # quick inference example
    cur = {"0_0": {"north": 12, "east": 5, "south": 20, "west": 8}}
    print(predict_counts(m, cur))
