from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import json
import sys
import traceback


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = PROJECT_ROOT / "datasets" / "fraud_dataset"
ORIGINAL_DIR = DATASET_ROOT / "original"
FORGED_DIR = DATASET_ROOT / "forged"
TRUFOR_OUTPUT_DIR = PROJECT_ROOT / "TruFor" / "TruFor_train_test" / "outputs"
RESULT_DIR = PROJECT_ROOT / "experiment_results"
RESULT_PATH = RESULT_DIR / "risk_experiment_results.json"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
CATEGORIES = ["wx", "ali", "chat"]
LABELS = ["original", "forged"]
RISK_LEVELS = ["low", "medium", "high"]
POSITIVE_LEVELS = {"high"}


if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fusion.fraud_rules import calculate_risk
from fusion.fusion_detect import detect_fusion


# ============================================================
# Dataset discovery
# ============================================================

def get_category(image_name):
    """
    Infer category from existing dataset filename prefixes.
    """

    lower_name = image_name.lower()

    if lower_name.startswith("wx_"):
        return "wx"

    if lower_name.startswith("ali_"):
        return "ali"

    if lower_name.startswith("chat_"):
        return "chat"

    return "unknown"


def list_images(folder, label):
    """
    Scan one image folder without modifying images.
    """

    items = []

    for image_path in sorted(folder.iterdir()):
        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        items.append({
            "image_path": image_path,
            "image": image_path.name,
            "category": get_category(image_path.name),
            "label": label,
            "npz_path": TRUFOR_OUTPUT_DIR / f"{image_path.name}.npz"
        })

    return items


def discover_items():
    """
    Discover all current original and forged images from actual folders.
    """

    items = []
    items.extend(list_images(ORIGINAL_DIR, "original"))
    items.extend(list_images(FORGED_DIR, "forged"))
    return items


# ============================================================
# Per-image risk experiment
# ============================================================

def missing_npz_result(item):
    """
    Build result for an image whose TruFor npz is missing.
    """

    return {
        "image": item["image"],
        "category": item["category"],
        "label": item["label"],
        "npz": str(item["npz_path"].relative_to(PROJECT_ROOT)),
        "status": "missing_npz",
        "trufor_score": None,
        "trufor_region_count": None,
        "ocr_count": None,
        "matched_region_count": None,
        "amount_hit": None,
        "risk_score": None,
        "risk_level": None,
        "evidence": []
    }


def run_one_item(item):
    """
    Run existing Fusion detection, then calculate rule-based risk.
    """

    if not item["npz_path"].exists():
        return missing_npz_result(item)

    try:
        fusion_result = detect_fusion(
            item["image_path"],
            item["npz_path"]
        )
        risk_result = calculate_risk(
            fusion_result
        )

        return {
            "image": item["image"],
            "category": item["category"],
            "label": item["label"],
            "npz": str(item["npz_path"].relative_to(PROJECT_ROOT)),
            "status": "ok",
            "trufor_score": fusion_result["trufor_score"],
            "trufor_region_count": fusion_result["trufor_region_count"],
            "ocr_count": fusion_result["ocr_count"],
            "matched_region_count": fusion_result["matched_region_count"],
            "amount_hit": risk_result["amount_hit"],
            "risk_score": risk_result["risk_score"],
            "risk_level": risk_result["risk_level"],
            "evidence": risk_result["evidence"]
        }

    except Exception as exc:
        return {
            "image": item["image"],
            "category": item["category"],
            "label": item["label"],
            "npz": str(item["npz_path"].relative_to(PROJECT_ROOT)),
            "status": "error",
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "trufor_score": None,
            "trufor_region_count": None,
            "ocr_count": None,
            "matched_region_count": None,
            "amount_hit": None,
            "risk_score": None,
            "risk_level": None,
            "evidence": []
        }


# ============================================================
# Summary metrics
# ============================================================

def mean(values):
    """
    Average numeric values. Return None when empty.
    """

    values = [value for value in values if isinstance(value, (int, float))]
    if not values:
        return None
    return sum(values) / len(values)


def rounded(value, digits=6):
    """
    Round a number while preserving None.
    """

    if value is None:
        return None
    return round(value, digits)


def ok_results(results):
    """
    Keep only images that completed full Fusion and risk calculation.
    """

    return [row for row in results if row.get("status") == "ok"]


