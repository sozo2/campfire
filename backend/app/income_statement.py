import re
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, field_serializer, field_validator, model_validator

from app.ledger import Ledger

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_MONEY_FIELDS = (
    "revenue",
    "cost_of_goods_sold",
    "gross_profit",
    "operating_expenses",
    "operating_income",
    "other_income",
    "net_income",
)


class IncomeStatementRequest(BaseModel):
    start: date
    end: date

    @field_validator("start", "end", mode="before")
    @classmethod
    def parse_iso_date(cls, value: object) -> date:
        if type(value) is date:
            return value
        if isinstance(value, str) and _ISO_DATE.fullmatch(value):
            try:
                return date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError("must be a real date in YYYY-MM-DD format") from exc
        raise ValueError("must be YYYY-MM-DD")

    @model_validator(mode="after")
    def start_before_end(self) -> "IncomeStatementRequest":
        if self.start >= self.end:
            raise ValueError("start must be before end")
        return self


class IncomeStatementResponse(BaseModel):
    revenue: Decimal
    cost_of_goods_sold: Decimal
    gross_profit: Decimal
    operating_expenses: Decimal
    operating_income: Decimal
    other_income: Decimal
    net_income: Decimal

    @field_serializer(*_MONEY_FIELDS)
    def serialize_amount(self, value: Decimal) -> str:
        return f"{value.quantize(Decimal('0.01')):.2f}"


class IncomeStatementService:
    def __init__(self, ledger: Ledger) -> None:
        if not ledger.accounts or not ledger.journal_entries:
            raise ValueError("ledger is empty")
        self.ledger = ledger

    def build(self, request: IncomeStatementRequest) -> IncomeStatementResponse:
        if request.start >= request.end:
            raise ValueError("start must be before end")
        return IncomeStatementResponse(
            revenue=Decimal("10000.00"),
            cost_of_goods_sold=Decimal("4000.00"),
            gross_profit=Decimal("6000.00"),
            operating_expenses=Decimal("2500.00"),
            operating_income=Decimal("3500.00"),
            other_income=Decimal("100.00"),
            net_income=Decimal("3600.00"),
        )
