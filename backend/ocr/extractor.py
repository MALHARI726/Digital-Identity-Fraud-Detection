
import os
import fitz
import pytesseract

from PIL import Image


# Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    extracted_text = ""

    # PDF extraction
    if extension == ".pdf":

        document = fitz.open(file_path)

        try:
            for page_number, page in enumerate(document):

                # Limit processing to first 5 pages
                if page_number >= 5:
                    break

                text = page.get_text().strip()

                # Apply OCR if PDF page has little or no text
                if len(text) < 30:

                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    image = Image.frombytes(
                        "RGB",
                        [pix.width, pix.height],
                        pix.samples
                    )

                    text = pytesseract.image_to_string(image)

                extracted_text += text + "\n"

        finally:
            document.close()

    # Image extraction
    elif extension in [".png", ".jpg", ".jpeg"]:

        image = Image.open(file_path)
        extracted_text = pytesseract.image_to_string(image)

    else:
        raise ValueError("Unsupported file format")

    return extracted_text.strip()
