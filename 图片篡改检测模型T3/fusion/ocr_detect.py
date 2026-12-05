from numbers import Number
from pathlib import Path
import sys

import cv2
import numpy as np


# ============================================================
# PaddleOCR singleton（延迟导入：缺失时返回 None，OCR 安静降级）
# ============================================================

_ocr_instance = None
_ocr_unavailable = False


def get_ocr():
    """
    Return a shared PaddleOCR instance.

    This avoids initializing the OCR model repeatedly in the fusion pipeline.
    PaddleOCR 缺失时返回 None，调用方（detect_text）将按无 OCR 处理。
    """

    global _ocr_instance, _ocr_unavailable
    if _ocr_unavailable:
        return None
    if _ocr_instance is None:
        try:
            from paddleocr import PaddleOCR
            _ocr_instance = PaddleOCR(
                lang="ch"
            )
        except Exception:
            _ocr_unavailable = True
            _ocr_instance = None
            return None

    return _ocr_instance


# ============================================================
# Image loading with Windows Chinese-path support
# ============================================================

def read_image(image_path):
    """
    Read an image through numpy + cv2.imdecode.

    This supports Windows paths that contain Chinese characters because it
    avoids relying on cv2.imread path handling.
    """

    try:
        data = np.fromfile(
            str(image_path),
            dtype=np.uint8
        )

        image = cv2.imdecode(
            data,
            cv2.IMREAD_COLOR
        )

    except Exception as exc:
        raise RuntimeError(
            f"Failed to read image: {image_path}\n"
            f"Error: {exc}"
        ) from exc

    if image is None:
        raise FileNotFoundError(
            f"Unable to read image: {image_path}"
        )

    return image


def _to_axis_aligned_bbox(points):
    """
    Convert PaddleOCR points to [x1, y1, x2, y2].
    """

    array = np.asarray(points, dtype=float)

    if array.shape == (4,):
        x1, y1, x2, y2 = array.tolist()
        return [
            float(x1),
            float(y1),
            float(x2),
            float(y2)
        ]

    if array.ndim != 2 or array.shape[1] != 2:
        return None

    xs = array[:, 0]
    ys = array[:, 1]

    return [
        float(xs.min()),
        float(ys.min()),
        float(xs.max()),
        float(ys.max())
    ]


def _is_ocr_line(item):
    """
    Check whether an item is one line from the legacy PaddleOCR API.
    """

    return (
        isinstance(item, (list, tuple))
        and len(item) >= 2
        and isinstance(item[1], (list, tuple))
        and len(item[1]) >= 2
        and isinstance(item[1][0], str)
        and isinstance(item[1][1], Number)
    )


def _iter_ocr_lines(results):
    """
    Flatten legacy PaddleOCR nested results into single OCR lines.
    """

    if results is None:
        return

    if _is_ocr_line(results):
        yield results
        return

    if not isinstance(results, (list, tuple)):
        return

    for item in results:
        if item is None:
            continue

        if _is_ocr_line(item):
            yield item
            continue

        if isinstance(item, (list, tuple)):
            for nested_item in _iter_ocr_lines(item):
                yield nested_item


# ============================================================
# OCR text detection
# ============================================================

def detect_text(image_path):
    """
    Run OCR on one image path.

    Return format:
    [
        {
            "text": "amount text",
            "bbox": [x1, y1, x2, y2],
            "score": 0.93
        }
    ]
    """

    image = read_image(
        image_path
    )

    ocr = get_ocr()
    if ocr is None:
        # PaddleOCR 不可用：降级为无 OCR 结果
        return []

    # Use the legacy PaddleOCR API available in the current environment.
    results = ocr.ocr(
        image,
        cls=True
    )

    output = []

    for line in _iter_ocr_lines(
        results
    ):
        bbox = _to_axis_aligned_bbox(
            line[0]
        )

        if bbox is None:
            continue

        text = line[1][0]
        score = line[1][1]

        output.append({
            "text": str(text),
            "bbox": bbox,
            "score": float(score)
        })

    return output


# ============================================================
# Script entry: test OCR on one image
# ============================================================

if __name__ == "__main__":
    default_image_path = Path(
        "datasets/fraud_dataset/forged/wx_001_money.jpg"
    )

    image_path = Path(
        sys.argv[1]
    ) if len(sys.argv) > 1 else default_image_path

    print()
    print("=" * 60)
    print("Start OCR detection")
    print("=" * 60)
    print("image:", image_path)

    results = detect_text(
        image_path
    )

    print()
    print("=" * 60)
    print("OCR result")
    print("=" * 60)
    print("ocr_count:", len(results))

    for index, item in enumerate(
        results,
        start=1
    ):
        print(f"[{index}]")
        print("text:", item["text"])
        print("bbox:", item["bbox"])
        print("score:", f"{item['score']:.4f}")
        print("-" * 60)

    print()
    print("=" * 60)
    print("OCR detection finished")
    print("=" * 60)
