import json


LOW = "low"
MEDIUM = "medium"
HIGH = "high"
KEY_FIELDS = ("amount", "time", "person", "transaction_id", "remark")
STRONG_IOU_THRESHOLD = 0.30
STRONG_TEXT_COVERAGE_THRESHOLD = 0.50
STRONG_TRUFOR_COVERAGE_THRESHOLD = 0.60
TRUFOR_INSIDE_OCR = "trufor_inside_ocr"


def _matches(result):
    """
    Read matched regions from a fusion_detect.py result.
    """

    items = result.get("matches", [])
    return items if isinstance(items, list) else []


def _count(result, key, fallback=0):
    """
    Read a non-negative integer count from fusion result data.
    """

    value = result.get(key, fallback)
    return value if isinstance(value, int) and value >= 0 else fallback


def _field_matches(matches, field_type):
    """
    Return all matched regions that belong to one field type.
    """

    return [match for match in matches if match.get("field_type") == field_type]


def _is_strong_match(match):
    """
    Treat a key-field match as strong when either overlap metric is high.
    """

    iou = match.get("iou")
    coverage = match.get("text_coverage")
    return (
        isinstance(iou, (int, float)) and iou >= STRONG_IOU_THRESHOLD
    ) or (
        isinstance(coverage, (int, float))
        and coverage >= STRONG_TEXT_COVERAGE_THRESHOLD
    )


def _is_containment_match(match):
    """
    Treat a key-field match as covered when TruFor is inside OCR text area.
    """

    trufor_coverage = match.get("trufor_coverage")
    return (
        match.get("field_type") in KEY_FIELDS
        and isinstance(trufor_coverage, (int, float))
        and trufor_coverage >= STRONG_TRUFOR_COVERAGE_THRESHOLD
        and match.get("containment") == TRUFOR_INSIDE_OCR
    )


def _key_field_matches(matches):
    """
    Keep only matches that belong to supported sensitive fields.
    """

    return [
        match for match in matches
        if match.get("field_type") in KEY_FIELDS
    ]


def calculate_risk(fusion_result: dict) -> dict:
    """
    Calculate rule-based risk from an existing fusion_detect.py result.

    The score uses only Fusion output. It does not call OCR, TruFor, npz
    readers, matching code, large models, or training code.
    """

    matches = _matches(fusion_result)
    matched_count = _count(
        fusion_result,
        "matched_region_count",
        len(matches)
    )
    trufor_count = _count(
        fusion_result,
        "trufor_region_count",
        0
    )
    amount_hit = bool(_field_matches(matches, "amount"))
    key_matches = _key_field_matches(matches)
    strong_key_matches = [
        match for match in key_matches
        if _is_strong_match(match)
    ]
    containment_key_matches = [
        match for match in key_matches
        if _is_containment_match(match)
    ]
    key_field_types = {
        match.get("field_type")
        for match in key_matches
    }
    containment_field_types = {
        match.get("field_type")
        for match in containment_key_matches
    }
    score = 0
    evidence = []

    if matched_count > 0:
        score += 30
        evidence.append("\u68c0\u6d4b\u5230TruFor\u5f02\u5e38\u533a\u57df\u4e0eOCR\u5339\u914d")

    if matched_count >= 2:
        score += 10
        evidence.append("\u68c0\u6d4b\u5230\u591a\u4e2a\u5f02\u5e38\u5339\u914d\u533a\u57df")

    if trufor_count >= 4:
        score += 5
        evidence.append("TruFor\u5f02\u5e38\u533a\u57df\u6570\u91cf\u8f83\u591a")

    for field_type in sorted(key_field_types):
        field_matches = _field_matches(matches, field_type)
        if any(_is_strong_match(match) for match in field_matches):
            score += 35
            evidence.append(
                f"\u5f02\u5e38\u533a\u57df\u5f3a\u91cd\u5408\u5173\u952e\u5b57\u6bb5: {field_type}"
            )
        else:
            score += 10
            evidence.append(
                f"\u5f02\u5e38\u533a\u57df\u5f31\u5339\u914d\u5173\u952e\u5b57\u6bb5: {field_type}"
            )

        if any(_is_containment_match(match) for match in field_matches):
            score += 25
            evidence.append(
                "containment\u5339\u914d"
            )
            evidence.append(
                f"{field_type}\u5b57\u6bb5\u88abTruFor\u533a\u57df\u8986\u76d6"
            )

            if field_type == "amount":
                score += 10
                evidence.append(
                    "amount\u5b57\u6bb5\u5f02\u5e38\u8986\u76d6\u52a0\u6743"
                )

    if len(key_field_types) >= 2:
        score += 10
        evidence.append("\u5339\u914d\u4e86\u591a\u79cd\u5173\u952e\u5b57\u6bb5")

    if len(containment_field_types) >= 2:
        score += 10
        evidence.append("\u591a\u4e2a\u5173\u952e\u5b57\u6bb5containment\u547d\u4e2d")

    score = max(0, min(100, score))
    if key_matches and not strong_key_matches and not containment_key_matches:
        score = min(score, 59)

    if strong_key_matches or (containment_key_matches and score >= 60):
        risk_level = HIGH
    elif matched_count > 0:
        risk_level = MEDIUM
    else:
        risk_level = LOW

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "evidence": evidence,
        "amount_hit": amount_hit,
        "matched_region_count": matched_count,
        "trufor_region_count": trufor_count
    }