def build_label_summary(results):
    """
    Summarize risk-level distribution and average score by original/forged.
    """

    summary = {}
    completed = ok_results(results)

    for label in LABELS:
        rows = [row for row in completed if row.get("label") == label]
        level_counts = Counter(row.get("risk_level") for row in rows)
        summary[label] = {
            "ok_count": len(rows),
            "low_count": level_counts.get("low", 0),
            "medium_count": level_counts.get("medium", 0),
            "high_count": level_counts.get("high", 0),
            "avg_risk_score": rounded(mean(row.get("risk_score") for row in rows))
        }

    return summary


def build_confusion_metrics(results):
    """
    Calculate basic classification metrics with forged as positive.

    The current rule treats high risk as predicted positive.
    """

    tp = tn = fp = fn = 0

    for row in ok_results(results):
        actual_positive = row.get("label") == "forged"
        predicted_positive = row.get("risk_level") in POSITIVE_LEVELS

        if actual_positive and predicted_positive:
            tp += 1
        elif not actual_positive and not predicted_positive:
            tn += 1
        elif not actual_positive and predicted_positive:
            fp += 1
        elif actual_positive and not predicted_positive:
            fn += 1

    total = tp + tn + fp + fn
    accuracy = (tp + tn) / total if total else None
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * precision * recall / (precision + recall) if precision is not None and recall is not None and precision + recall else None

    return {
        "positive_label": "forged",
        "predicted_positive_rule": "risk_level == high",
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "Accuracy": rounded(accuracy),
        "Precision": rounded(precision),
        "Recall": rounded(recall),
        "F1": rounded(f1),
        "caution": "Only a small-sample validation on the current 16 images; do not report this as final system accuracy."
    }


def build_category_summary(results):
    """
    Summarize risk score and risk levels by category and label.
    """

    completed = ok_results(results)
    summary = {}

    for category in CATEGORIES:
        summary[category] = {}

        for label in LABELS:
            rows = [
                row for row in completed
                if row.get("category") == category and row.get("label") == label
            ]
            level_counts = Counter(row.get("risk_level") for row in rows)
            summary[category][label] = {
                "ok_count": len(rows),
                "low_count": level_counts.get("low", 0),
                "medium_count": level_counts.get("medium", 0),
                "high_count": level_counts.get("high", 0),
                "avg_risk_score": rounded(mean(row.get("risk_score") for row in rows)),
                "sample_note": "sample_insufficient" if len(rows) < 2 else ""
            }

    return summary


def build_amount_summary(results):
    """
    Count amount_hit and amount_hit + high risk by label.
    """

    summary = {}
    completed = ok_results(results)

    for label in LABELS:
        rows = [row for row in completed if row.get("label") == label]
        amount_rows = [row for row in rows if row.get("amount_hit") is True]
        amount_high_rows = [row for row in amount_rows if row.get("risk_level") == "high"]
        summary[label] = {
            "amount_hit_true_count": len(amount_rows),
            "amount_hit_and_high_count": len(amount_high_rows),
            "amount_hit_images": [row["image"] for row in amount_rows],
            "amount_hit_and_high_images": [row["image"] for row in amount_high_rows]
        }

    return summary


def build_error_lists(results):
    """
    List original high false positives and forged low false negatives.
    """

    completed = ok_results(results)
    original_high = [
        row for row in completed
        if row.get("label") == "original" and row.get("risk_level") == "high"
    ]
    forged_low = [
        row for row in completed
        if row.get("label") == "forged" and row.get("risk_level") == "low"
    ]

    return {
        "original_high": [
            {
                "image": row["image"],
                "category": row["category"],
                "risk_score": row["risk_score"],
                "evidence": row["evidence"]
            }
            for row in original_high
        ],
        "forged_low": [
            {
                "image": row["image"],
                "category": row["category"],
                "risk_score": row["risk_score"],
                "evidence": row["evidence"]
            }
            for row in forged_low
        ]
    }


