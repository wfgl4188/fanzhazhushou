from collections import Counter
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
RESULT_PATH = RESULT_DIR / "fusion_batch_results.json"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# Make project modules importable when this script is run from tools/ or root.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fusion.fusion_detect import detect_fusion


# ============================================================
# Dataset discovery
# ============================================================

def get_image_category(image_name):
    """
    Infer the current experiment category from the existing file prefix.
    """

    lower_name = image_name.lower()

    if lower_name.startswith("wx_"):
        return "wechat"

    if lower_name.startswith("ali_"):
        return "alipay"

    if lower_name.startswith("chat_"):
        return "chat"

    return "unknown"


def list_images(image_dir, split_name):
    """
    List image files from one dataset split without modifying them.
    """

    images = []

    for image_path in sorted(image_dir.iterdir()):
        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        images.append({
            "image_path": image_path,
            "image": image_path.name,
            "category": get_image_category(image_path.name),
            "split": split_name,
            "npz_path": TRUFOR_OUTPUT_DIR / f"{image_path.name}.npz"
        })

    return images


def discover_experiment_items():
    """
    Discover original and forged images from the actual dataset folders.
    """

    items = []
    items.extend(
        list_images(
            ORIGINAL_DIR,
            "original"
        )
    )
    items.extend(
        list_images(
            FORGED_DIR,
            "forged"
        )
    )

    return items


# ============================================================
# Fusion batch execution
# ============================================================

def build_missing_npz_result(item):
    """
    Return a result row for an image whose corresponding TruFor npz is missing.
    """

    return {
        "image": item["image"],
        "category": item["category"],
        "split": item["split"],
        "npz": str(item["npz_path"].relative_to(PROJECT_ROOT)),
        "status": "missing_npz",
        "trufor_score": None,
        "trufor_region_count": None,
        "ocr_count": None,
        "matched_region_count": None,
        "matches": []
    }


def run_one_item(item):
    """
    Run existing fusion_detect.py logic for one image/npz pair.
    """

    if not item["npz_path"].exists():
        return build_missing_npz_result(
            item
        )

    try:
        fusion_result = detect_fusion(
            item["image_path"],
            item["npz_path"]
        )

        return {
            "image": item["image"],
            "category": item["category"],
            "split": item["split"],
            "npz": str(item["npz_path"].relative_to(PROJECT_ROOT)),
            "status": "ok",
            "trufor_score": fusion_result["trufor_score"],
            "trufor_region_count": fusion_result["trufor_region_count"],
            "ocr_count": fusion_result["ocr_count"],
            "matched_region_count": fusion_result["matched_region_count"],
            "matches": fusion_result["matches"]
        }

    except Exception as exc:
        return {
            "image": item["image"],
            "category": item["category"],
            "split": item["split"],
            "npz": str(item["npz_path"].relative_to(PROJECT_ROOT)),
            "status": "error",
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "trufor_score": None,
            "trufor_region_count": None,
            "ocr_count": None,
            "matched_region_count": None,
            "matches": []
        }


def build_summary(items, results):
    """
    Build image counts and npz completeness information for the experiment.
    """

    image_counts_by_category = Counter(
        item["category"] for item in items
    )
    image_counts_by_split = Counter(
        item["split"] for item in items
    )
    missing_npz = [
        {
            "image": item["image"],
            "category": item["category"],
            "split": item["split"],
            "expected_npz": str(item["npz_path"].relative_to(PROJECT_ROOT))
        }
        for item in items
        if not item["npz_path"].exists()
    ]
    status_counts = Counter(
        result["status"] for result in results
    )

    return {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "total_images": len(items),
        "image_counts_by_category": dict(image_counts_by_category),
        "image_counts_by_split": dict(image_counts_by_split),
        "npz_complete": len(missing_npz) == 0,
        "missing_npz_count": len(missing_npz),
        "missing_npz": missing_npz,
        "status_counts": dict(status_counts)
    }


def run_batch_experiment():
    """
    Run the full batch experiment and write one JSON result file.
    """

    items = discover_experiment_items()
    results = []

    for index, item in enumerate(
        items,
        start=1
    ):
        print(
            f"[{index}/{len(items)}] {item['split']} "
            f"{item['category']} {item['image']}"
        )

        result = run_one_item(
            item
        )
        results.append(
            result
        )

        print(
            f"    status={result['status']} "
            f"trufor_regions={result['trufor_region_count']} "
            f"ocr_count={result['ocr_count']} "
            f"matched={result['matched_region_count']}"
        )

    report = {
        "summary": build_summary(
            items,
            results
        ),
        "results": results
    }

    RESULT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )
    RESULT_PATH.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    return report


# ============================================================
# Script entry
# ============================================================

if __name__ == "__main__":
    report = run_batch_experiment()

    print()
    print("=" * 60)
    print("Fusion batch experiment finished")
    print("=" * 60)
    print("result_file:", RESULT_PATH)
    print("summary:")
    print(
        json.dumps(
            report["summary"],
            ensure_ascii=False,
            indent=4
        )
    )
