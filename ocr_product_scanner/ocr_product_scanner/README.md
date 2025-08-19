# OCR-Based Product Information Scanner

Extracts text/barcodes from a product label image using OCR and fetches details from the Open Food Facts API.
Built with **Python**, **EasyOCR**, and **Streamlit**.

## ✨ Features
- OCR using EasyOCR (no system Tesseract needed)
- Optional barcode detection via `pyzbar` (requires system `zbar`)
- Looks up products by **barcode** (preferred) or **text search** (fallback)
- Shows **name**, **brand**, **ingredients**, **nutrition**, **categories**, and **image**
- Clean Streamlit UI + debug view

## 🧰 Tech Stack
- Python 3.9+ (works on 3.10/3.11)
- EasyOCR, Pillow, OpenCV, pyzbar
- Streamlit
- Open Food Facts API

## 🚀 Setup

> If you're on Windows, consider a fresh virtualenv. On Linux/macOS, you may need to install `zbar` for barcode scanning:
>
> - Ubuntu/Debian: `sudo apt-get install libzbar0`
> - macOS (brew): `brew install zbar`
>
> Barcode scanning is optional—text search still works without `zbar`.

1. **Clone or unzip this project**, then open a terminal in the project folder.

2. **Create & activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

   > EasyOCR will download detection/recognition models on first run.

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

5. **Open the browser**
   Streamlit will print a local URL (e.g., http://localhost:8501). Open it.

## 🖼️ Usage
- Upload a product label photo or screenshot.
- The app extracts text and attempts barcode detection.
- If a barcode is found, it looks up the product via Open Food Facts.
- Otherwise, it builds a text query from OCR and searches.
- You can also **enter a barcode manually** or **edit the text query**.

## 🧪 Notes on Accuracy
- Clear, well-lit photos with the label straight-on improve OCR.
- If OCR text looks noisy:
  - Crop the label area and re-upload.
  - Add languages in the left sidebar.
- If barcode detection doesn't work:
  - Ensure `zbar` is installed.
  - Try manual entry of the barcode digits.

## 🐞 Error Handling & Edge Cases
- Graceful fallback when:
  - OCR finds little/no text → you can still search manually.
  - Barcode not found or not in DB → tries text search.
  - API errors → friendly messages, no crashes.
- UI shows raw product JSON in an expander for debugging.

## 📦 Project Structure
```
ocr_product_scanner/
├── app.py                     # Streamlit UI
├── ocr.py                     # OCR + barcode utilities
├── openfoodfacts_client.py    # OFF API client
├── utils.py                   # small helpers
├── sample_images/
│   └── sample_text_label.png  # synthetic demo image
├── requirements.txt
└── README.md
```

## 🔍 API Reference
- Product by barcode: `GET /api/v2/product/{barcode}.json`
- Search by text: `GET /cgi/search.pl?search_terms=...&json=1&page_size=10`

## 📸 Screenshots / Demo
- After you run the app, take screenshots and add them here (or record a short screen capture).

## 📝 License
MIT — use freely in your project submission.
