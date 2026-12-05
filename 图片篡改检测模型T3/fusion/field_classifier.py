import json
import re


FIELD_AMOUNT = "amount"
FIELD_TIME = "time"
FIELD_TRANSACTION_ID = "transaction_id"
FIELD_PERSON = "person"
FIELD_REMARK = "remark"
FIELD_OTHER = "other"


# ============================================================
# Keyword definitions
# ============================================================

TRANSACTION_KEYWORDS = [
    "\u4ea4\u6613\u5355\u53f7",
    "\u4ea4\u6613\u53f7",
    "\u8ba2\u5355\u53f7",
    "\u8ba2\u5355",
    "\u6d41\u6c34\u53f7",
    "\u6d41\u6c34",
    "\u8d26\u5355\u53f7",
    "\u8d26\u5355",
    "\u5355\u53f7",
    "\u7f16\u53f7"
]

PERSON_KEYWORDS = [
    "\u6536\u6b3e\u65b9",
    "\u6536\u6b3e\u4eba",
    "\u4ed8\u6b3e\u65b9",
    "\u4ed8\u6b3e\u4eba",
    "\u8f6c\u8d26\u7ed9",
    "\u59d3\u540d",
    "\u7ed9"
]

REMARK_KEYWORDS = [
    "\u5907\u6ce8",
    "\u9644\u8a00",
    "\u7559\u8a00",
    "\u8bf4\u660e"
]


# ============================================================
# Text normalization helpers
# ============================================================

def _normalize_text(text):
    """
    Normalize OCR text for rule matching while preserving the original output.
    """

    return str(text or "").strip().replace(" ", "")


def _contains_any(text, keywords):
    """
    Check whether text contains any keyword from a list.
    """

    return any(
        keyword in text for keyword in keywords
    )


# ============================================================
# Field classifiers
# ============================================================

def _classify_amount(text):
    """
    Classify money amount text.
    """

    if re.search(r"[\uFFE5\u00A5$]\s*\d", text):
        return 0.99

    if re.search(r"\d+(?:,\d{3})*(?:\.\d{1,2})?\s*\u5143", text):
        return 0.95

    if re.fullmatch(r"\d+(?:,\d{3})*\.\d{2}", text):
        return 0.88

    return None


def _classify_time(text):
    """
    Classify date or clock time text.
    """

    if re.search(r"\d{4}\u5e74\d{1,2}\u6708\d{1,2}\u65e5(?:\d{1,2}:\d{2}(?::\d{2})?)?", text):
        return 0.98

    if re.search(r"\d{4}[-/]\d{1,2}[-/]\d{1,2}", text):
        return 0.95

    clock_match = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", text)
    if clock_match:
        hour = int(clock_match.group(1))
        minute = int(clock_match.group(2))
        second_text = clock_match.group(3)
        second = int(second_text) if second_text is not None else 0

        if 0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59:
            return 0.92

    return None


def _classify_transaction_id(text):
    """
    Classify transaction/order/serial identifiers.
    """

    has_keyword = _contains_any(
        text,
        TRANSACTION_KEYWORDS
    )
    long_digit_match = re.search(
        r"\d{12,}",
        text
    )

    if has_keyword and long_digit_match:
        return 0.95

    if has_keyword:
        return 0.82

    if long_digit_match:
        return 0.88

    return None


def _classify_person(text):
    """
    Classify person/payee/payer fields only when contextual keywords exist.
    """

    if _contains_any(text, PERSON_KEYWORDS):
        return 0.82

    return None


def _classify_remark(text):
    """
    Classify remark/note related text.
    """

    if _contains_any(text, REMARK_KEYWORDS):
        return 0.90

    return None


# ============================================================
# Public interfaces
# ============================================================

def classify_text(text: str) -> dict:
    """
    Classify one OCR text into a sensitive field type.

    The confidence is only field-classification confidence, not fraud risk.
    """

    normalized_text = _normalize_text(
        text
    )

    checks = [
        (FIELD_AMOUNT, _classify_amount),
        (FIELD_TIME, _classify_time),
        (FIELD_TRANSACTION_ID, _classify_transaction_id),
        (FIELD_REMARK, _classify_remark),
        (FIELD_PERSON, _classify_person)
    ]

    for field_type, classifier in checks:
        confidence = classifier(
            normalized_text
        )

        if confidence is not None:
            return {
                "text": text,
                "field_type": field_type,
                "confidence": confidence
            }

    return {
        "text": text,
        "field_type": FIELD_OTHER,
        "confidence": 0.50
    }


def classify_ocr_results(ocr_results: list[dict]) -> list[dict]:
    """
    Classify a list of OCR result dictionaries.

    Existing text, bbox, and score fields are preserved. The function adds
    field_type and field_confidence to each returned item.
    """

    classified_results = []

    for item in ocr_results:
        result_item = dict(
            item
        )
        field_result = classify_text(
            result_item.get("text", "")
        )

        result_item["field_type"] = field_result["field_type"]
        result_item["field_confidence"] = field_result["confidence"]
        classified_results.append(
            result_item
        )

    return classified_results


# ============================================================
# Script entry: fixed-text smoke test
# ============================================================

if __name__ == "__main__":
    test_texts = [
        "\uFFE58888.00",
        "2000.00\u5143",
        "2026\u5e748\u67086\u65e519:29:09",
        "19:29",
        "1000107301202608060110409515058",
        "\u6536\u6b3e\u65b9\u5907\u6ce8",
        "\u652f\u4ed8\u6210\u529f"
    ]

    results = [
        classify_text(text) for text in test_texts
    ]

    print(
        json.dumps(
            results,
            ensure_ascii=False,
            indent=4
        )
    )
