from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_DIR = PROJECT_ROOT / "datasets" / "fraud_dataset" / "original"
FORGED_DIR = PROJECT_ROOT / "datasets" / "fraud_dataset" / "forged"
SCAN_PATH = PROJECT_ROOT / "experiment_results" / "original_field_scan.json"
MANIFEST_PATH = PROJECT_ROOT / "experiment_results" / "forged_generation_manifest.json"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
FIELD_TYPES = ["amount", "time", "person", "transaction_id", "remark"]
AMOUNT_VARIANTS = 2

PERSON_LABELS = {
    "付款方式",
    "账户余额>",
    "账户余额(个人余额）>",
    "收款方全称",
    "收款方备注",
    "收款方服务",
    "收款方名片",
}
REMARK_LABELS = {
    "转账备注",
    "收款方备注",
    "添加>",
    "添加〉",
}
PERSON_POOL = [
    "李明",
    "王伟",
    "张晨",
    "陈静",
    "赵琳",
    "陈玉萍",
    "杭州新程科技有限公司",
    "深圳云桥信息技术有限公司",
    "北京星河信息技术有限公司",
    "广州云启科技有限公司",
]
REMARK_POOL = [
    "项目服务费",
    "会议费用",
    "退款说明",
    "测试备注",
    "订单备注",
    "活动补贴",
]

AMOUNT_RE = re.compile(
    r"^[+\-]?(?:[￥¥$]\s*)?\d{1,3}(?:,\d{3})*(?:\.\d{1,2})(?:\s*元)?$"
    r"|^[+\-]?(?:[￥¥$]\s*)?\d+(?:\.\d{1,2})(?:\s*元)?$"
)
DATE_RE = re.compile(
    r"(?P<year>\d{4})(?P<sep1>[-/年])(?P<month>\d{1,2})(?P<sep2>[-/月])"
    r"(?P<day>\d{1,2})(?P<suffix>日?)"
)
CLOCK_RE = re.compile(
    r"(?P<hour>[01]?\d|2[0-3]):(?P<minute>[0-5]\d)"
    r"(?::(?P<second>[0-5]\d))?"
)
LONG_DIGIT_RE = re.compile(r"\d{16,}")
LONG_ID_RE = re.compile(r"[A-Za-z0-9]{16,}")


def normalize_text(text: str) -> str:
    return str(text or "").replace(" ", "").replace("\u3000", "").strip()


def is_amount(text: str) -> bool:
    return bool(AMOUNT_RE.fullmatch(normalize_text(text)))


def is_time(text: str) -> bool:
    normalized = normalize_text(text)
    return bool(DATE_RE.search(normalized) or CLOCK_RE.fullmatch(normalized))


def is_transaction_id(text: str) -> bool:
    normalized = normalize_text(text)
    return bool(LONG_DIGIT_RE.search(normalized) or LONG_ID_RE.search(normalized))


def bbox_area(bbox: list[int]) -> int:
    return max(0, bbox[2] - bbox[0]) * max(0, bbox[3] - bbox[1])


def bbox_is_reliable(field: dict, image_size: tuple[int, int]) -> tuple[bool, str]:
    bbox = field.get("bbox")
    if not isinstance(bbox, list) or len(bbox) != 4:
        return False, "OCR bbox is missing or malformed"

    try:
        x1, y1, x2, y2 = [int(value) for value in bbox]
    except (TypeError, ValueError):
        return False, "OCR bbox contains non-numeric coordinates"

    width, height = image_size
    if x1 < 0 or y1 < 0 or x2 > width or y2 > height or x2 <= x1 or y2 <= y1:
        return False, "OCR bbox is outside the image or has no area"
    if bbox_area([x1, y1, x2, y2]) > width * height * 0.4:
        return False, "OCR bbox covers an unreliable portion of the image"

    score = float(field.get("score", 0.0))
    if score < 0.75:
        return False, f"OCR score is below reliability threshold: {score:.6f}"

    return True, ""


