from __future__ import annotations

from typing import Optional, Tuple

import pytesseract
from PIL import Image

from .config import settings

try:
    import cv2  # type: ignore
    import numpy as np  # type: ignore
except Exception:  # pragma: no cover
    cv2 = None  # type: ignore
    np = None  # type: ignore


# Configure pytesseract command path if provided
if settings.ocr.tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = settings.ocr.tesseract_cmd


def _preprocess_with_opencv(pil_image: Image.Image) -> Image.Image:
    if cv2 is None:
        return pil_image

    # Convert PIL -> OpenCV
    np_image = np.array(pil_image)
    if np_image.ndim == 3 and np_image.shape[2] == 4:
        # Drop alpha channel
        np_image = cv2.cvtColor(np_image, cv2.COLOR_RGBA2RGB)
    gray = cv2.cvtColor(np_image, cv2.COLOR_RGB2GRAY)

    # Resize to improve OCR resolution
    if settings.ocr.resize_factor and settings.ocr.resize_factor != 1.0:
        new_w = int(gray.shape[1] * settings.ocr.resize_factor)
        new_h = int(gray.shape[0] * settings.ocr.resize_factor)
        gray = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

    # Denoise lightly
    gray = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)

    # Thresholding
    method = (settings.ocr.threshold_method or "otsu").lower()
    if method == "adaptive":
        th = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10
        )
    elif method == "none":
        th = gray
    else:  # "otsu" default
        _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Convert back to PIL
    return Image.fromarray(th)


def preprocess_image(pil_image: Image.Image) -> Image.Image:
    if settings.ocr.use_preprocessing:
        return _preprocess_with_opencv(pil_image)
    return pil_image


def build_tesseract_config(
    languages: Optional[str] = None,
    psm: Optional[int] = None,
    oem: Optional[int] = None,
    char_whitelist: Optional[str] = None,
) -> Tuple[str, str]:
    lang = languages or settings.ocr.languages
    psm_value = psm if psm is not None else settings.ocr.psm
    oem_value = oem if oem is not None else settings.ocr.oem
    whitelist = char_whitelist if char_whitelist is not None else settings.ocr.char_whitelist

    config_parts = [f"--psm {psm_value}", f"--oem {oem_value}"]
    if whitelist:
        config_parts.append(f"-c tessedit_char_whitelist={whitelist}")
    config_str = " ".join(config_parts)
    return lang, config_str


def run_ocr(
    image: Image.Image,
    languages: Optional[str] = None,
    psm: Optional[int] = None,
    oem: Optional[int] = None,
    char_whitelist: Optional[str] = None,
) -> str:
    preprocessed = preprocess_image(image)
    lang, config_str = build_tesseract_config(languages, psm, oem, char_whitelist)
    text = pytesseract.image_to_string(preprocessed, lang=lang, config=config_str)
    return text