from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from app.income_statement import (
    IncomeStatementRequest,
    IncomeStatementResponse,
    IncomeStatementService,
)
from app.ledger import load_ledger

statements = IncomeStatementService(load_ledger())

app = FastAPI(title="Campfire")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/income-statement", response_model=IncomeStatementResponse)
def income_statement(
    request: Annotated[IncomeStatementRequest, Query()],
) -> IncomeStatementResponse:
    return statements.build(request)
