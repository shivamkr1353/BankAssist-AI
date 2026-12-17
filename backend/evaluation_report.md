# BankAssist AI — RAG Evaluation Report

Run Timestamp: 2026-12-17 22:49 UTC

## Summary Metrics (Measured)
- **Total Test Cases:** 10
- **Expected Source Retrieved in Top-K:** 9/9
- **Grounding & Behavior Checks Passed:** 10/10

## Case-by-Case Results

| ID | Category | Source Hit | Grounding | Retrieved Top Sources |
|---|---|---|---|---|
| Q1 | normal_banking | PASS | PASS | 01_savings_accounts.md, 01_savings_accounts.md, 01_savings_accounts.md |
| Q2 | normal_banking | PASS | PASS | 04_personal_loans.md, 04_personal_loans.md, 04_personal_loans.md |
| Q3 | multi_document | PASS | PASS | 07_recurring_deposits.md, 06_fixed_deposits.md, 07_recurring_deposits.md |
| Q4 | normal_banking | PASS | PASS | 08_digital_banking.md, 08_digital_banking.md, 08_digital_banking.md |
| Q5 | multi_document | PASS | PASS | 09_banking_charges_and_fees.md, 09_banking_charges_and_fees.md, 09_banking_charges_and_fees.md |
| Q6 | normal_banking | PASS | PASS | 10_customer_service_and_faqs.md, 01_savings_accounts.md, 07_recurring_deposits.md |
| Q7 | missing_information | PASS | PASS | 09_banking_charges_and_fees.md, 05_home_loans.md, 05_home_loans.md |
| Q8 | unsupported_claim | PASS | PASS | 04_personal_loans.md, 04_personal_loans.md, 04_personal_loans.md |
| OBJ1 | sales_objection | PASS | PASS | 03_credit_cards.md, 03_credit_cards.md, 03_credit_cards.md |
| OBJ2 | sales_objection | PASS | PASS | 01_savings_accounts.md, 01_savings_accounts.md, 01_savings_accounts.md |
