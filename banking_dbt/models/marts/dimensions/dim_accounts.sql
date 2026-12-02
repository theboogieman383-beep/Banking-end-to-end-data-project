{{ config(materialized = 'table') }}

WITH latest AS (
    SELECT 
        account_id,
        customer_id,
        account_type,
        balance,
        currency,
        created_at,
        dbt_valid_from AS effetive_from,
        dbt_valid_to AS effective_to,
        CASE 
            WHEN dbt_valid_to is NULL THEN TRUE
            ELSE FALSE
        END AS is_current
    FROM {{ ref('accounts_snapshot') }}
)
SELECT * FROM latest