def nearest_left_context(record: dict, field: dict) -> str:
    target = field["bbox"]
    target_x1, target_y1, target_x2, target_y2 = target
    candidates = []

    for item in record.get("ocr", []):
        bbox = item.get("bbox")
        if not isinstance(bbox, list) or len(bbox) != 4:
            continue
        x1, y1, x2, y2 = bbox
        if x2 > target_x1 + 20:
            continue
        if min(y2, target_y2) <= max(y1, target_y1):
            continue
        candidates.append((x2, normalize_text(item.get("text", ""))))

    if not candidates:
        return ""
    return max(candidates, key=lambda item: item[0])[1]


def has_short_continuation(record: dict, field: dict) -> bool:
    x1, y1, x2, y2 = field["bbox"]
    field_width = x2 - x1
    field_height = y2 - y1

    for item in record.get("ocr", []):
        bbox = item.get("bbox")
        if not isinstance(bbox, list) or len(bbox) != 4 or bbox == field["bbox"]:
            continue
        next_x1, next_y1, next_x2, next_y2 = bbox
        gap = next_y1 - y2
        next_width = next_x2 - next_x1
        text = normalize_text(item.get("text", ""))
        if (
            0 <= gap <= max(70, field_height * 1.8)
            and abs(next_x1 - x1) <= 30
            and next_width <= field_width * 0.25
            and 1 <= len(text) <= 4
        ):
            return True
    return False


def reliable_person_field(record: dict, field: dict, image_size: tuple[int, int]) -> tuple[bool, str]:
    valid, reason = bbox_is_reliable(field, image_size)
    if not valid:
        return False, reason

    text = normalize_text(field.get("text", ""))
    if not text or text in PERSON_LABELS:
        return False, "OCR text is a person-field label rather than a value"
    if is_amount(text) or is_time(text) or is_transaction_id(text):
        return False, "OCR text matches another field type rather than a person value"
    if "备注" in text or "账户余额" in text or "付款方式" in text:
        return False, "OCR text is a payment or remark label"
    if len(text) < 2 or not re.search(r"[\u4e00-\u9fffA-Za-z]", text):
        return False, "OCR text is too short or has no name-like characters"

    context = nearest_left_context(record, field)
    if "备注" in context:
        return False, "Nearest OCR label identifies this text as a remark value"
    if text in {"二维码收款", "收款方服务", "收款方名片"}:
        return False, "OCR text is a payment-service label rather than a person value"

    return True, ""


def reliable_remark_field(record: dict, field: dict, image_size: tuple[int, int]) -> tuple[bool, str]:
    valid, reason = bbox_is_reliable(field, image_size)
    if not valid:
        return False, reason

    text = normalize_text(field.get("text", ""))
    if not text or text in REMARK_LABELS:
        return False, "OCR text is a remark label rather than a remark value"
    if len(text) < 2:
        return False, "OCR remark text is too short"

    return True, ""


def reliable_field(record: dict, field: dict, field_type: str, image_size: tuple[int, int]) -> tuple[bool, str]:
    if field_type == "person":
        return reliable_person_field(record, field, image_size)
    if field_type == "remark":
        return reliable_remark_field(record, field, image_size)

    valid, reason = bbox_is_reliable(field, image_size)
    if not valid:
        return False, reason

    if field_type == "transaction_id" and has_short_continuation(record, field):
        return False, "Nearby OCR text indicates that the transaction field wraps outside the bbox"

    text = str(field.get("text", ""))
    if field_type == "amount" and not is_amount(text):
        return False, "OCR field text is not a reliable amount format"
    if field_type == "time" and not is_time(text):
        return False, "OCR field text is not a reliable date/time format"
    if field_type == "transaction_id" and not is_transaction_id(text):
        return False, "OCR field text is not a reliable transaction identifier"
    return True, ""


def choose_field(record: dict, field_type: str, image_size: tuple[int, int]) -> tuple[dict | None, str]:
    candidates = [field for field in record.get("fields", []) if field.get("type") == field_type]
    if not candidates:
        return None, "Field type is not present in the OCR scan"

    reasons = []
    for field in candidates:
        valid, reason = reliable_field(record, field, field_type, image_size)
        if valid:
            return field, ""
        reasons.append(reason)

    return None, "; ".join(dict.fromkeys(reasons))


def mutate_amount(source: str, variant: int) -> str:
    offsets = {1: 7, 2: 3}
    offset = offsets[variant]
    result = "".join(
        str((int(character) + offset) % 10) if character.isdigit() else character
        for character in source
    )
    if result == source:
        alternate = 1 if variant == 2 else 2
        return mutate_amount(source, alternate)
    return result


