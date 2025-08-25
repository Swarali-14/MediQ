## Receipt OCR API

FastAPI-based OCR service using Tesseract and pytesseract. Supports English + Hindi (configurable), preprocessing via OpenCV, and parsing of items, quantities, batch numbers, and expiry dates. Includes endpoints to scan and confirm/save to SQLite.

### Prerequisites
- Python 3.10 (virtual environment)
- Tesseract installed and accessible on PATH, or set `TESSERACT_CMD` in `.env`
- For Windows, e.g.: `C:\\Program Files\\Tesseract-OCR\\tesseract.exe`

### Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env  # adjust values as needed
```

### Run
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### API
- POST `/scan`
  - Form-data file field name: `file`
  - Optional query params: `languages`, `psm`, `oem`, `char_whitelist`
  - Response: parsed receipt including items and detected dates/batches

- POST `/confirm`
  - JSON body: `{ "source": "camera-1", "items": [ {"name": "Paracetamol 500mg", "quantity": 2, "batch_number": "B123", "expiry_date": "2025-03-31" } ] }`
  - Saves to SQLite and returns `receipt_id`

### Notes
- Preprocessing can be adjusted via `.env` (resize factor, threshold method).
- For Hindi OCR, ensure the `hin` traineddata is installed in Tesseract.
- Character whitelist can help constrain OCR to receipt-friendly characters.