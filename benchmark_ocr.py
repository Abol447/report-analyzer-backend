"""Repeatable exact-field benchmark. Reference data is never used by the OCR."""
import argparse
import json
from pathlib import Path

from app.services.processing.image_extractor import ImageExtractor
from app.services.processing.table_ocr import TableOCR, normalize_name, report_rows


def evaluate(expected, actual):
    denominator = max(len(expected), len(actual))
    counts = dict.fromkeys(("subject_name", "score", "credits", "complete_row"), 0)
    errors = []
    for index in range(denominator):
        reference = expected[index] if index < len(expected) else {}
        prediction = actual[index] if index < len(actual) else {}
        matched = {}
        for field in ("subject_name", "score", "credits"):
            left, right = reference.get(field), prediction.get(field)
            matched[field] = left is not None and right is not None and (
                normalize_name(left) == normalize_name(right) if field == "subject_name" else left == right
            )
            counts[field] += int(matched[field])
        counts["complete_row"] += int(all(matched.values()))
        if not all(matched.values()):
            errors.append({"row": index + 1, "expected": reference,
                           "actual": {key: prediction.get(key) for key in matched},
                           "incorrect_fields": [key for key, value in matched.items() if not value]})
    return {"reference_rows": len(expected), "predicted_rows": len(actual),
            "correct": counts,
            "accuracy_percent": {key: round(value * 100 / denominator, 2) if denominator else 0 for key, value in counts.items()},
            "errors": errors}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", default="tests/fixtures/report_reference.json")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", default="uploads/ocr_results/accuracy_report.json")
    parser.add_argument("--result-output", default="uploads/ocr_results/table_results.json")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    reference = json.loads(Path(args.reference).read_text(encoding="utf-8-sig"))
    extractor = TableOCR(ImageExtractor())
    runs = []
    for iteration in range(args.repeats):
        result = extractor.run(reference["image"])
        metrics = evaluate(reference["rows"], result["rows"])
        runs.append(metrics)
        print(json.dumps({"run": iteration + 1, **metrics}, ensure_ascii=True), flush=True)
    report = {"scope": reference["scope"], "image": reference["image"],
              "score_column": "final_grade", "subject_metric": "subject identity without level suffix",
              "runs": runs, "minimum_complete_row_accuracy": min(x["accuracy_percent"]["complete_row"] for x in runs)}
    for destination, data in ((args.output, report), (args.result_output, report_rows(result))):
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    if report["minimum_complete_row_accuracy"] < 80:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
