{% snapshot accounts_shapshot %}
{{
    config(
        target_schema='ANALYTICS_BANKING',
        unique_key='accounts_id',
        strategy='check',
        check_cols=['customer_id', 'account_type', 'balance']
    )
}}

SELECT * FROM {{ ref('stg_accounts') }}
{% endsnapshot %}