# PDF to DOCX Converter

A web application that converts PDF files (including locked/restricted PDFs) into fully editable Word documents (.docx), preserving layout, tables, images, and formatting.

---

## Features

- Upload any PDF via drag & drop or file browser
- Handles locked / restriction-protected PDFs automatically
- Preserves original layout — tables, columns, images, fonts
- Simple one-click Convert and Download flow
- Supports PDFs up to 50 MB

---

## Prerequisites

- Python 3.8 or higher — [Download](https://www.python.org/downloads/)
- pip (comes bundled with Python)

---

## Installation

**1. Clone the repository**

```bash
git clone https://github.com/indra230388/PDF2docx.git
cd PDF2docx
```

**2. (Optional but recommended) Create a virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

---

## Running the Application

```bash
python app.py
```

Then open your browser and go to:

```
http://localhost:5001
```

---

## How to Use

1. **Upload** — Drag and drop a PDF onto the upload area, or click **browse** to select a file.
2. **Convert** — Click the **Convert to DOCX** button. A progress bar shows conversion status.
3. **Download** — Once complete, click **Download DOCX** to save the Word document.

> **Note:** If the PDF is password-protected (requires a password to open), the conversion will return an error. Only restriction-locked PDFs (copy/print locked) are unlocked automatically.

---

## Project Structure

```
PDF2docx/
├── app.py                  # Flask backend — upload, convert, download routes
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Frontend UI
├── uploads/                # Temporary PDF storage (auto-cleaned, not versioned)
└── outputs/                # Converted DOCX files (not versioned)
```

---

## Dependencies

| Package | Purpose |
|---|---|
| Flask | Web framework |
| pdf2docx | PDF to DOCX conversion with layout fidelity |
| pikepdf | Strips print/copy restrictions from locked PDFs |
| Werkzeug | Secure file handling |

---

## Troubleshooting

**Port already in use**

If port 5001 is occupied, change the port at the bottom of `app.py`:

```python
app.run(debug=True, port=5002)  # use any free port
```

**pip install fails for pikepdf**

On some networks, direct PyPI downloads are blocked. Try using a mirror:

```bash
pip install pikepdf --index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

**Large PDF takes long to convert**

`pdf2docx` processes each page individually. A 100-page PDF may take 30–60 seconds. The progress bar will animate while conversion runs in the background.

---

## License

MIT License — free to use and modify.
