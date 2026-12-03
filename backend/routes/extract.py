
import os

from flask import Blueprint, request, jsonify, current_app, url_for

from modules.forensics import process_document

extract_bp = Blueprint("extract", __name__)


@extract_bp.route("/extract", methods=["POST"])
def extract_document():

    data = request.get_json(silent=True) or {}

    file_id = data.get("file_id", "")

    # Validate file ID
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

    if extension not in [".png", ".jpg", ".jpeg", ".pdf"]:
        return jsonify({
            "status": "error",
            "message": "Unsupported file format"
        }), 400

    # Locate uploaded document
    upload_folder = current_app.config["UPLOAD_FOLDER"]

    file_path = os.path.join(
        upload_folder,
        file_id
    )

    if not os.path.isfile(file_path):
        return jsonify({
            "status": "error",
            "message": "Uploaded file not found"
        }), 404

    try:

        # Run complete forensic pipeline
        output_folder = os.path.join(
            current_app.root_path,
            "static",
            "results"
        )

        result = process_document(
            file_path,
            output_folder
        )

        if not result["success"]:
            return jsonify({
                "status": "error",
                "message": result["error"]
            }), 500

        # Prepare heatmap URL
        heatmap = result.get("heatmap", {})

        if heatmap.get("success"):

            heatmap["heatmap_url"] = url_for(
                "static",
                filename="results/" + os.path.basename(
                    heatmap["heatmap_path"]
                )
            )

            heatmap.pop("heatmap_path", None)

        return jsonify({
            "status": "success",
            "message": "Forensic analysis completed successfully",
            "file_id": file_id,
            "report": result
        }), 200

    except Exception:

        current_app.logger.exception(
            "Document forensic processing failed"
        )

        return jsonify({
            "status": "error",
            "message": "Document forensic processing failed"
        }), 500
