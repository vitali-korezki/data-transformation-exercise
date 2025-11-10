with source as (
    select *
    from {{ ref('customers') }}
),

cleaned as (
    select
        -- Casting the CustomerID to Integer to ensure consistency
        CAST("CustomerID" as INTEGER) as customer_id,
        -- Cleaning the value and enforce consist naming convention
        LOWER(TRIM("Name")) as customer_name,
        -- Standardizing the HasLoan value to boolean
        case
            when LOWER(TRIM("HasLoan")) in ('yes', 'true') then true
            when LOWER(TRIM("HasLoan")) in ('no', 'none', 'false') then false
            else false
        end as has_loan
    from source
)

select *
from cleaned