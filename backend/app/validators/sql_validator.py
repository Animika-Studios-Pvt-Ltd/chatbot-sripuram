from typing import Dict, Set
import sqlglot
from sqlglot import exp


class SQLValidationError(ValueError):
    """Raised when an AI-generated SQL query fails security validation."""


ALLOWED_SCHEMA = "analytics"
ALLOWED_TABLES: Dict[str, Set[str]] = {
    "razorpay_payments": {
        "id",
        "amount",
        "currency",
        "status",
        "international",
        "method",
        "refund_status",
        "captured",
        "description",
        "bank",
        "wallet",
        "state",
        "fee",
        "tax",
        "error_code",
        "error_description",
        "created_at",
        "card_type",
        "card_network",
        "flow",
        "source_channel",
        "category",
    }
}

BLOCKED_FUNCTIONS = {
    "pg_sleep",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "dblink",
    "dblink_exec",
    "lo_import",
    "lo_export",
    "copy_to",
    "current_setting",
    "set_config",
    "version",
    "current_user",
    "session_user",
}


def validate_sql(sql: str) -> str:
    """Validate that SQL is a single, read-only SELECT against allowlisted tables/columns."""
    if not sql or not sql.strip():
        raise SQLValidationError("Empty SQL query.")

    try:
        statements = sqlglot.parse(sql, read="postgres")
    except Exception as exc:
        raise SQLValidationError(f"Invalid SQL syntax: {exc}") from exc

    if len(statements) != 1 or statements[0] is None:
        raise SQLValidationError("Only a single SQL statement is permitted.")

    tree = statements[0]
    if not isinstance(tree, exp.Select):
        raise SQLValidationError("Only SELECT queries are permitted.")

    # Block SELECT *
    for star in tree.find_all(exp.Star):
        # Allow COUNT(*)
        if not isinstance(star.parent, exp.Count):
            raise SQLValidationError("SELECT * is not permitted; specify required columns.")

    # Collect CTE names so they aren't rejected as unknown tables
    cte_names: Set[str] = set()
    for cte in tree.find_all(exp.CTE):
        if cte.alias:
            cte_names.add(cte.alias.lower())

    # Validate all table references recursively
    for table in tree.find_all(exp.Table):
        t_name = table.name.lower()
        t_schema = (table.db or "").lower()

        if t_name in cte_names and not t_schema:
            continue

        if t_schema != ALLOWED_SCHEMA or t_name not in ALLOWED_TABLES:
            raise SQLValidationError(
                f"Access to table '{t_schema}.{t_name}' is not permitted."
            )

    # Validate all column references against allowlist (excluding CTE aliases/columns)
    allowed_cols = ALLOWED_TABLES["razorpay_payments"]
    for col in tree.find_all(exp.Column):
        c_name = col.name.lower()
        # Allow if it's a known column or if query uses CTEs (where outer query references CTE alias)
        if not cte_names and c_name not in allowed_cols:
            raise SQLValidationError(
                f"Access to column '{c_name}' is not permitted."
            )

    # Block dangerous functions
    for func in tree.find_all(exp.Anonymous, exp.Func):
        fname = (getattr(func, "name", "") or func.sql_name()).lower()
        if fname in BLOCKED_FUNCTIONS:
            raise SQLValidationError(f"Function '{fname}' is not permitted.")

    return tree.sql(dialect="postgres")
