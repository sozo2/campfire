import re
from decimal import Decimal

from fastapi.testclient import TestClient

from app.income_statement import IncomeStatementRequest, IncomeStatementService
from app.ledger import load_ledger
from app.main import app

client = TestClient(app)
_MONEY = re.compile(r"-?\d+\.\d{2}")


def statement(start: str, end: str):
    return IncomeStatementService(load_ledger()).build(
        IncomeStatementRequest(start=start, end=end)
    )


def amount_for(section, number: str) -> Decimal:
    return next(account.amount for account in section.accounts if account.number == number)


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


def test_income_statement_serializes_money_as_two_decimal_strings() -> None:
    response = client.get(
        "/income-statement",
        params={"start": "2026-01-01", "end": "2026-03-31"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["company"] == "Northwind Coffee Roasters"
    assert body["currency"] == "USD"
    amounts = [
        body["revenue"]["accounts"][2]["amount"],
        body["revenue"]["total"],
        body["gross_profit"],
        body["operating_income"],
        body["net_income"],
    ]
    assert all(isinstance(amount, str) and _MONEY.fullmatch(amount) for amount in amounts)


def test_same_day_report_includes_only_that_date() -> None:
    report = statement("2026-01-01", "2026-01-01")

    assert amount_for(report.operating_expenses, "6100") == Decimal("9000.00")
    assert report.revenue.total == Decimal("0.00")
    assert report.gross_profit == Decimal("0.00")
    assert report.operating_income == Decimal("-9000.00")
    assert report.net_income == Decimal("-9000.00")


def test_february_does_not_include_january_rent() -> None:
    report = statement("2026-02-01", "2026-02-28")

    assert amount_for(report.operating_expenses, "6100") == Decimal("0.00")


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
    response = client.get(
        "/income-statement",
        params={"start": "2026-04-01", "end": "2026-01-01"},
    )

    assert response.status_code == 422
    assert "start must be on or before end" in response.text
