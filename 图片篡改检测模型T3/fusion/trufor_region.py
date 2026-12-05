from pathlib import Path
import sys

import cv2
import numpy as np


# ============================================================
# TruFor npz readers
# ============================================================

def get_trufor_score(npz_path):
    """
    Read the image-level TruFor tampering score from an existing npz file.
    """

    data = np.load(
        str(npz_path)
    )

    if "score" not in data.files:
        raise KeyError(
            f"Missing score in npz: {npz_path}"
        )

    return float(
        np.asarray(data["score"]).item()
    )


def get_trufor_bbox(
    npz_path,
    threshold=0.5,
    min_area=50
):
    """
    Extract anomaly regions from a TruFor localization map.

    Return format:
    [
        {
            "bbox": [x1, y1, x2, y2],
            "area": 123.0
        }
    ]
    """

    data = np.load(
        str(npz_path)
    )

    if "map" not in data.files:
        raise KeyError(
            f"Missing map in npz: {npz_path}"
        )

    heatmap = np.squeeze(
        data["map"]
    )

    if heatmap.ndim != 2:
        raise ValueError(
            f"Unsupported map shape: {heatmap.shape}"
        )

    binary = (
        heatmap > threshold
    ).astype(np.uint8)

    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    boxes = []

    for contour in contours:
        area = cv2.contourArea(
            contour
        )

        if area < min_area:
            continue

        x, y, width, height = cv2.boundingRect(
            contour
        )

        boxes.append({
            "bbox": [
                int(x),
                int(y),
                int(x + width),
                int(y + height)
            ],
            "area": float(area)
        })

    boxes.sort(
        key=lambda item: item["area"],
        reverse=True
    )

    return boxes


# ============================================================
# Script entry: test one TruFor npz file
# ============================================================

if __name__ == "__main__":
    default_npz_path = Path(
        "TruFor/TruFor_train_test/outputs/wx_001_money.jpg.npz"
    )

    npz_path = Path(
        sys.argv[1]
    ) if len(sys.argv) > 1 else default_npz_path

    score = get_trufor_score(
        npz_path
    )

    results = get_trufor_bbox(
        npz_path
    )

    print()
    print("=" * 60)
    print("TruFor npz result")
    print("=" * 60)
    print("npz:", npz_path)
    print("score:", score)
    print("trufor_region_count:", len(results))
    print()

    for item in results:
        print(f"bbox: {item['bbox']}")
        print(f"area: {item['area']}")
        print("-" * 50)
