# test_barcode.py
from PIL import Image
from ocr import try_extract_barcodes

img = Image.open("your_barcode_image.jpg")  # replace with the actual image file
codes = try_extract_barcodes(img)
print("Detected barcodes:", codes)
