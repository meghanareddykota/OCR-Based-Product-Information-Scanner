import io
from typing import Optional, Dict
import streamlit as st
from PIL import Image

from ocr import OCRExtractor, try_extract_barcodes
from openfoodfacts_client import OpenFoodFactsClient
from utils import guess_best_query

st.set_page_config(page_title="OCR Product Scanner", page_icon="🧾", layout="wide")

st.title("🧾 OCR-Based Product Information Scanner")
st.caption("Extract text or barcodes from a product label image and fetch details from Open Food Facts.")

with st.sidebar:
    st.header("Settings")
    langs = st.multiselect("OCR Languages", ["en", "fr", "de", "es", "it"], default=["en"])
    st.caption("Tip: Add more languages if your labels are multilingual.")
    use_barcode_first = st.checkbox("Try barcode first (if found)", value=True)

col1, col2 = st.columns([1, 1])

with col1:
    uploaded = st.file_uploader("Upload a product label image", type=["png", "jpg", "jpeg", "webp"])
    manual_barcode = st.text_input("Manual barcode (optional)")
    if st.button("Clear"):
        st.session_state.clear()

# Lazy-init clients
if "ocr" not in st.session_state:
    try:
        st.session_state.ocr = OCRExtractor(languages=langs or ["en"])
    except Exception as e:
        st.error(f"Failed to initialize OCR: {e}")
        st.stop()
else:
    # Recreate OCR if languages changed
    current_langs = getattr(st.session_state.ocr, "reader", None)
    # We keep a simple approach—do nothing to avoid heavy re-init every rerun.

    pass

if "off" not in st.session_state:
    st.session_state.off = OpenFoodFactsClient()

extracted_lines = []
detected_barcodes = []

img: Optional[Image.Image] = None
if uploaded is not None:
    img = Image.open(uploaded)
    st.image(img, caption="Uploaded image", use_column_width=True)

    with st.spinner("Running OCR..."):
        try:
            extracted_lines = st.session_state.ocr.extract_text_lines(img)
        except Exception as e:
            st.error(f"OCR failed: {e}")

    with st.spinner("Detecting barcodes..."):
        try:
            detected_barcodes = try_extract_barcodes(img)
        except Exception:
            detected_barcodes = []

# Display extracted text
with col2:
    st.subheader("📄 Extracted Text")
    if extracted_lines:
        st.write("\n".join(f"- {line}" for line in extracted_lines))
    else:
        st.info("No text extracted yet. Upload an image to begin.")

    st.subheader("🏷️ Detected Barcodes")
    if detected_barcodes:
        st.write(", ".join(detected_barcodes))
    else:
        st.write("None")

# Search controls
st.markdown("---")
st.subheader("🔎 Look up on Open Food Facts")

# Decide search path
barcode_to_use: Optional[str] = None
if use_barcode_first and (detected_barcodes or manual_barcode.strip()):
    barcode_to_use = (detected_barcodes[0] if detected_barcodes else manual_barcode.strip())

selected_product: Optional[Dict] = None
off = st.session_state.off

if barcode_to_use:
    st.write(f"Searching by barcode: **{barcode_to_use}**")
    with st.spinner("Fetching product by barcode..."):
        try:
            selected_product = off.get_by_barcode(barcode_to_use)
            if not selected_product:
                st.warning("No product found by that barcode. Try searching by text instead.")
        except Exception as e:
            st.error(f"Barcode lookup failed: {e}")

if selected_product is None:
    # Build a query from OCR lines (or allow manual override)
    default_query = guess_best_query(extracted_lines) if extracted_lines else ""
    text_query = st.text_input("Search text", value=default_query, help="Edit the query if needed.")
    if st.button("Search by text"):
        with st.spinner("Searching products..."):
            try:
                results = off.search_by_name(text_query, page_size=10)
                if not results:
                    st.warning("No matching products found.")
                else:
                    # Let user choose
                    options = [f"{p.get('product_name') or '(no name)'} — {p.get('brands') or 'Unknown brand'}" for p in results]
                    idx = st.selectbox("Select a product", list(range(len(results))), format_func=lambda i: options[i])
                    if st.button("Load selected product"):
                        selected_product = results[idx]
                        st.session_state["selected_product"] = selected_product
            except Exception as e:
                st.error(f"Text search failed: {e}")

# If a product was selected in a previous step
if selected_product is None and "selected_product" in st.session_state:
    selected_product = st.session_state["selected_product"]

# Present product details
if selected_product:
    st.markdown("## 🧺 Product Details")
    left, right = st.columns([1, 1])
    with left:
        st.write(f"**Name:** {selected_product.get('product_name') or '—'}")
        st.write(f"**Brand(s):** {selected_product.get('brands') or '—'}")
        st.write(f"**Barcode:** {selected_product.get('code') or '—'}")
        st.write(f"**Quantity:** {selected_product.get('quantity') or '—'}")
        st.write(f"**Categories:** {selected_product.get('categories') or '—'}")
        st.write(f"**Nutri-Score:** {selected_product.get('nutriscore_grade') or '—'}")

    with right:
        img_url = selected_product.get("image_url")
        if img_url:
            st.image(img_url, caption="Product image", use_column_width=True)

    st.markdown("### 🧪 Nutrition (per 100g)")
    nutr = selected_product.get("nutriments") or {}
    if any(v is not None for v in nutr.values()):
        st.table({k: [v] for k, v in nutr.items()})
    else:
        st.write("—")

    st.markdown("### 🧾 Ingredients")
    ingredients_text = selected_product.get("ingredients_text") or "—"
    st.write(ingredients_text)

    with st.expander("Show raw product JSON (debug)"):
        import json
        st.code(json.dumps(selected_product, indent=2))
else:
    st.info("No product loaded yet. Search by barcode or text to continue.")

st.markdown("---")
st.caption("Built with EasyOCR + Open Food Facts • This demo does not store your images or queries.")
