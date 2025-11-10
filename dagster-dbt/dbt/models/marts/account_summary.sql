with int_accounts_with_interest_rates as (
    select *
    from {{ ref('int_accounts_with_interest_rates') }}
),

account_summary as (
    select 
        customer_id,
        account_id,
        balance as original_balance,
        interest_rate as interest_rate_applied,
        -- Annual interest amount
        ROUND(balance * interest_rate, 2) as annual_interest_amount,
        -- New balance after interest
        ROUND(
            balance * (1 + interest_rate),
            2
        ) as new_balance
    from int_accounts_with_interest_rates
)

select *
from account_summary