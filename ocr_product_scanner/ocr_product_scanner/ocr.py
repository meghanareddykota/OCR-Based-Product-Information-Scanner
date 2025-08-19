'''import io
from typing import List, Tuple
import numpy as np
from PIL import Image
import cv2

class OCRExtractor:
    """
    Lightweight wrapper around EasyOCR with some image preprocessing helpers.
    """
    def __init__(self, languages: List[str] = ["en"]) -> None:
        # Import inside to allow fallback if EasyOCR isn't installed yet.
        try:
            import easyocr  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "EasyOCR is not installed. Please run: pip install easyocr"
            ) from e
        self._easyocr = easyocr
        # Disable GPU by default for portability; set gpu=True if you have CUDA.
        self.reader = easyocr.Reader(languages, gpu=False)

    @staticmethod
    def _to_ndarray(image: Image.Image) -> np.ndarray:
        # Convert PIL -> numpy (RGB)
        arr = np.array(image.convert("RGB"))
        return arr

    @staticmethod
    def _preprocess(arr: np.ndarray) -> np.ndarray:
        """
        Simple preprocessing to help OCR:
        - Convert to grayscale
        - Apply slight bilateral filter to reduce noise but keep edges
        - Adaptive threshold to enhance text
        """
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
        # Gentle denoise
        gray = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
        # Adaptive threshold (invert for darker text on light background detection)
        th = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 31, 10)
        return th

    def extract_text_lines(self, image: Image.Image) -> List[str]:
        """
        Returns a list of text lines detected by EasyOCR.
        """
        arr = self._to_ndarray(image)
        pre = self._preprocess(arr)
        # EasyOCR expects RGB; but binary image also works. We'll provide both attempts.
        results = self.reader.readtext(arr, detail=0)
        # Fallback attempt on thresholded image if very little was found
        if len(results) < 3:
            results2 = self.reader.readtext(pre, detail=0)
            if len(results2) > len(results):
                results = results2
        # Strip and deduplicate lines while preserving order
        seen = set()
        lines = []
        for line in results:
            s = line.strip()
            if s and s not in seen:
                seen.add(s)
                lines.append(s)
        return lines

def try_extract_barcodes(image: Image.Image) -> List[str]:
    """
    Attempt to extract barcodes using pyzbar. If pyzbar or its backend (zbar) are
    not installed, returns an empty list gracefully.
    """
    try:
        from pyzbar.pyzbar import decode  # type: ignore
    except Exception:
        return []
    import numpy as np
    import cv2

    arr = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    barcodes = decode(gray)

    codes = []
    for b in barcodes:
        try:
            data = b.data.decode("utf-8", errors="ignore").strip()
        except Exception:
            data = ""
        if data:
            codes.append(data)
    # Deduplicate while preserving order
    seen = set()
    unique = []
    for c in codes:
        if c not in seen:
            seen.add(c)
            unique.append(c)
    return unique'''
import io
from typing import List
import numpy as np
from PIL import Image
import cv2

class OCRExtractor:
    """
    Lightweight wrapper around EasyOCR with image preprocessing helpers.
    """
    def __init__(self, languages: List[str] = ["en"]) -> None:
        try:
            import easyocr
        except Exception as e:
            raise RuntimeError("EasyOCR is not installed. Please run: pip install easyocr") from e

        self.reader = easyocr.Reader(languages, gpu=False)

    @staticmethod
    def _to_ndarray(image: Image.Image) -> np.ndarray:
        return np.array(image.convert("RGB"))

    @staticmethod
    def _preprocess(arr: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
        gray = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
        th = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 31, 10)
        return th

    def extract_text_lines(self, image: Image.Image) -> List[str]:
        arr = self._to_ndarray(image)
        pre = self._preprocess(arr)
        results = self.reader.readtext(arr, detail=0)

        if len(results) < 3:
            results2 = self.reader.readtext(pre, detail=0)
            if len(results2) > len(results):
                results = results2

        seen = set()
        lines = []
        for line in results:
            s = line.strip()
            if s and s not in seen:
                seen.add(s)
                lines.append(s)
        return lines


def try_extract_barcodes(image: Image.Image) -> List[str]:
    try:
        from pyzbar.pyzbar import decode
    except Exception:
        return []

    arr = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    barcodes = decode(gray)

    codes = []
    for b in barcodes:
        try:
            data = b.data.decode("utf-8", errors="ignore").strip()
        except Exception:
            data = ""
        if data:
            codes.append(data)

    seen = set()
    unique = []
    for c in codes:
        if c not in seen:
            seen.add(c)
            unique.append(c)
    return unique

