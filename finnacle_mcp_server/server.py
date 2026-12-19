"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (empty: no inputs accepted)."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: none (the tool takes no parameters).
    Returns: a JSON list of the asker's expense claims, newest first (sorted by expense_date descending).
    Each claim has these fields:
    - claim_id: the unique claim identifier (for example EXP-0033)
    - employee_id: who filed the claim (for example E017)
    - expense_date: when the expense occurred, in YYYY-MM-DD format
    - vendor: the business where the expense was made
    - category: expense type (for example meal, local_conveyance, client_entertainment)
    - amount: cost in rupees (number)
    - status: approval status (for example pending, approved)
    - decided_by: who approved it, or empty if pending
    - submitted_on: when the claim was filed, in YYYY-MM-DD format

    Use this tool when an employee asks about their expense claims, reimbursements, or pending approvals.
    """
    # Step 4: Read and validate the asker
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata. Cannot retrieve claims without knowing who is asking.")

    # Step 5: Validate the input (empty check)
    checked = GetMyExpenseClaimsInput()

    # Step 6: Read and filter the CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    if not claims_file.exists():
        raise FileNotFoundError(f"Expense claims file not found: {claims_file}")

    claims = []
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claims.append(row)

    # Step 7: Sort claims newest first
    claims = sorted(claims, key=lambda c: c["expense_date"], reverse=True)

    # Step 8: Log the result
    logger.info("get_my_expense_claims called by %s, returning %d claims", asker_id, len(claims))

    # Step 9: Return as JSON
    return json.dumps(claims, ensure_ascii=False)

