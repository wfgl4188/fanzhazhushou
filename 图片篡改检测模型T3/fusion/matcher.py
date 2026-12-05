try:
    from .iou_match import calculate_region_overlaps
except ImportError:
    from iou_match import calculate_region_overlaps


MIN_TRUFOR_COVERAGE = 0.60


# ============================================================
# TruFor + OCR region matcher
# ============================================================

def _normalize_box(box):
    """
    Normalize a bbox to float [x1, y1, x2, y2].
    """

    x1, y1, x2, y2 = [
        float(value) for value in box
    ]

    return [
        min(x1, x2),
        min(y1, y2),
        max(x1, x2),
        max(y1, y2)
    ]


def _box_size(box):
    """
    Return bbox width and height.
    """

    x1, y1, x2, y2 = _normalize_box(
        box
    )

    return (
        max(0.0, x2 - x1),
        max(0.0, y2 - y1)
    )


def _box_center(box):
    """
    Return bbox center point.
    """

    x1, y1, x2, y2 = _normalize_box(
        box
    )

    return (
        (x1 + x2) / 2.0,
        (y1 + y2) / 2.0
    )


def _center_inside_box(center, box):
    """
    Check whether a center point is inside a bbox.
    """

    x, y = center
    x1, y1, x2, y2 = _normalize_box(
        box
    )

    return x1 <= x <= x2 and y1 <= y <= y2


def _ocr_center_distance_limit(ocr_box):
    """
    Return a scale-aware center-distance limit for containment matching.
    """

    width, height = _box_size(
        ocr_box
    )

    return ((width ** 2 + height ** 2) ** 0.5) / 2.0


def _has_intersection(overlap):
    """
    Check whether the two boxes actually intersect.
    """

    return overlap.get(
        "trufor_coverage",
        0.0
    ) > 0.0


def _containment_type(overlap):
    """
    Classify geometric containment for a TruFor/OCR pair.
    """

    trufor_box = overlap["trufor_bbox"]
    ocr_box = overlap["ocr_bbox"]
    trufor_center = _box_center(
        trufor_box
    )
    center_inside_ocr = _center_inside_box(
        trufor_center,
        ocr_box
    )
    center_distance = overlap.get(
        "center_distance",
        0.0
    )
    distance_limit = _ocr_center_distance_limit(
        ocr_box
    )

    if (
        overlap.get("trufor_coverage", 0.0) >= MIN_TRUFOR_COVERAGE
        and center_inside_ocr
        and _has_intersection(overlap)
        and center_distance <= distance_limit + 1e-6
    ):
        return "trufor_inside_ocr"

    if _has_intersection(overlap):
        return "partial_overlap"

    return "none"


def _is_containment_match(overlap):
    """
    Decide whether containment-aware geometry is sufficient for a match.
    """

    return _containment_type(overlap) == "trufor_inside_ocr"

def match_regions(
    trufor_regions,
    ocr_regions,
    min_text_coverage=0.30,
    min_iou=0.10
):
    """
    Match TruFor anomaly regions with OCR text regions.

    Default rule:
    iou >= 0.10 OR text_coverage >= 0.30 OR trufor_coverage >= 0.60
    OR containment-aware TruFor-inside-OCR geometry.

    This function only performs region matching. It does not decide fraud risk.
    """

    overlaps = calculate_region_overlaps(
        trufor_regions,
        ocr_regions
    )

    matches = []

    for overlap in overlaps:
        containment = _containment_type(
            overlap
        )
        is_matched = (
            overlap["iou"] >= min_iou
            or overlap["text_coverage"] >= min_text_coverage
            or overlap["trufor_coverage"] >= MIN_TRUFOR_COVERAGE
            or _is_containment_match(overlap)
        )

        if not is_matched:
            continue

        matches.append({
            "trufor_bbox": overlap["trufor_bbox"],
            "ocr_bbox": overlap["ocr_bbox"],
            "text": overlap["text"],
            "iou": overlap["iou"],
            "text_coverage": overlap["text_coverage"],
            "trufor_coverage": overlap["trufor_coverage"],
            "center_distance": overlap["center_distance"],
            "containment": containment
        })

    matches.sort(
        key=lambda item: (
            item["trufor_coverage"],
            item["text_coverage"],
            item["iou"]
        ),
        reverse=True
    )

    return {
        "matched": len(matches) > 0,
        "matches": matches
    }


# ============================================================
# Script entry: test region matching
# ============================================================

if __name__ == "__main__":
    trufor_regions = [
        {
            "bbox": [524, 667, 719, 753],
            "area": 12000.0
        },
        {
            "bbox": [20, 20, 80, 80],
            "area": 3600.0
        }
    ]

    ocr_regions = [
        {
            "text": "amount text",
            "bbox": [499, 654, 823, 729],
            "score": 0.9349
        }
    ]

    result = match_regions(
        trufor_regions,
        ocr_regions
    )

    print("matched:", result["matched"])
    print("matches:")

    for item in result["matches"]:
        print(item)
