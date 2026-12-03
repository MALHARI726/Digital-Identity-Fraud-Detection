

import os

from flask import Blueprint, request, jsonify, current_app
from backend.ocr.extractor import extract_text

extract_bp = Blueprint("extract", __name__)


@extract_bp.route("/extract", methods=["POST"])
def extract_document():

    data = request.get_json(silent=True) or {}
    file_id = data.get("file_id", "")

    if not isinstance(file_id, str) or not file_id:
        return jsonify({
            "status": "error",
            "message": "file_id is required"
        }), 400

    # Prevent path traversal
    if os.path.basename(file_id) != file_id:
        return jsonify({
            "status": "error",
            "message": "Invalid file_id"
        }), 400

    extension = os.path.splitext(file_id)[1].lower()

    if extension not in {".png", ".jpg", ".jpeg", ".pdf"}:
        return jsonify({
            "status": "error",
            "message": "Unsupported file format"
        }), 400

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    file_path = os.path.join(upload_folder, file_id)

    if not os.path.isfile(file_path):
        return jsonify({
            "status": "error",
            "message": "Uploaded file not found"
        }), 404

    try:
        extracted_text = extract_text(file_path)

        return jsonify({
            "status": "success",
            "file_id": file_id,
            "extracted_text": extracted_text
        }), 200

    except Exception:
        current_app.logger.exception("Document extraction failed")

        return jsonify({
            "status": "error",
            "message": "Document text extraction failed"
        }), 500
