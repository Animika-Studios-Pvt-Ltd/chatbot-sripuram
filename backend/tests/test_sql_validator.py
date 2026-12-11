import pytest
from app.validators.sql_validator import SQLValidationError, validate_sql


def test_valid_select_query():
    sql = "SELECT SUM(amount) AS total FROM analytics.razorpay_payments WHERE status = 'captured'"
    result = validate_sql(sql)
    assert "analytics.razorpay_payments" in result


def test_valid_count_star():
    sql = "SELECT COUNT(*) AS cnt FROM analytics.razorpay_payments"
    result = validate_sql(sql)
    assert "COUNT(*)" in result


@pytest.mark.parametrize(
    "bad_sql",
    [
        "INSERT INTO analytics.razorpay_payments (id) VALUES (1)",
        "UPDATE analytics.razorpay_payments SET amount = 0",
        "DELETE FROM analytics.razorpay_payments",
        "DROP TABLE analytics.razorpay_payments",
        "ALTER TABLE analytics.razorpay_payments ADD COLUMN x TEXT",
        "SELECT 1; DROP TABLE analytics.razorpay_payments;",
        "SELECT * FROM analytics.razorpay_payments",
        "SELECT * FROM public.mefl_results",
        "SELECT table_name FROM information_schema.tables",
        "SELECT usename FROM pg_catalog.pg_user",
        "SELECT auth_code FROM analytics.razorpay_payments",
        "SELECT pg_sleep(10) FROM analytics.razorpay_payments",
        "SELECT id FROM analytics.razorpay_payments WHERE id IN (SELECT id FROM public.website_leads)",
    ],
)
def test_rejects_unsafe_queries(bad_sql):
    with pytest.raises(SQLValidationError):
        validate_sql(bad_sql)
