import re
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, field_serializer, field_validator, model_validator

from app.ledger import Account, JournalLine, Ledger

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_REVENUE_SUBTYPES = {"operating_revenue", "contra_revenue"}
_COGS_SUBTYPES = {"cogs"}
_OPERATING_EXPENSE_SUBTYPES = {"operating_expense"}
_OTHER_INCOME_SUBTYPES = {"other_income"}
_STATEMENT_SUBTYPES = (
    _REVENUE_SUBTYPES
    | _COGS_SUBTYPES
    | _OPERATING_EXPENSE_SUBTYPES
    | _OTHER_INCOME_SUBTYPES
)


def as_money(value: Decimal) -> str:
    return f"{value.quantize(Decimal('0.01')):.2f}"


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
    def start_on_or_before_end(self) -> "IncomeStatementRequest":
        if self.start > self.end:
            raise ValueError("start must be on or before end")
        return self


class AccountBalance(BaseModel):
    number: str
    name: str
    amount: Decimal

    @field_serializer("amount")
    def serialize_amount(self, value: Decimal) -> str:
        return as_money(value)


class AccountSection(BaseModel):
    accounts: list[AccountBalance]
    total: Decimal

    @field_serializer("total")
    def serialize_total(self, value: Decimal) -> str:
        return as_money(value)


class IncomeStatementResponse(BaseModel):
    company: str
    currency: str
    revenue: AccountSection
    cost_of_goods_sold: AccountSection
    gross_profit: Decimal
    operating_expenses: AccountSection
    operating_income: Decimal
    other_income: AccountSection
    net_income: Decimal

    @field_serializer("gross_profit", "operating_income", "net_income")
    def serialize_amount(self, value: Decimal) -> str:
        return as_money(value)


class IncomeStatementService:
    def __init__(self, ledger: Ledger) -> None:
        self.ledger = ledger
        self._accounts_by_number = _index_accounts(ledger.accounts)

    def build(self, request: IncomeStatementRequest) -> IncomeStatementResponse:
        if request.start > request.end:
            raise ValueError("start must be on or before end")

        balances = self._account_balances(request.start, request.end)
        revenue = self._account_section(balances, _REVENUE_SUBTYPES)
        cost_of_goods_sold = self._account_section(balances, _COGS_SUBTYPES)
        operating_expenses = self._account_section(balances, _OPERATING_EXPENSE_SUBTYPES)
        other_income = self._account_section(balances, _OTHER_INCOME_SUBTYPES)
        gross_profit = revenue.total - cost_of_goods_sold.total
        operating_income = gross_profit - operating_expenses.total
        net_income = operating_income + other_income.total

        return IncomeStatementResponse(
            company=self.ledger.company,
            currency=self.ledger.currency,
            revenue=revenue,
            cost_of_goods_sold=cost_of_goods_sold,
            gross_profit=gross_profit,
            operating_expenses=operating_expenses,
            operating_income=operating_income,
            other_income=other_income,
            net_income=net_income,
        )

    def _account_balances(self, start: date, end: date) -> dict[str, Decimal]:
        balances = {
            account.number: Decimal("0.00")
            for account in self.ledger.accounts
            if account.subtype in _STATEMENT_SUBTYPES
        }

        for entry in self.ledger.journal_entries:
            if entry.status != "posted":
                continue
            if entry.date < start or entry.date > end:
                continue
            for line in entry.lines:
                account = self._accounts_by_number.get(line.account)
                if account is None:
                    raise ValueError(f"unknown account {line.account}")
                if account.type not in {"revenue", "expense"}:
                    continue
                if account.subtype not in _STATEMENT_SUBTYPES:
                    raise ValueError(
                        f"account {account.number} has no income statement section"
                    )
                balances[account.number] += _line_amount(account, line)

        return balances

    def _account_section(
        self,
        balances: dict[str, Decimal],
        subtypes: set[str],
    ) -> AccountSection:
        accounts = [
            AccountBalance(
                number=account.number,
                name=account.name,
                amount=balances[account.number],
            )
            for account in self.ledger.accounts
            if account.subtype in subtypes
        ]
        accounts.sort(key=lambda account: account.number)
        total = sum((account.amount for account in accounts), Decimal("0.00"))
        return AccountSection(accounts=accounts, total=total)


def _index_accounts(accounts: list[Account]) -> dict[str, Account]:
    indexed: dict[str, Account] = {}
    for account in accounts:
        if account.number in indexed:
            raise ValueError(f"duplicate account number {account.number}")
        indexed[account.number] = account
    return indexed


def _line_amount(account: Account, line: JournalLine) -> Decimal:
    if account.type == "revenue":
        return line.credit - line.debit
    if account.type == "expense":
        return line.debit - line.credit
    raise ValueError(f"account {account.number} is not an income statement account")
