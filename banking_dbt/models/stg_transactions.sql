{{ config(materialized='view') }}

SELECT 
    v:id:: string AS transcation_id,
    v:account_id:: string AS account_id,
    v:amount:: number AS amount,
    v:txn_type:: string AS txn_type,
    v:related_account_id:: string AS related_account_id,
    v:status:: string AS status,
    v:created_at:: timestamp AS created_at,
    current_timestamp() AS load_timestamp
FROM 
    {{ source('raw', 'transactions') }}