def build_summary(items, results):
    """
    Build full risk experiment summary.
    """

    status_counts = Counter(row.get("status") for row in results)
    missing_npz = [row for row in results if row.get("status") == "missing_npz"]

    return {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "total_images": len(items),
        "completed_full_fusion_count": status_counts.get("ok", 0),
        "missing_npz_count": status_counts.get("missing_npz", 0),
        "error_count": status_counts.get("error", 0),
        "missing_npz_images": [row["image"] for row in missing_npz],
        "label_summary": build_label_summary(results),
        "confusion_metrics": build_confusion_metrics(results),
        "category_summary": build_category_summary(results),
        "amount_hit_summary": build_amount_summary(results),
        "error_lists": build_error_lists(results),
        "caution": "Current metrics are from only 16 images and should be treated as a small-sample rule experiment, not final system accuracy."
    }


# ============================================================
# Experiment runner
# ============================================================

def run_risk_experiment():
    """
    Run full Fusion and risk scoring on all discovered images.
    """

    items = discover_items()
    results = []

    for index, item in enumerate(items, start=1):
        print(f"[{index}/{len(items)}] {item['label']} {item['category']} {item['image']}")
        result = run_one_item(item)
        results.append(result)
        print(
            f"    status={result['status']} "
            f"risk_score={result['risk_score']} "
            f"risk_level={result['risk_level']} "
            f"amount_hit={result['amount_hit']}"
        )

    report = {
        "summary": build_summary(items, results),
        "results": results
    }

    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    return report


# ============================================================
# Terminal output
# ============================================================

def format_value(value):
    """
    Format table values.
    """

    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def print_table(headers, rows):
    """
    Print a fixed-width table.
    """

    widths = [len(str(header)) for header in headers]
    for row in rows:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(str(value)))

    print(" | ".join(str(header).ljust(widths[idx]) for idx, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(str(value).ljust(widths[idx]) for idx, value in enumerate(row)))


def print_summary(report):
    """
    Print concise experiment tables.
    """

    summary = report["summary"]
    print()
    print("=== Full Fusion Completion ===")
    print_table(
        ["total", "completed", "missing_npz", "error"],
        [[summary["total_images"], summary["completed_full_fusion_count"], summary["missing_npz_count"], summary["error_count"]]]
    )

    print()
    print("=== Risk Distribution By Label ===")
    print_table(
        ["label", "ok", "low", "medium", "high", "avg_score"],
        [
            [
                label,
                summary["label_summary"][label]["ok_count"],
                summary["label_summary"][label]["low_count"],
                summary["label_summary"][label]["medium_count"],
                summary["label_summary"][label]["high_count"],
                format_value(summary["label_summary"][label]["avg_risk_score"])
            ]
            for label in LABELS
        ]
    )

    print()
    print("=== Classification Metrics ===")
    metrics = summary["confusion_metrics"]
    print_table(
        ["TP", "TN", "FP", "FN", "Accuracy", "Precision", "Recall", "F1"],
        [[metrics["TP"], metrics["TN"], metrics["FP"], metrics["FN"], format_value(metrics["Accuracy"]), format_value(metrics["Precision"]), format_value(metrics["Recall"]), format_value(metrics["F1"])]])

    print()
    print("=== Amount Hit Summary ===")
    print_table(
        ["label", "amount_hit", "amount_hit_and_high", "images"],
        [
            [
                label,
                summary["amount_hit_summary"][label]["amount_hit_true_count"],
                summary["amount_hit_summary"][label]["amount_hit_and_high_count"],
                ", ".join(summary["amount_hit_summary"][label]["amount_hit_images"]) or "-"
            ]
            for label in LABELS
        ]
    )

    print()
    print("=== Category Summary ===")
    rows = []
    for category in CATEGORIES:
        for label in LABELS:
            item = summary["category_summary"][category][label]
            rows.append([
                category,
                label,
                item["ok_count"],
                item["low_count"],
                item["medium_count"],
                item["high_count"],
                format_value(item["avg_risk_score"]),
                item["sample_note"] or "-"
            ])
    print_table(["category", "label", "ok", "low", "medium", "high", "avg_score", "note"], rows)

    print()
    print("=== Error Lists ===")
    errors = summary["error_lists"]
    print("original_high:", ", ".join(item["image"] for item in errors["original_high"]) or "none")
    print("forged_low:", ", ".join(item["image"] for item in errors["forged_low"]) or "none")
    print()
    print("caution:", summary["caution"])
    print("result_file:", RESULT_PATH)


if __name__ == "__main__":
    experiment_report = run_risk_experiment()
    print_summary(experiment_report)
