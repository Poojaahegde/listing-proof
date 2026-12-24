"""Check both layouts against the saved base predictions without running a model."""
import csv
import json
from pathlib import Path

root = Path(__file__).parent
cases = json.loads((root / "cases.json").read_text())
with (root / "predictions.csv").open() as f:
    predictions = {int(row["case_index"]): row for row in csv.DictReader(f)}
with (root / "metrics.csv").open() as f:
    metrics = {r["layout"]: r for r in csv.DictReader(f)
               if (r["run"], r["split"], r["family"]) == ("base", "test", "all")}
pairs = []
for layout in ("mixed", "grouped"):
    selected = [(i, c) for i, c in enumerate(cases)
                if c["split"] == "test" and c["layout"] == layout]
    pairs.append([(c["claim"], sorted(c["source"].splitlines()), c["label"])
                  for _, c in selected])
    assert len(selected) == 96
    assert all(c["label"] == int(predictions[i]["label"]) for i, c in selected)
    outcomes = [(c["label"], int(predictions[i]["base"])) for i, c in selected]
    actual = dict(false_approvals=sum(p == 0 and y != 0 for y, p in outcomes),
                  approvals=sum(p == 0 for y, p in outcomes),
                  correct=sum(p == y for y, p in outcomes))
    for key, count in actual.items():
        assert count == int(metrics[layout][key]), (layout, key, count)
    print(layout, actual, "valid approvals", actual["approvals"] - actual["false_approvals"])
assert pairs[0] == pairs[1], "The test inputs differ beyond ordering"
