{{ config(materialized = "incremental", unique_key = "transcation_id") }}

SELECT 
  t.transcation_id,
  t.account_id,
  a.customer_id,
  t.amount,
  t.related_account_id,
  t.status,
  t.txn_type,
  -- t.transaction_time,
  current_timestamp() AS load_timestamp
FROM {{ ref('stg_transactions') }} AS t
LEFT JOIN  {{ ref('stg_accounts') }} AS a
  ON t.account_id = a.account_id
WHERE a.account_id IS NOT NULL