from typing import Any, Dict, List, Optional
from app.services.database_service import execute_readonly_query


def _date_filter_sql(start_date: Optional[str], end_date: Optional[str]) -> tuple[str, Dict[str, Any]]:
    clauses: List[str] = []
    params: Dict[str, Any] = {}
    if start_date:
        clauses.append("created_at >= :start_date")
        params["start_date"] = start_date
    if end_date:
        clauses.append("created_at < (:end_date::date + INTERVAL '1 day')")
        params["end_date"] = end_date
    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where_sql, params


def get_kpi_summary(start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
    """Return core Power BI-aligned KPIs for an optional date range."""
    where_sql, params = _date_filter_sql(start_date, end_date)
    sql = f"""
        SELECT
            COALESCE(SUM(amount) FILTER (WHERE status = 'captured'), 0) AS collected_revenue,
            COALESCE(SUM(fee), 0) AS razorpay_fees,
            COALESCE(SUM(tax), 0) AS total_tax,
            COALESCE(SUM(amount) FILTER (WHERE status = 'captured'), 0)
                - COALESCE(SUM(fee), 0) - COALESCE(SUM(tax), 0) AS net_after_fees,
            COALESCE(SUM(amount) FILTER (WHERE status = 'failed'), 0) AS failed_amount,
            COALESCE(SUM(amount) FILTER (WHERE status = 'refunded'), 0) AS refunded_amount,
            COUNT(*) AS total_attempts,
            COUNT(*) FILTER (WHERE status = 'captured') AS successful_payments,
            COUNT(*) FILTER (WHERE status = 'failed') AS failed_payments,
            ROUND(
                COALESCE(SUM(amount) FILTER (WHERE status = 'captured'), 0)
                / NULLIF(COUNT(*) FILTER (WHERE status = 'captured'), 0), 2
            ) AS average_payment,
            ROUND(
                (COUNT(*) FILTER (WHERE status = 'captured')::numeric / NULLIF(COUNT(*), 0)) * 100, 2
            ) AS success_rate_pct
        FROM analytics.razorpay_payments
        {where_sql}
    """
    rows = execute_readonly_query(sql, params)
    return {k: (float(v) if v is not None else 0.0) for k, v in rows[0].items()} if rows else {}


def get_monthly_revenue(months: int = 12) -> List[Dict[str, Any]]:
    """Return monthly captured revenue, attempts, and success rate."""
    sql = """
        SELECT
            TO_CHAR(DATE_TRUNC('month', created_at), 'YYYY-MM') AS month,
            COALESCE(SUM(amount) FILTER (WHERE status = 'captured'), 0)::float AS collected_revenue,
            COUNT(*) AS total_attempts,
            COUNT(*) FILTER (WHERE status = 'captured') AS successful_payments,
            COUNT(*) FILTER (WHERE status = 'failed') AS failed_payments,
            ROUND(
                (COUNT(*) FILTER (WHERE status = 'captured')::numeric / NULLIF(COUNT(*), 0)) * 100, 2
            )::float AS success_rate_pct
        FROM analytics.razorpay_payments
        GROUP BY DATE_TRUNC('month', created_at)
        ORDER BY DATE_TRUNC('month', created_at) DESC
        LIMIT :limit
    """
    rows = execute_readonly_query(sql, {"limit": max(1, min(months, 60))})
    return list(reversed(rows))


def get_payment_method_breakdown(
    start_date: Optional[str] = None, end_date: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Return captured revenue and counts grouped by payment method."""
    where_sql, params = _date_filter_sql(start_date, end_date)
    sql = f"""
        SELECT
            method,
            COUNT(*) AS total_attempts,
            COUNT(*) FILTER (WHERE status = 'captured') AS successful_payments,
            COALESCE(SUM(amount) FILTER (WHERE status = 'captured'), 0)::float AS collected_revenue,
            ROUND(
                (COUNT(*) FILTER (WHERE status = 'captured')::numeric / NULLIF(COUNT(*), 0)) * 100, 2
            )::float AS success_rate_pct
        FROM analytics.razorpay_payments
        {where_sql}
        GROUP BY method
        ORDER BY collected_revenue DESC
    """
    return execute_readonly_query(sql, params)


def get_failure_reason_analysis(
    limit: int = 10, start_date: Optional[str] = None, end_date: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Return top failure reasons by count."""
    where_sql, params = _date_filter_sql(start_date, end_date)
    extra = "AND status = 'failed'" if where_sql else "WHERE status = 'failed'"
    params["limit"] = max(1, min(limit, 50))
    sql = f"""
        SELECT
            COALESCE(error_code, 'UNKNOWN') AS error_code,
            COALESCE(error_description, 'No description') AS error_description,
            COUNT(*) AS failure_count,
            COALESCE(SUM(amount), 0)::float AS failed_amount
        FROM analytics.razorpay_payments
        {where_sql} {extra}
        GROUP BY error_code, error_description
        ORDER BY failure_count DESC
        LIMIT :limit
    """
    return execute_readonly_query(sql, params)
