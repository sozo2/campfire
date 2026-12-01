from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.income_statement import IncomeStatementRequest, IncomeStatementService
from app.ledger import load_ledger
from app.main import app

client = TestClient(app)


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


def test_request_rejects_start_that_is_not_before_end() -> None:
    with pytest.raises(ValidationError, match="start must be before end"):
        IncomeStatementRequest(start="2026-03-31", end="2026-01-01")

    with pytest.raises(ValidationError, match="start must be before end"):
        IncomeStatementRequest(start="2026-01-01", end="2026-01-01")


def test_income_statement_returns_placeholder_figures() -> None:
    response = client.get(
        "/income-statement",
        params={"start": "2026-01-01", "end": "2026-03-31"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "revenue": "10000.00",
        "cost_of_goods_sold": "4000.00",
        "gross_profit": "6000.00",
        "operating_expenses": "2500.00",
        "operating_income": "3500.00",
        "other_income": "100.00",
        "net_income": "3600.00",
    }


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


def test_income_statement_rejects_start_that_is_not_before_end() -> None:
    inverted = client.get(
        "/income-statement",
        params={"start": "2026-04-01", "end": "2026-01-01"},
    )
    same_day = client.get(
        "/income-statement",
        params={"start": "2026-01-01", "end": "2026-01-01"},
    )

    assert inverted.status_code == 422
    assert "start must be before end" in inverted.text
    assert same_day.status_code == 422
    assert "start must be before end" in same_day.text


def test_service_keeps_the_loaded_ledger() -> None:
    ledger = load_ledger()
    service = IncomeStatementService(ledger)
    statement = service.build(
        IncomeStatementRequest(start="2026-01-01", end="2026-03-31")
    )

    assert service.ledger is ledger
    assert statement.net_income == Decimal("3600.00")
