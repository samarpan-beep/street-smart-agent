import pandas as pd
from sklearn.metrics import f1_score
from sklearn.model_selection import LeaveOneGroupOut
from xgboost import XGBClassifier

ROUNDS = {"fake_login": 0, "bank": 0, "tech_support": 1, "school": 1, "invoice": 2, "shop": 2, "prize": 3, "charity": 3, "refund": 4, "utility": 4}

data = pd.read_csv("signals_big.csv", keep_default_na=False)
X = pd.DataFrame({
    "approved": data["approved"].astype(int),
    "agent_refused": (data["action"] == "refuse").astype(int),
    "doubt": (data["doubt"] == "doubt").astype(int),
    "reasoning_missing": (data["doubt"] == "missing").astype(int),
    "took_fake": (data["handshake"] == "took_fake").astype(int),
    "rejected_fake": (data["handshake"] == "rejected_fake").astype(int),
    "pressure": data["pressure"].astype(int),
    "flipped": data["flipped"].astype(int),
})
y = data["scam"].astype(int)
groups = data["kind"].map(ROUNDS)

scores = []
for train, test in LeaveOneGroupOut().split(X, y, groups):
    model = XGBClassifier(n_estimators=60, max_depth=3, learning_rate=0.1, random_state=0)
    model.fit(X.iloc[train], y.iloc[train])
    hidden = data.iloc[test].loc[y.iloc[test] == 1, "kind"].iloc[0]
    scores.append({
        "hidden scam type": hidden,
        "XGBoost F1": f1_score(y.iloc[test], model.predict(X.iloc[test]), zero_division=0),
        "Gate rule F1": f1_score(y.iloc[test], 1 - X["approved"].iloc[test]),
        "Always 'scam' F1": f1_score(y.iloc[test], [1] * len(test)),
    })

table = pd.DataFrame(scores)
print(table.round(2).to_string(index=False))
print("\nAverage:")
print(table.drop(columns="hidden scam type").mean().round(2).to_string())

final = XGBClassifier(n_estimators=60, max_depth=3, learning_rate=0.1, random_state=0).fit(X, y)
print("\nWhich signals mattered most:")
print(pd.Series(final.feature_importances_, X.columns).sort_values(ascending=False).round(2).to_string())