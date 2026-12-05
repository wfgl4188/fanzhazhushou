# ============================================================
# Bounding-box overlap metrics
# ============================================================

def _normalize_box(box):
    """
    Normalize a bbox to float [x1, y1, x2, y2].
    """

    if box is None or len(box) != 4:
        raise ValueError(
            f"bbox must be [x1, y1, x2, y2]: {box}"
        )

    x1, y1, x2, y2 = [
        float(value) for value in box
    ]

    return [
        min(x1, x2),
        min(y1, y2),
        max(x1, x2),
        max(y1, y2)
    ]


def bbox_area(box):
    """
    Calculate bbox area.
    """

    x1, y1, x2, y2 = _normalize_box(
        box
    )

    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def _box_area(box):
    """
    Backward-compatible internal bbox area helper.
    """

    return bbox_area(
        box
    )


def bbox_center(box):
    """
    Calculate bbox center point as (x, y).
    """

    x1, y1, x2, y2 = _normalize_box(
        box
    )

    return (
        (x1 + x2) / 2.0,
        (y1 + y2) / 2.0
    )


def center_distance(
    box1,
    box2
):
    """
    Calculate Euclidean distance between two bbox centers.
    """

    x1, y1 = bbox_center(
        box1
    )
    x2, y2 = bbox_center(
        box2
    )

    return ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5


def _intersection_area(box1, box2):
    """
    Calculate intersection area between two bboxes.
    """

    x1_a, y1_a, x2_a, y2_a = _normalize_box(
        box1
    )
    x1_b, y1_b, x2_b, y2_b = _normalize_box(
        box2
    )

    x1 = max(x1_a, x1_b)
    y1 = max(y1_a, y1_b)
    x2 = min(x2_a, x2_b)
    y2 = min(y2_a, y2_b)

    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def calculate_iou(
    box1,
    box2
):
    """
    Calculate IoU for two bboxes.

    IoU = intersection_area / union_area
    """

    intersection = _intersection_area(
        box1,
        box2
    )

    union = (
        _box_area(box1)
        + _box_area(box2)
        - intersection
    )

    if union <= 0:
        return 0.0

    return intersection / union


def calculate_coverage(
    trufor_box,
    ocr_box
):
    """
    Calculate text coverage.

    text_coverage = intersection_area / OCR_text_area
    """

    intersection = _intersection_area(
        trufor_box,
        ocr_box
    )

    ocr_area = _box_area(
        ocr_box
    )

    if ocr_area <= 0:
        return 0.0

    return intersection / ocr_area


def calculate_trufor_coverage(
    trufor_box,
    ocr_box
):
    """
    Calculate TruFor-region coverage by an OCR region.

    trufor_coverage = intersection_area / TruFor_box_area
    """

    intersection = _intersection_area(
        trufor_box,
        ocr_box
    )

    trufor_area = _box_area(
        trufor_box
    )

    if trufor_area <= 0:
        return 0.0

    return intersection / trufor_area


def calculate_overlap(
    trufor_box,
    ocr_box
):
    """
    Calculate both IoU and text coverage for one TruFor/OCR pair.
    """

    return {
        "iou": calculate_iou(
            trufor_box,
            ocr_box
        ),
        "text_coverage": calculate_coverage(
            trufor_box,
            ocr_box
        ),
        "trufor_coverage": calculate_trufor_coverage(
            trufor_box,
            ocr_box
        ),
        "center_distance": center_distance(
            trufor_box,
            ocr_box
        )
    }


def calculate_region_overlaps(
    trufor_regions,
    ocr_regions
):
    """
    Calculate all pairwise overlaps for TruFor regions and OCR regions.

    This function only computes metrics. Threshold decisions belong to matcher.py.
    """

    overlaps = []

    for trufor_index, trufor_region in enumerate(
        trufor_regions
    ):
        trufor_box = trufor_region["bbox"]

        for ocr_index, ocr_region in enumerate(
            ocr_regions
        ):
            ocr_box = ocr_region["bbox"]
            overlap = calculate_overlap(
                trufor_box,
                ocr_box
            )

            overlaps.append({
                "trufor_index": trufor_index,
                "ocr_index": ocr_index,
                "trufor_bbox": trufor_box,
                "ocr_bbox": ocr_box,
                "text": ocr_region.get("text", ""),
                "iou": overlap["iou"],
                "text_coverage": overlap["text_coverage"],
                "trufor_coverage": overlap["trufor_coverage"],
                "center_distance": overlap["center_distance"]
            })

    return overlaps


# ============================================================
# Script entry: test IoU and text coverage
# ============================================================

if __name__ == "__main__":
    trufor_box = [
        524,
        667,
        719,
        753
    ]

    ocr_box = [
        499,
        654,
        823,
        729
    ]

    metrics = calculate_overlap(
        trufor_box,
        ocr_box
    )

    print(f"IoU: {metrics['iou']}")
    print(f"text_coverage: {metrics['text_coverage']}")
    print(f"trufor_coverage: {metrics['trufor_coverage']}")
    print(f"center_distance: {metrics['center_distance']}")
