with accounts as (
    select *
    from {{ ref('stg_accounts') }}
    -- Filtering out non-savings accounts
    where account_type = 'savings'
),

customers as (
    select *
    from {{ ref('stg_customers') }}
),

joined as (
    select 
        a.account_id,
        a.customer_id,
        c.customer_name,
        a.balance,
        a.account_type,
        c.has_loan
    from accounts a
        left join customers c on a.customer_id = c.customer_id
),

-- Business logic: Apply interest rates based on balance
with_interest_rates as (
    select *,
        case
            when balance < 10000 then 0.01
            when balance < 20000 then 0.015
            else 0.02
        end as interest_rate
    from joined
),

-- Adding a bonus interest rate of 0.5% if the customer has a loan
with_bonus_interest_rates as (
    select 
        account_id,
        customer_id,
        customer_name,
        balance,
        account_type,
        has_loan,
        CAST(CASE
            when has_loan then interest_rate + 0.005
            else interest_rate
        end as DECIMAL(5, 3)) as interest_rate
    from with_interest_rates
)

select *
from with_bonus_interest_rates