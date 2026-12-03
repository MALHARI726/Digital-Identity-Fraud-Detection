
import os
import hashlib
from datetime import datetime
from PIL import Image, ExifTags


def calculate_file_hash(file_path):
    """Generate SHA-256 hash of the uploaded document."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def extract_metadata(file_path):
    """Extract image metadata for forensic analysis."""

    if not os.path.isfile(file_path):
        return {
            "success": False,
            "error": "Document file not found."
        }

    try:
        with Image.open(file_path) as image:

            metadata = {
                "filename": os.path.basename(file_path),
                "file_size": round(os.path.getsize(file_path) / 1024, 2),
                "file_hash": calculate_file_hash(file_path),
                "image_format": image.format,
                "image_width": image.width,
                "image_height": image.height,
                "color_mode": image.mode,
                "last_modified": datetime.fromtimestamp(
                    os.path.getmtime(file_path)
                ).strftime("%Y-%m-%d %H:%M:%S"),
                "exif_data": {},
                "warnings": []
            }

            # Extract EXIF information
            exif_data = image.getexif()

            for tag_id, value in exif_data.items():

                tag_name = ExifTags.TAGS.get(
                    tag_id, str(tag_id)
                )

                metadata["exif_data"][tag_name] = str(value)

            # Check metadata availability
            if not exif_data:
                metadata["warnings"].append(
                    "No EXIF metadata found."
                )

            if image.width < 300 or image.height < 300:
                metadata["warnings"].append(
                    "Low image resolution detected."
                )

            return {
                "success": True,
                "metadata": metadata
            }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