def replace_time_value(source: str, variant: int) -> str:
    date_match = DATE_RE.search(source)
    clock_match = CLOCK_RE.search(source)
    if not date_match and not clock_match:
        raise ValueError("No supported date or clock format found")

    result = source
    if date_match:
        year = int(date_match.group("year"))
        month = int(date_match.group("month"))
        day = int(date_match.group("day"))
        current = datetime(year, month, day)
        changed = current + timedelta(days=variant * 3)
        month_text = str(changed.month).zfill(len(date_match.group("month")))
        day_text = str(changed.day).zfill(len(date_match.group("day")))
        replacement = (
            f"{changed.year:04d}{date_match.group('sep1')}"
            f"{month_text}{date_match.group('sep2')}{day_text}"
            f"{date_match.group('suffix')}"
        )
        start, end = date_match.span()
        result = result[:start] + replacement + result[end:]

    clock_match = CLOCK_RE.search(result)
    if clock_match:
        hour = int(clock_match.group("hour"))
        minute = int(clock_match.group("minute"))
        second_text = clock_match.group("second")
        second = int(second_text) if second_text else 0
        changed_clock = datetime(2000, 1, 1, hour, minute, second) + timedelta(hours=variant, minutes=variant * 7)
        hour_text = str(changed_clock.hour).zfill(len(clock_match.group("hour")))
        minute_text = f"{changed_clock.minute:02d}"
        replacement = f"{hour_text}:{minute_text}"
        if second_text is not None:
            replacement += f":{changed_clock.second:02d}"
        start, end = clock_match.span()
        result = result[:start] + replacement + result[end:]

    if result == source:
        raise ValueError("Time mutation did not change the source value")
    return result


def mutate_transaction_id(source: str, variant: int) -> str:
    characters = list(source)
    digit_positions = [index for index, character in enumerate(characters) if character.isdigit()]
    if digit_positions:
        for index in digit_positions[-min(6, len(digit_positions)):]:
            characters[index] = str((int(characters[index]) + variant) % 10)
    else:
        letter_positions = [index for index, character in enumerate(characters) if character.isalpha()]
        if not letter_positions:
            raise ValueError("Transaction identifier has no mutable alphanumeric characters")
        for index in letter_positions[-min(3, len(letter_positions)):]:
            character = characters[index]
            alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if character.isupper() else "abcdefghijklmnopqrstuvwxyz"
            characters[index] = alphabet[(alphabet.index(character) + variant) % len(alphabet)]

    result = "".join(characters)
    if result == source:
        raise ValueError("Transaction identifier mutation did not change the source value")
    return result


def choose_text_replacement(source: str, pool: list[str], variant: int) -> str:
    normalized_source = normalize_text(source)
    candidates = sorted(
        (candidate for candidate in pool if normalize_text(candidate) != normalized_source),
        key=lambda candidate: (abs(len(normalize_text(candidate)) - len(normalized_source)), candidate),
    )
    if not candidates:
        raise ValueError("No distinct replacement text is available")
    return candidates[(variant - 1) % len(candidates)]


def target_text(source: str, field_type: str, variant: int) -> str:
    if field_type == "amount":
        return mutate_amount(source, variant)
    if field_type == "time":
        return replace_time_value(source, variant)
    if field_type == "transaction_id":
        return mutate_transaction_id(source, variant)
    if field_type == "person":
        return choose_text_replacement(source, PERSON_POOL, variant)
    if field_type == "remark":
        return choose_text_replacement(source, REMARK_POOL, variant)
    raise ValueError(f"Unsupported field type: {field_type}")


def find_font_path() -> Path:
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("No usable Windows font was found")


