from datetime import date
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel

LEDGER_PATH = Path(__file__).resolve().parents[2] / "ledger.json"


class Account(BaseModel):
    number: str
    name: str
    type: str
    subtype: str
    is_active: bool


class JournalLine(BaseModel):
    account: str
    debit: Decimal
    credit: Decimal


class JournalEntry(BaseModel):
    id: str
    date: date
    status: str
    memo: str
    lines: list[JournalLine]


class Ledger(BaseModel):
    company: str
    currency: str
    accounts: list[Account]
    journal_entries: list[JournalEntry]


def load_ledger(path: Path = LEDGER_PATH) -> Ledger:
    return Ledger.model_validate_json(path.read_text())
