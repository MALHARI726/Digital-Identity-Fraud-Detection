
import os
import hashlib
from datetime import datetime

from PIL import Image, ExifTags
import fitz


def calculate_file_hash(file_path):
    """Generate SHA-256 hash of the document."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def extract_metadata(file_path):
    """Extract metadata from image or PDF documents."""

    if not os.path.isfile(file_path):
        return {
            "success": False,
            "error": "Document file not found."
        }

    try:
        extension = os.path.splitext(file_path)[1].lower()

        metadata = {
            "filename": os.path.basename(file_path),
            "file_size_kb": round(
                os.path.getsize(file_path) / 1024, 2
            ),
            "file_hash": calculate_file_hash(file_path),
            "last_modified": datetime.fromtimestamp(
                os.path.getmtime(file_path)
            ).strftime("%Y-%m-%d %H:%M:%S"),
            "file_format": extension.replace(".", "").upper(),
            "exif_data": {},
            "warnings": []
        }

        if extension == ".pdf":

            with fitz.open(file_path) as document:

                metadata["page_count"] = len(document)
                metadata["pdf_metadata"] = document.metadata or {}

                if not document.metadata:
                    metadata["warnings"].append(
                        "No PDF metadata found."
                    )

        elif extension in {".png", ".jpg", ".jpeg"}:

            with Image.open(file_path) as image:

                metadata["image_width"] = image.width
                metadata["image_height"] = image.height
                metadata["image_format"] = image.format
                metadata["color_mode"] = image.mode

                exif = image.getexif()

                for tag_id, value in exif.items():

                    tag_name = ExifTags.TAGS.get(
                        tag_id, str(tag_id)
                    )

                    metadata["exif_data"][tag_name] = str(value)

                if not exif:
                    metadata["warnings"].append(
                        "No EXIF metadata found."
                    )

                if image.width < 300 or image.height < 300:
                    metadata["warnings"].append(
                        "Low image resolution detected."
                    )

        else:
            raise ValueError("Unsupported file format.")

        return {
            "success": True,
            "metadata": metadata
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
