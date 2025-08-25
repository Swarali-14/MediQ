from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


DATE_PATTERNS = [
    re.compile(r"\b(\d{1,2})[\-/](\d{1,2})[\-/](\d{2,4})\b"),  # DD/MM/YYYY or MM-YY
    re.compile(r"\b(\d{4})[\-/](\d{1,2})[\-/](\d{1,2})\b"),  # YYYY-MM-DD
]

EXPIRY_HINTS = re.compile(r"\b(exp|expiry|expires|valid\s*till|use\s*by)\b", re.IGNORECASE)
BATCH_HINTS = re.compile(r"\b(batch\s*no\.?|batch|lot\s*no\.?|lot|bno\.?|b\.no\.?)\b", re.IGNORECASE)
QTY_HINTS = re.compile(r"\b(qty|quantity|pcs|pack|x)\b", re.IGNORECASE)

# Quantity like: x2, 2x, Qty: 3, QTY-4, or trailing number
QTY_PATTERNS = [
    re.compile(r"\bx\s*(\d+)\b", re.IGNORECASE),
    re.compile(r"\b(\d+)\s*x\b", re.IGNORECASE),
    re.compile(r"\bqty\s*[:\-]?\s*(\d+)\b", re.IGNORECASE),
    re.compile(r"\bquantity\s*[:\-]?\s*(\d+)\b", re.IGNORECASE),
    re.compile(r"\b(\d+)\s*(pcs|pack|packs)\b", re.IGNORECASE),
    re.compile(r"\b(\d{1,3})\b$"),
]

BATCH_PATTERNS = [
    re.compile(r"\b(?:batch\s*no\.?|bno\.?|b\.no\.?|batch|lot\s*no\.?|lot)\s*[:\-#]?\s*([A-Za-z0-9\-_/]+)", re.IGNORECASE),
]


@dataclass
class ParsedItem:
    name: str
    quantity: Optional[int]
    batch_number: Optional[str]
    expiry_date: Optional[str]  # ISO date string if parsed


@dataclass
class ParsedReceipt:
    items: List[ParsedItem]
    all_dates: List[str]
    all_batches: List[str]
    raw_lines: List[str]


def _normalize_date(day: int, month: int, year: int) -> Optional[str]:
    if year < 100:
        year += 2000 if year < 70 else 1900
    try:
        dt = datetime(year, month, day)
        return dt.date().isoformat()
    except Exception:
        return None


def _extract_dates(line: str) -> List[str]:
    results: List[str] = []
    for pat in DATE_PATTERNS:
        for m in pat.finditer(line):
            groups = m.groups()
            if len(groups) == 3:
                if pat.pattern.startswith("\\b(\\d{1,2})"):
                    day, month, year = int(groups[0]), int(groups[1]), int(groups[2])
                else:
                    year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                iso = _normalize_date(day, month, year)
                if iso:
                    results.append(iso)
    return results


def _extract_quantity(line: str) -> Optional[int]:
    for pat in QTY_PATTERNS:
        m = pat.search(line)
        if m:
            try:
                return int(m.group(1))
            except Exception:
                continue
    return None


def _extract_batch(line: str) -> Optional[str]:
    for pat in BATCH_PATTERNS:
        m = pat.search(line)
        if m:
            return m.group(1).strip()
    return None


def _clean_item_name(line: str) -> str:
    # Remove qty/batch/expiry hints to leave the name
    clean = EXPIRY_HINTS.sub(" ", line)
    clean = BATCH_HINTS.sub(" ", clean)
    clean = QTY_HINTS.sub(" ", clean)
    clean = re.sub(r"\s{2,}", " ", clean)
    return clean.strip(" -:|")


def parse_receipt_text(text: str) -> ParsedReceipt:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    items: List[ParsedItem] = []
    all_dates: List[str] = []
    all_batches: List[str] = []

    # Heuristic: many receipts list one item per line
    for line in lines:
        dates = _extract_dates(line)
        batch = _extract_batch(line)
        qty = _extract_quantity(line)
        name = _clean_item_name(line)

        all_dates.extend(dates)
        if batch:
            all_batches.append(batch)

        if name:
            # Attach date to item only if line strongly hints expiry
            expiry = dates[0] if (dates and EXPIRY_HINTS.search(line)) else None
            items.append(ParsedItem(name=name, quantity=qty, batch_number=batch, expiry_date=expiry))

    return ParsedReceipt(items=items, all_dates=list(dict.fromkeys(all_dates)), all_batches=list(dict.fromkeys(all_batches)), raw_lines=lines)