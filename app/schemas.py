from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class OCRParams(BaseModel):
    languages: Optional[str] = Field(default=None, description="Tesseract languages, e.g., 'eng+hin'")
    psm: Optional[int] = Field(default=None, ge=0, le=13)
    oem: Optional[int] = Field(default=None, ge=0, le=3)
    char_whitelist: Optional[str] = Field(default=None)


class ParsedItemModel(BaseModel):
    name: str
    quantity: Optional[int] = None
    batch_number: Optional[str] = None
    expiry_date: Optional[str] = None


class ParsedReceiptModel(BaseModel):
    items: List[ParsedItemModel]
    all_dates: List[str]
    all_batches: List[str]
    raw_lines: List[str]


class ConfirmRequest(BaseModel):
    source: Optional[str] = None
    items: List[ParsedItemModel]


class ConfirmResponse(BaseModel):
    receipt_id: int
    items_saved: int