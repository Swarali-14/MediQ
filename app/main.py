from __future__ import annotations

from io import BytesIO
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

from .config import settings
from .db import Item, Receipt, get_session, init_db
from .ocr import run_ocr
from .parser import parse_receipt_text
from .schemas import ConfirmRequest, ConfirmResponse, OCRParams, ParsedReceiptModel


app = FastAPI(title="Receipt OCR API")

if settings.api.enable_cors_all:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.on_event("startup")
async def on_startup() -> None:
    init_db()


@app.post("/scan", response_model=ParsedReceiptModel)
async def scan_receipt(
    file: UploadFile = File(...),
    languages: Optional[str] = None,
    psm: Optional[int] = None,
    oem: Optional[int] = None,
    char_whitelist: Optional[str] = None,
):
    try:
        content = await file.read()
        image = Image.open(BytesIO(content))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}")

    text = run_ocr(
        image=image,
        languages=languages,
        psm=psm,
        oem=oem,
        char_whitelist=char_whitelist,
    )

    parsed = parse_receipt_text(text)
    return ParsedReceiptModel.model_validate(parsed)  # type: ignore[arg-type]


@app.post("/confirm", response_model=ConfirmResponse)
async def confirm_receipt(payload: ConfirmRequest):
    if not payload.items:
        raise HTTPException(status_code=400, detail="No items to save")

    with get_session() as session:
        receipt = Receipt(source=payload.source)
        session.add(receipt)
        session.flush()  # obtain receipt.id

        for it in payload.items:
            item = Item(
                receipt_id=receipt.id,
                name=it.name,
                quantity=it.quantity,
                batch_number=it.batch_number,
                expiry_date=it.expiry_date,
            )
            session.add(item)

        items_count = len(payload.items)

    return ConfirmResponse(receipt_id=receipt.id, items_saved=items_count)