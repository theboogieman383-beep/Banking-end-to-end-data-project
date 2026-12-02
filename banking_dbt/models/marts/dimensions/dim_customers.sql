{{ config(materialized = 'table') }}

WITH latest AS (
    SELECT 
        customer_id,
        first_name,
        last_name,
        email,
        created_at,
        dbt_valid_from AS effetive_from,
        dbt_valid_to AS effective_to,
        CASE 
            WHEN dbt_valid_to is NULL THEN TRUE
            ELSE FALSE
        END AS is_current
    FROM {{ ref('customers_snapshot') }}
)
SELECT * FROM latest
