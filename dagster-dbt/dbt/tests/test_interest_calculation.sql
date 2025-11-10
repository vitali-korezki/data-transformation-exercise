-- Test that new_balance equals original_balance + annual_interest_amount
-- This test will fail if any row violates this rule

select
    customer_id,
    account_id,
    original_balance,
    annual_interest_amount,
    new_balance,
    (original_balance + annual_interest_amount) as expected_new_balance
from {{ ref('account_summary') }}
where abs(new_balance - (original_balance + annual_interest_amount)) > 0.01
