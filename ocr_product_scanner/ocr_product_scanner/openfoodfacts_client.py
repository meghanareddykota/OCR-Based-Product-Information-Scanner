from __future__ import annotations
from typing import Dict, Any, List, Optional
import requests

class OpenFoodFactsClient:
    """
    Minimal client for Open Food Facts.
    Docs: https://world.openfoodfacts.org/data
    """
    def __init__(self, user_agent: str = "ocr-product-scanner/1.0") -> None:
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.base = "https://world.openfoodfacts.org"

    def get_by_barcode(self, barcode: str) -> Optional[Dict[str, Any]]:
        """
        v2 product by barcode.
        """
        url = f"{self.base}/api/v2/product/{barcode}.json"
        r = self.session.get(url, timeout=15)
        r.raise_for_status()
        data = r.json()
        if data.get("status") == 1 and "product" in data:
            return self._normalize_product(data["product"])
        return None

    def search_by_name(self, query: str, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        Simple search by name/keywords.
        """
        params = {
            "search_terms": query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": page_size,
        }
        url = f"{self.base}/cgi/search.pl"
        r = self.session.get(url, params=params, timeout=20)
        r.raise_for_status()
        data = r.json()
        prods = data.get("products", []) or []
        return [self._normalize_product(p) for p in prods if p]

    @staticmethod
    def _normalize_product(p: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract key fields with safe defaults.
        """
        nutriments = p.get("nutriments", {}) or {}
        return {
            "code": p.get("code") or p.get("_id"),
            "product_name": p.get("product_name") or p.get("generic_name") or "",
            "brands": p.get("brands") or "",
            "categories": p.get("categories") or "",
            "ingredients_text": p.get("ingredients_text") or "",
            "image_url": p.get("image_url") or p.get("image_front_url") or "",
            "quantity": p.get("quantity") or "",
            "nutriscore_grade": p.get("nutriscore_grade") or "",
            "nutriments": {
                "energy-kcal_100g": nutriments.get("energy-kcal_100g"),
                "fat_100g": nutriments.get("fat_100g"),
                "saturated-fat_100g": nutriments.get("saturated-fat_100g"),
                "carbohydrates_100g": nutriments.get("carbohydrates_100g"),
                "sugars_100g": nutriments.get("sugars_100g"),
                "fiber_100g": nutriments.get("fiber_100g"),
                "proteins_100g": nutriments.get("proteins_100g"),
                "salt_100g": nutriments.get("salt_100g"),
                "sodium_100g": nutriments.get("sodium_100g"),
            },
        }