def _fusion(matches, trufor_region_count=0, matched_region_count=None):
    """
    Build fixed test input in the same shape as fusion_detect.py output.
    """

    if matched_region_count is None:
        matched_region_count = len(matches)

    return {
        "image": "fixed_test.jpg",
        "trufor_score": 0.0,
        "ocr_count": 0,
        "trufor_region_count": trufor_region_count,
        "matched_region_count": matched_region_count,
        "matches": matches
    }


def _run_tests():
    """
    Run fixed risk-rule tests for ordinary, weak, and strong matches.
    """

    tests = [
        (
            "test1_no_matches",
            _fusion([]),
            0,
            LOW
        ),
        (
            "test2_only_other_match",
            _fusion([
                {"field_type": "other", "iou": 0.40, "text_coverage": 0.80}
            ], trufor_region_count=1),
            30,
            MEDIUM
        ),
        (
            "test3_amount_weak_overlap",
            _fusion([
                {"field_type": "amount", "iou": 0.20, "text_coverage": 0.20}
            ], trufor_region_count=1),
            40,
            MEDIUM
        ),
        (
            "test4_amount_strong_overlap",
            _fusion([
                {"field_type": "amount", "iou": 0.30, "text_coverage": 0.50}
            ], trufor_region_count=1),
            65,
            HIGH
        ),
        (
            "test5_amount_multi_time_remark",
            _fusion([
                {"field_type": "amount", "iou": 0.42, "text_coverage": 0.60},
                {"field_type": "time", "iou": 0.20, "text_coverage": 0.20},
                {"field_type": "remark", "iou": 0.22, "text_coverage": 0.22}
            ], trufor_region_count=5),
            100,
            HIGH
        ),
        (
            "test6_person_strong_match",
            _fusion([
                {"field_type": "person", "iou": 0.34, "text_coverage": 0.61}
            ]),
            65,
            HIGH
        ),
        (
            "test7_transaction_weak_match",
            _fusion([
                {"field_type": "transaction_id", "iou": 0.12, "text_coverage": 0.31}
            ]),
            40,
            MEDIUM
        ),
        (
            "test8_remark_strong_match",
            _fusion([
                {"field_type": "remark", "iou": 0.22, "text_coverage": 0.55}
            ]),
            65,
            HIGH
        ),
        (
            "test9_amount_containment_match",
            _fusion([
                {
                    "field_type": "amount",
                    "iou": 0.05,
                    "text_coverage": 0.05,
                    "trufor_coverage": 0.85,
                    "containment": "trufor_inside_ocr"
                }
            ]),
            75,
            HIGH
        ),
        (
            "test10_time_containment_match",
            _fusion([
                {
                    "field_type": "time",
                    "iou": 0.05,
                    "text_coverage": 0.05,
                    "trufor_coverage": 0.80,
                    "containment": "trufor_inside_ocr"
                }
            ]),
            65,
            HIGH
        )
    ]
    outputs = []

    for name, fusion_result, expected_score, expected_level in tests:
        result = calculate_risk(fusion_result)
        outputs.append({
            "name": name,
            "passed": result["risk_score"] == expected_score and result["risk_level"] == expected_level,
            "expected_score": expected_score,
            "expected_level": expected_level,
            "result": result
        })

    return outputs


if __name__ == "__main__":
    results = _run_tests()
    print(
        json.dumps(
            results,
            ensure_ascii=False,
            indent=4
        )
    )

    if not all(item["passed"] for item in results):
        raise SystemExit(1)
