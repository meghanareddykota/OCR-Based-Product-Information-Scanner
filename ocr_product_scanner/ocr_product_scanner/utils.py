import re
from typing import List

def clean_text(s: str) -> str:
    s = s.strip()
    s = re.sub(r"\s+", " ", s)
    return s

def guess_best_query(lines: List[str]) -> str:
    """
    Heuristic to guess a product search query from OCR lines:
    - Prefer 2-4 word lines with letters
    - Fall back to the longest informative line
    """
    cleaned = [clean_text(x) for x in lines if x and len(x.strip()) > 1]
    # Prefer title-like lines
    candidates = [x for x in cleaned if 2 <= len(x.split()) <= 5 and re.search(r"[A-Za-z]", x)]
    if candidates:
        # pick the one with most alphabetic chars
        candidates.sort(key=lambda x: sum(c.isalpha() for c in x), reverse=True)
        return candidates[0]
    # Fallback: longest line with letters
    with_letters = [x for x in cleaned if re.search(r"[A-Za-z]", x)]
    if with_letters:
        with_letters.sort(key=len, reverse=True)
        return with_letters[0]
    # Fallback: just join first few lines
    return " ".join(cleaned[:5])
