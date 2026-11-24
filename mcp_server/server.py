"""MCP server: lets an AI assistant (Claude Desktop, Claude Code) use the desk's tools in a standard way.

MCP (Model Context Protocol) is a common plug format for AI tools. The REST API in api/main.py is the same
desk for ordinary programs (Postman, n8n, the web app). Both call desk/tools.py.

All six tools are read-only: none moves money. Prototype on synthetic data; no production users.

Run (stdio, for Claude Desktop or Claude Code):  .venv\\Scripts\\python -m mcp_server.server
"""
from __future__ import annotations

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from desk import db, tools

READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

server = MCPServer(
    name="dispute-desk",
    title="Merchant Dispute and Complaint Desk",
    instructions="Tools for triaging UPI and card payment disputes and complaints on synthetic data. "
                 "Read-only: they fetch records, compute deadlines in code and build evidence packs. They never move money.",
    version="0.1.0",
)


def _call(name: str, **args) -> dict:
    with db.session() as conn:
        return tools.run_tool(conn, name, args)


@server.tool(annotations=READ_ONLY)
def classify_case(case_id: str) -> dict:
    """Facts that decide the case type (channel, rail, UPI flow, reason code, mandate type, customer text) and the list of case types."""
    return _call("classify_case", case_id=case_id)


@server.tool(annotations=READ_ONLY)
def get_transaction(case_id: str) -> dict:
    """The case intake, the payment record, the merchant and any refund records."""
    return _call("get_transaction", case_id=case_id)


@server.tool(annotations=READ_ONLY)
def get_mandate(case_id: str | None = None, mandate_id: str | None = None) -> dict:
    """The mandate behind a payment (AutoPay, Reserve Pay or AI agent) with code-run checks: signature, expiry, caps, allowlist, spend guard, hash chain."""
    return _call("get_mandate", case_id=case_id, mandate_id=mandate_id)


@server.tool(annotations=READ_ONLY)
def check_deadline(case_id: str, case_type: str) -> dict:
    """The governing deadline, computed in code from the rules table, with its citation and verify flag."""
    return _call("check_deadline", case_id=case_id, case_type=case_type)


@server.tool(annotations=READ_ONLY)
def get_rule(rule_id: str | None = None, query: str | None = None) -> dict:
    """A rule by id or keywords, with its citation and status (checked, verify or merchant policy)."""
    return _call("get_rule", rule_id=rule_id, query=query)


@server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False))
def build_packet(case_id: str) -> dict:
    """Builds and saves a new version of the evidence pack for a case (it only adds a record; nothing is changed or deleted)."""
    return _call("build_packet", case_id=case_id)


if __name__ == "__main__":
    server.run()
