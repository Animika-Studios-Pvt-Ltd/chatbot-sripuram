# Database Schema Documentation

## Overview
- **Database:** `neondb` (Neon Serverless PostgreSQL)
- **Approved Schema:** `analytics`
- **Approved Table:** `analytics.razorpay_payments`
- **Access Role:** `chatbot_readonly` (`USAGE` on `analytics`, `SELECT` only on `analytics.razorpay_payments`)
- **Total Rows (at inspection):** 2,458
- **Date Range (at inspection):** `2025-04-01 13:47:21` to `2026-12-09 09:09:07`

## Approved Table: `analytics.razorpay_payments`

| Column | Data Type | Nullable | Notes |
|---|---|---|---|
| `id` | `bigint` | NO | Unique transaction ID (2,458 distinct) |
| `amount` | `numeric` | YES | Amount in INR (1.00 to 110,000.00) |
| `currency` | `character varying` | YES | 100% `INR` |
| `status` | `character varying` | YES | `captured` (1,537), `failed` (919), `refunded` (2) |
| `international` | `boolean` | YES | International payment flag |
| `method` | `character varying` | YES | `wallet`, `card`, `netbanking`, `upi` |
| `refund_status` | `character varying` | YES | `NULL` (2,456), `full` (2) |
| `captured` | `boolean` | YES | `true` for captured, `false` otherwise |
| `description` | `text` | YES | Payment/seva description |
| `bank` | `character varying` | YES | Bank code/name |
| `wallet` | `character varying` | YES | Wallet provider |
| `vpa` | `character varying` | YES | UPI VPA (PII-sensitive; aggregate only) |
| `address` | `text` | YES | Customer address (PII-sensitive; avoid raw export) |
| `state` | `character varying` | YES | State/region |
| `fee` | `numeric` | YES | Razorpay fee |
| `tax` | `numeric` | YES | GST on fee |
| `error_code` | `character varying` | YES | Failure error code |
| `error_description` | `text` | YES | Failure reason description |
| `created_at` | `timestamp without time zone` | YES | Transaction timestamp |
| `card_type` | `character varying` | YES | `credit`, `debit`, etc. |
| `card_network` | `character varying` | YES | `Visa`, `MasterCard`, `RuPay`, etc. |
| `auth_code` | `character varying` | YES | Card auth code (sensitive; excluded from analytics) |
| `payments_arn` | `character varying` | YES | Acquirer reference number (sensitive; excluded) |
| `flow` | `character varying` | YES | Payment flow |
| `source_channel` | `character varying` | YES | Source channel |
| `category` | `character varying` | YES | Payment category / Seva |

## Data Quality & Privacy Notes
- Zero nulls in `id`, `amount`, `status`, `created_at`, and `method`.
- No `customer_id` or `customer_name` column exists.
- `auth_code`, `payments_arn`, `address`, and raw `vpa` are excluded from LLM analytics allowlists for data minimization.
