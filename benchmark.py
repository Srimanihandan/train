"""Reproduce the synthetic holdout scores without replacing the API model."""
import argparse
import json
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

from train_model import FEATURE_COLS, TARGET_COL, generate_synthetic_data


def export_preview(model):
    # Store only thresholds, child references and leaf values for the browser.
    trees = []
    for estimator in model.estimators_:
        tree = estimator.tree_
        trees.append([
            [int(tree.feature[i]), float(tree.threshold[i]), int(tree.children_left[i]), int(tree.children_right[i])]
            if tree.children_left[i] != -1 else round(float(tree.value[i, 0, 0]), 7)
            for i in range(tree.node_count)
        ])
    out = Path(__file__).with_name("src") / "preview-model.json"
    out.write_text(json.dumps({"features": FEATURE_COLS, "trees": trees}, separators=(",", ":")) + "\n")


def evaluate(export=False):
    frame = generate_synthetic_data(n=5000)
    train, test = train_test_split(frame, test_size=0.2, random_state=42)
    y = test[TARGET_COL]
    baseline = [train[TARGET_COL].median()] * len(test)
    print(f"Training rows {len(train)} / test rows {len(test)}")
    print(f"Training median MAE {mean_absolute_error(y, baseline):.3f}")
    for name, trees, depth in [("API", 200, 12), ("Preview", 8, 4)]:
        model = RandomForestRegressor(n_estimators=trees, max_depth=depth, random_state=42, n_jobs=-1)
        model.fit(train[FEATURE_COLS], train[TARGET_COL])
        predicted = model.predict(test[FEATURE_COLS])
        print(f"{name} MAE {mean_absolute_error(y, predicted):.3f} / R2 {r2_score(y, predicted):.4f}")
        if name == "Preview" and export:
            export_preview(model)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-preview", action="store_true", help="Regenerate the static demo model")
    evaluate(parser.parse_args().export_preview)
