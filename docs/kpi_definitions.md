# KPI Definitions (Aligned with Power BI)

Source of truth: `sripuram-17-11.pbip` (`analytics razorpay_payments.tmdl`)

| KPI | Business Definition | SQL / Formula |
|---|---|---|
| **Collected (Gross / Captured Revenue)** | Total amount of captured payments | `SUM(amount) FILTER (WHERE status = 'captured')` |
| **Razorpay Fees** | Total Razorpay processing fees | `SUM(fee)` |
| **Total Tax (GST Fees)** | Total GST on Razorpay fees | `SUM(tax)` |
| **Net After Fees** | Collected revenue minus Razorpay fees and GST | `Collected - Razorpay Fees - Total Tax` |
| **Failed Amount** | Total amount of failed payment attempts | `SUM(amount) FILTER (WHERE status = 'failed')` |
| **Refunded Amount** | Total amount of refunded payments | `SUM(amount) FILTER (WHERE status = 'refunded')` |
| **Total Attempts** | Total number of payment rows | `COUNT(*)` |
| **Successful Payments** | Count of captured payments | `COUNT(*) FILTER (WHERE status = 'captured')` |
| **Failed Payments** | Count of failed payments | `COUNT(*) FILTER (WHERE status = 'failed')` |
| **Average Payment** | Average value of a successful payment | `Collected / NULLIF(Successful Payments, 0)` |
| **Success Rate** | Percentage of attempts that succeeded | `(Successful Payments::numeric / NULLIF(Total Attempts, 0)) * 100` |
| **Failure Rate** | Percentage of attempts that failed | `(Failed Payments::numeric / NULLIF(Total Attempts, 0)) * 100` |

## Date & Currency Rules
- **Date Column:** `created_at` (`timestamp without time zone`)
- **Currency:** `INR` (amounts are already stored in rupees, not paise)