def estimate_text_color(image_bgr: np.ndarray, bbox: list[int]) -> tuple[int, int, int]:
    x1, y1, x2, y2 = bbox
    crop = cv2.cvtColor(image_bgr[y1:y2, x1:x2], cv2.COLOR_BGR2RGB)
    if crop.size == 0:
        raise ValueError("OCR bbox crop is empty")

    border_parts = [crop[0:2], crop[-2:]]
    if crop.shape[1] > 4:
        border_parts.extend([crop[:, 0:2], crop[:, -2:]])
    border = np.concatenate([part.reshape(-1, 3) for part in border_parts], axis=0)
    background = np.median(border, axis=0)
    distances = np.linalg.norm(crop.astype(np.float32) - background.astype(np.float32), axis=2)
    if float(distances.max()) < 12:
        value = 0 if float(background.mean()) > 145 else 255
        return value, value, value

    threshold = np.percentile(distances, 85)
    foreground = crop[distances >= threshold]
    color = np.median(foreground, axis=0).astype(int)
    return int(color[0]), int(color[1]), int(color[2])


def load_font(font_path: Path, text: str, box_width: int, box_height: int) -> ImageFont.FreeTypeFont:
    probe = Image.new("RGB", (max(1, box_width), max(1, box_height)), "white")
    draw = ImageDraw.Draw(probe)
    max_size = max(8, int(box_height * 1.2))
    for size in range(max_size, 5, -1):
        font = ImageFont.truetype(str(font_path), size)
        text_box = draw.textbbox((0, 0), text, font=font)
        text_width = text_box[2] - text_box[0]
        text_height = text_box[3] - text_box[1]
        if text_width <= box_width * 0.96 and text_height <= box_height * 0.9:
            return font
    return ImageFont.truetype(str(font_path), 6)


def render_forgery(source_image: np.ndarray, field: dict, replacement: str, output_path: Path, font_path: Path) -> None:
    height, width = source_image.shape[:2]
    bbox = [int(value) for value in field["bbox"]]
    x1, y1, x2, y2 = bbox
    if x1 < 0 or y1 < 0 or x2 > width or y2 > height or x2 <= x1 or y2 <= y1:
        raise ValueError("Target bbox is outside the source image")

    padding = max(2, min(6, int(min(x2 - x1, y2 - y1) * 0.08)))
    mask_x1 = max(0, x1 - padding)
    mask_y1 = max(0, y1 - padding)
    mask_x2 = min(width, x2 + padding)
    mask_y2 = min(height, y2 + padding)
    mask = np.zeros((height, width), dtype=np.uint8)
    mask[mask_y1:mask_y2, mask_x1:mask_x2] = 255
    repaired = cv2.inpaint(source_image, mask, 5, cv2.INPAINT_TELEA)
    text_color = estimate_text_color(source_image, bbox)
    repaired_rgb = cv2.cvtColor(repaired, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(repaired_rgb)
    draw = ImageDraw.Draw(image)
    font = load_font(font_path, replacement, x2 - x1, y2 - y1)
    center = ((x1 + x2) / 2, (y1 + y2) / 2)
    draw.text(center, replacement, font=font, fill=text_color, anchor="mm")

    encoded, buffer = cv2.imencode(
        ".jpg",
        cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR),
        [cv2.IMWRITE_JPEG_QUALITY, 95],
    )
    if not encoded:
        raise RuntimeError("Failed to encode forged image")
    with output_path.open("xb") as handle:
        handle.write(buffer.tobytes())


def choose_output_path(original_name: str, field_type: str, variant: int) -> Path:
    stem = Path(original_name).stem
    base = f"{stem}_{field_type}_{variant:02d}"
    candidate = FORGED_DIR / f"{base}.jpg"
    counter = 1
    while candidate.exists():
        candidate = FORGED_DIR / f"{base}_new{counter:02d}.jpg"
        counter += 1
    return candidate


