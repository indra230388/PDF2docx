import os
import uuid
import pikepdf
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename
from pdf2docx import Converter

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
OUTPUT_FOLDER = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf"}
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def unlock_pdf(src_path, dst_path):
    """Remove password/restrictions from PDF using pikepdf, return True if modified."""
    try:
        with pikepdf.open(src_path, allow_overwriting_input=False) as pdf:
            # Check if encrypted or has restrictions
            if pdf.is_encrypted or pdf.encryption:
                pdf.save(dst_path)
                return True
    except pikepdf.PasswordError:
        raise ValueError("PDF is password-protected. Please provide the password.")
    except Exception:
        pass
    return False


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/convert", methods=["POST"])
def convert():
    if "file" not in request.files:
        return jsonify({"error": "No file provided."}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are accepted."}), 400

    job_id = uuid.uuid4().hex
    original_name = secure_filename(file.filename)
    base_name = original_name.rsplit(".", 1)[0]

    pdf_path = os.path.join(UPLOAD_FOLDER, f"{job_id}.pdf")
    unlocked_path = os.path.join(UPLOAD_FOLDER, f"{job_id}_unlocked.pdf")
    docx_path = os.path.join(OUTPUT_FOLDER, f"{job_id}.docx")

    try:
        file.save(pdf_path)

        # Attempt to strip restrictions (print-locked, copy-locked, etc.)
        modified = unlock_pdf(pdf_path, unlocked_path)
        source_pdf = unlocked_path if modified else pdf_path

        cv = Converter(source_pdf)
        cv.convert(docx_path, start=0, end=None)
        cv.close()

        return jsonify({
            "job_id": job_id,
            "original_name": base_name,
            "message": "Conversion successful."
        })

    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception as e:
        return jsonify({"error": f"Conversion failed: {str(e)}"}), 500
    finally:
        # Clean up uploaded files, keep output for download
        for path in (pdf_path, unlocked_path):
            if os.path.exists(path):
                os.remove(path)


@app.route("/download/<job_id>/<filename>")
def download(job_id, filename):
    # Sanitize to prevent path traversal
    safe_job_id = secure_filename(job_id)
    safe_filename = secure_filename(filename)
    if not safe_filename.endswith(".docx"):
        safe_filename += ".docx"

    docx_path = os.path.join(OUTPUT_FOLDER, f"{safe_job_id}.docx")
    if not os.path.exists(docx_path):
        return jsonify({"error": "File not found. Please convert again."}), 404

    return send_file(
        docx_path,
        as_attachment=True,
        download_name=safe_filename,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)
