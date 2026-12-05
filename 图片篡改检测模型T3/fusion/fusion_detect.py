from pathlib import Path
import json
import sys

try:
    from .field_classifier import classify_ocr_results
    from .matcher import match_regions
    from .ocr_detect import detect_text
    from .trufor_region import get_trufor_bbox, get_trufor_score
except ImportError:
    from field_classifier import classify_ocr_results
    from matcher import match_regions
    from ocr_detect import detect_text
    from trufor_region import get_trufor_bbox, get_trufor_score


# ============================================================
# Unified TruFor + OCR + region-matching entrypoint
# ============================================================

def _bbox_key(bbox):
    """
    Build a stable key for matching OCR bbox data back to matcher results.
    """

    return tuple(
        round(float(value), 4) for value in bbox
    )


def _build_ocr_field_lookup(classified_ocr_regions):
    """
    Build a lookup from OCR text and bbox to classified field data.
    """

    lookup = {}

    for item in classified_ocr_regions:
        key = (
            item.get("text", ""),
            _bbox_key(item.get("bbox", []))
        )
        lookup[key] = item

    return lookup


def _attach_field_info_to_matches(matches, classified_ocr_regions):
    """
    Add field_type and field_confidence to matcher output.
    """

    ocr_field_lookup = _build_ocr_field_lookup(
        classified_ocr_regions
    )
    enriched_matches = []

    for match in matches:
        enriched_match = dict(
            match
        )
        key = (
            enriched_match.get("text", ""),
            _bbox_key(enriched_match.get("ocr_bbox", []))
        )
        ocr_field = ocr_field_lookup.get(
            key
        )

        if ocr_field is None:
            enriched_match["field_type"] = "other"
            enriched_match["field_confidence"] = 0
        else:
            enriched_match["field_type"] = ocr_field.get(
                "field_type",
                "other"
            )
            enriched_match["field_confidence"] = ocr_field.get(
                "field_confidence",
                0
            )

        enriched_matches.append(
            enriched_match
        )

    return enriched_matches


def detect_fusion(
    image_path,
    npz_path,
    trufor_threshold=0.5,
    min_area=50,
    min_text_coverage=0.30,
    min_iou=0.10
):
    """
    Run fusion detection for one image and its corresponding TruFor npz.

    Steps:
    1. Detect OCR text regions.
    2. Read the TruFor image-level score.
    3. Extract TruFor anomaly regions from the localization map.
    4. Match anomaly regions against OCR text regions.
    5. Classify OCR fields and attach them to matched regions.

    This function only returns image tampering fusion results. It does not
    decide fraud risk.
    """

    image_path = Path(
        image_path
    )
    npz_path = Path(
        npz_path
    )

    ocr_regions = detect_text(
        image_path
    )

    trufor_score = get_trufor_score(
        npz_path
    )

    trufor_regions = get_trufor_bbox(
        npz_path,
        threshold=trufor_threshold,
        min_area=min_area
    )

    match_result = match_regions(
        trufor_regions,
        ocr_regions,
        min_text_coverage=min_text_coverage,
        min_iou=min_iou
    )

    classified_ocr_regions = classify_ocr_results(
        ocr_regions
    )

    matches = _attach_field_info_to_matches(
        match_result["matches"],
        classified_ocr_regions
    )

    return {
        "image": image_path.name,
        "trufor_score": trufor_score,
        "ocr_count": len(ocr_regions),
        "trufor_region_count": len(trufor_regions),
        "matched_region_count": len(matches),
        "matches": matches
    }


# ============================================================
# Script entry: test full fusion detection
# ============================================================

if __name__ == "__main__":
    default_image_path = Path(
        "datasets/fraud_dataset/forged/wx_001_money.jpg"
    )
    default_npz_path = Path(
        "TruFor/TruFor_train_test/outputs/wx_001_money.jpg.npz"
    )

    image_path = Path(
        sys.argv[1]
    ) if len(sys.argv) > 1 else default_image_path

    npz_path = Path(
        sys.argv[2]
    ) if len(sys.argv) > 2 else default_npz_path

    result = detect_fusion(
        image_path,
        npz_path
    )

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        )
    )