def read_image(path: Path) -> np.ndarray:
    data = np.fromfile(str(path), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Unable to decode image: {path}")
    return image


def scan_records() -> list[dict]:
    if not SCAN_PATH.exists():
        raise FileNotFoundError(f"OCR scan result does not exist: {SCAN_PATH}")
    data = json.loads(SCAN_PATH.read_text(encoding="utf-8"))
    records = data.get("images")
    if not isinstance(records, list):
        raise ValueError("OCR scan result has no images list")
    return records


def build_manifest() -> dict:
    if MANIFEST_PATH.exists():
        raise FileExistsError(
            f"Manifest already exists and will not be overwritten: {MANIFEST_PATH}"
        )

    FORGED_DIR.mkdir(parents=True, exist_ok=True)
    font_path = find_font_path()
    records = scan_records()
    image_cache: dict[str, tuple[np.ndarray, tuple[int, int]]] = {}
    samples = []
    skip_reasons = Counter()

    def get_image_record(image_name: str) -> tuple[dict, np.ndarray, tuple[int, int]]:
        original_path = ORIGINAL_DIR / image_name
        if image_name not in image_cache:
            image = read_image(original_path)
            image_cache[image_name] = (image, (image.shape[1], image.shape[0]))
        image, size = image_cache[image_name]
        record = next((item for item in records if item.get("image") == image_name), None)
        if record is None:
            raise ValueError(f"Image is missing from OCR scan result: {image_name}")
        return record, image, size

    for field_type in FIELD_TYPES:
        eligible_records = [
            record
            for record in records
            if any(field.get("type") == field_type for field in record.get("fields", []))
        ]
        variants = AMOUNT_VARIANTS if field_type == "amount" else 1

        for record in eligible_records:
            image_name = record["image"]
            original_path = ORIGINAL_DIR / image_name
            try:
                record, source_image, image_size = get_image_record(image_name)
                field, selection_reason = choose_field(record, field_type, image_size)
            except Exception as exc:
                field = None
                selection_reason = str(exc)
                source_image = None

            for variant in range(1, variants + 1):
                output_path = choose_output_path(image_name, field_type, variant)
                base_entry = {
                    "image": output_path.name,
                    "source_original": image_name,
                    "type": field_type,
                    "source_text": field.get("text") if field else None,
                    "target_text": None,
                    "bbox": field.get("bbox") if field else None,
                    "method": "cv2.inpaint + PIL text redraw with OCR bbox",
                    "status": "skipped",
                    "reason": "",
                }

                if field is None:
                    base_entry["reason"] = selection_reason
                    skip_reasons[selection_reason] += 1
                    samples.append(base_entry)
                    continue

                try:
                    source_text = str(field["text"])
                    replacement = target_text(source_text, field_type, variant)
                    if replacement == source_text:
                        raise ValueError("Target text is identical to source text")
                    render_forgery(source_image, field, replacement, output_path, font_path)
                    base_entry["target_text"] = replacement
                    base_entry["status"] = "generated"
                    samples.append(base_entry)
                except Exception as exc:
                    base_entry["target_text"] = None
                    base_entry["reason"] = str(exc)
                    skip_reasons[str(exc)] += 1
                    samples.append(base_entry)
                    if output_path.exists():
                        output_path.unlink()

    generated_counts = Counter(
        sample["type"] for sample in samples if sample["status"] == "generated"
    )
    skipped_counts = Counter(
        sample["type"] for sample in samples if sample["status"] == "skipped"
    )
    original_count = sum(
        1
        for path in ORIGINAL_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )
    existing_forged_count = sum(
        1
        for path in FORGED_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )

    return {
        "generation": {
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "source_scan": str(SCAN_PATH.relative_to(PROJECT_ROOT)),
            "original_directory": str(ORIGINAL_DIR.relative_to(PROJECT_ROOT)),
            "forged_directory": str(FORGED_DIR.relative_to(PROJECT_ROOT)),
            "dependencies_changed": False,
            "originals_modified": False,
            "existing_forged_overwritten": False,
            "trufor_run": False,
            "npz_generated": False,
            "font": str(font_path),
        },
        "summary": {
            "original_count": original_count,
            "existing_forged_count_after_generation": existing_forged_count,
            "new_generated_count": int(sum(generated_counts.values())),
            "skipped_count": int(sum(skipped_counts.values())),
            "requested_count": len(samples),
            "requested_by_type": {
                field_type: sum(1 for sample in samples if sample["type"] == field_type)
                for field_type in FIELD_TYPES
            },
            "generated_by_type": {
                field_type: int(generated_counts[field_type])
                for field_type in FIELD_TYPES
            },
            "skipped_by_type": {
                field_type: int(skipped_counts[field_type])
                for field_type in FIELD_TYPES
            },
            "skip_reasons": dict(skip_reasons),
        },
        "samples": samples,
    }


def main() -> int:
    manifest = build_manifest()
    payload = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
    with MANIFEST_PATH.open("xb") as handle:
        handle.write(payload)

    summary = manifest["summary"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"saved: {MANIFEST_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
