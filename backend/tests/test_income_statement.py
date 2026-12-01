from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.income_statement import IncomeStatementRequest, IncomeStatementService
from app.ledger import JournalEntry, JournalLine, load_ledger
from app.main import app

client = TestClient(app)


def statement(start: str, end: str):
    return IncomeStatementService(load_ledger()).build(
        IncomeStatementRequest(start=start, end=end)
    )


def amount_for(section, number: str) -> Decimal:
    return next(account.amount for account in section.accounts if account.number == number)


def test_ledger_loads() -> None:
    ledger = load_ledger()

    assert ledger.company == "Northwind Coffee Roasters"
    assert ledger.currency == "USD"
    assert len(ledger.accounts) == 15
    assert len(ledger.journal_entries) == 25
    assert ledger.journal_entries[0].date == date(2025, 12, 15)
    assert ledger.journal_entries[0].lines[0].debit == Decimal("5000.00")


def test_request_rejects_bad_date_format() -> None:
    with pytest.raises(ValidationError):
        IncomeStatementRequest(start="01/01/2026", end="2026-03-31")


def test_request_rejects_start_after_end_and_allows_same_day() -> None:
    with pytest.raises(ValidationError, match="start must be on or before end"):
        IncomeStatementRequest(start="2026-03-31", end="2026-01-01")

    request = IncomeStatementRequest(start="2026-01-01", end="2026-01-01")
    assert request.start == request.end == date(2026, 1, 1)


def test_first_quarter_income_statement() -> None:
    report = statement("2026-01-01", "2026-03-31")

    assert [(account.number, account.amount) for account in report.revenue.accounts] == [
        ("4000", Decimal("35650.75")),
        ("4100", Decimal("3000.00")),
        ("4900", Decimal("-800.25")),
    ]
    assert report.revenue.total == Decimal("37850.50")
    assert amount_for(report.cost_of_goods_sold, "5000") == Decimal("14272.75")
    assert report.cost_of_goods_sold.total == Decimal("14272.75")
    assert report.gross_profit == Decimal("23577.75")
    assert amount_for(report.operating_expenses, "6000") == Decimal("55500.00")
    assert amount_for(report.operating_expenses, "6100") == Decimal("9000.00")
    assert amount_for(report.operating_expenses, "6200") == Decimal("1099.97")
    assert amount_for(report.operating_expenses, "6300") == Decimal("2500.10")
    assert report.operating_expenses.total == Decimal("68100.07")
    assert report.operating_income == Decimal("-44522.32")
    assert amount_for(report.other_income, "7000") == Decimal("42.18")
    assert report.other_income.total == Decimal("42.18")
    assert report.net_income == Decimal("-44480.14")


def test_income_statement_serializes_money_with_two_decimals() -> None:
    response = client.get(
        "/income-statement",
        params={"start": "2026-01-01", "end": "2026-03-31"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["company"] == "Northwind Coffee Roasters"
    assert body["currency"] == "USD"
    assert body["revenue"]["accounts"][2] == {
        "number": "4900",
        "name": "Sales Returns & Discounts",
        "amount": "-800.25",
    }
    assert body["revenue"]["total"] == "37850.50"
    assert body["gross_profit"] == "23577.75"
    assert body["operating_income"] == "-44522.32"
    assert body["net_income"] == "-44480.14"


def test_same_day_report_includes_only_that_date() -> None:
    report = statement("2026-01-01", "2026-01-01")

    assert amount_for(report.operating_expenses, "6100") == Decimal("9000.00")
    assert report.revenue.total == Decimal("0.00")
    assert report.gross_profit == Decimal("0.00")
    assert report.operating_income == Decimal("-9000.00")
    assert report.net_income == Decimal("-9000.00")


def test_void_entries_and_unrelated_memos_are_left_as_recorded() -> None:
    report = statement("2026-02-01", "2026-02-28")

    assert amount_for(report.revenue, "4000") == Decimal("8200.00")
    assert amount_for(report.revenue, "4900") == Decimal("-650.25")
    assert amount_for(report.operating_expenses, "6100") == Decimal("0.00")


def test_draft_entries_are_excluded() -> None:
    report = statement("2026-03-01", "2026-03-31")

    assert amount_for(report.operating_expenses, "6000") == Decimal("18500.00")


def test_period_with_no_activity_returns_zero_accounts() -> None:
    report = statement("2024-06-01", "2024-06-01")

    assert [account.amount for account in report.revenue.accounts] == [
        Decimal("0.00"),
        Decimal("0.00"),
        Decimal("0.00"),
    ]
    assert report.revenue.total == Decimal("0.00")
    assert report.cost_of_goods_sold.total == Decimal("0.00")
    assert report.operating_expenses.total == Decimal("0.00")
    assert report.other_income.total == Decimal("0.00")
    assert report.gross_profit == Decimal("0.00")
    assert report.operating_income == Decimal("0.00")
    assert report.net_income == Decimal("0.00")


def test_empty_journal_still_returns_a_zero_statement() -> None:
    ledger = load_ledger().model_copy(update={"journal_entries": []})
    report = IncomeStatementService(ledger).build(
        IncomeStatementRequest(start="2026-01-01", end="2026-03-31")
    )

    assert len(report.revenue.accounts) == 3
    assert report.revenue.total == Decimal("0.00")
    assert report.net_income == Decimal("0.00")


def test_unknown_account_raises() -> None:
    ledger = load_ledger()
    broken = ledger.model_copy(
        update={
            "journal_entries": [
                JournalEntry(
                    id="JE-X",
                    date=date(2026, 1, 2),
                    status="posted",
                    memo="",
                    lines=[
                        JournalLine(
                            account="9999",
                            debit=Decimal("0.00"),
                            credit=Decimal("10.00"),
                        )
                    ],
                )
            ]
        }
    )

    with pytest.raises(ValueError, match="unknown account 9999"):
        IncomeStatementService(broken).build(
            IncomeStatementRequest(start="2026-01-01", end="2026-01-31")
        )


def test_income_statement_rejects_bad_date_format() -> None:
    response = client.get(
        "/income-statement",
        params={"start": "March 1, 2026", "end": "2026-03-31"},
    )

    assert response.status_code == 422
    assert "YYYY-MM-DD" in response.text


def test_income_statement_rejects_impossible_date() -> None:
    response = client.get(
        "/income-statement",
        params={"start": "2026-02-31", "end": "2026-03-31"},
    )

    assert response.status_code == 422


def test_income_statement_rejects_start_after_end() -> None:
    inverted = client.get(
        "/income-statement",
        params={"start": "2026-04-01", "end": "2026-01-01"},
    )
    same_day = client.get(
        "/income-statement",
        params={"start": "2026-01-01", "end": "2026-01-01"},
    )

    assert inverted.status_code == 422
    assert "start must be on or before end" in inverted.text
    assert same_day.status_code == 200
