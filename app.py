
import os

from flask import Flask, jsonify, send_from_directory
from backend.routes.upload import upload_bp
from backend.routes.extract import extract_bp

app = Flask(__name__)
FRONTEND_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "frontend"
)
# Upload configuration
app.config["UPLOAD_FOLDER"] = os.path.join(
    app.root_path, "uploads"
)

# Maximum upload size: 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Register APIs
app.register_blueprint(upload_bp)
app.register_blueprint(extract_bp)


@app.route("/", methods=["GET"])
def home():
    return send_from_directory(FRONTEND_FOLDER, "index.html")


@app.route("/<path:filename>", methods=["GET"])
def frontend_files(filename):
    return send_from_directory(FRONTEND_FOLDER, filename)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "VERIDEX Backend"
    }), 200


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "status": "error",
        "message": "File size exceeds the 10 MB limit"
    }), 413


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )

