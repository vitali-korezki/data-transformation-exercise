with source as (
    select *
    from {{ ref('accounts') }}
),

cleaned as (
    select 
        -- Keepking AccountID as Text
        "AccountID" as account_id,
        -- Casting the CustomerID to Integer to ensure consistency
        CAST("CustomerID" as INTEGER) as customer_id,
        -- Casting the Balance to Decimal(10, 2)
        CAST(COALESCE("Balance", 0) as DECIMAL(10, 2)) as balance,
        -- Cleaning the value and enforce consist naming convention
        LOWER(TRIM("AccountType")) as account_type
    from source
)

select *
from cleaned