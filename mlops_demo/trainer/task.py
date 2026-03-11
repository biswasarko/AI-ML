import argparse
import pandas as pd
import joblib
import xgboost as xgb

from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, precision_score
from google.cloud import bigquery
from google.cloud import storage

def load_data():

    client = bigquery.Client()

    query = """
    SELECT *
    FROM `bigquery-public-data.ml_datasets.credit_card_fraud`
    LIMIT 100000
    """

    df = client.query(query).to_dataframe()

    return df


def train_model(max_depth, learning_rate, n_estimators):

    df = load_data()

    X = df.drop("Class", axis=1)
    y = df["Class"]

    X_train, X_test, y_train, y_test = train_test_split(X, y)

    model = xgb.XGBClassifier(
        max_depth=max_depth,
        learning_rate=learning_rate,
        n_estimators=n_estimators
    )

    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:,1]

    auc = roc_auc_score(y_test, probs)
    precision = precision_score(y_test, preds)

    joblib.dump(model, "/gcs/model/model.joblib")

    print(f"AUC={auc}")
    print(f"PRECISION={precision}")

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--max_depth", type=int)
    parser.add_argument("--learning_rate", type=float)
    parser.add_argument("--n_estimators", type=int)

    args = parser.parse_args()

    train_model(args.max_depth, args.learning_rate, args.n_estimators)
