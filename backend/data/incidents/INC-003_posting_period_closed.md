# SYNTHETIC INCIDENT REPORT (Educational Example)

## Incident ID: INC-003

## Title: Financial Posting Failed — Posting Period Closed

## Severity: High

## Status: Resolved

## Module: SAP FI

## Problem Description:
An accounts payable clerk cannot post a vendor invoice in transaction MIRO. The system returns error: "Posting only possible in periods 2026/09 and 2026/08 in company code 1000." The invoice date falls in period 2026/07.

## Root Cause:
The posting period for July 2026 (period 07) was already closed in company code 1000. The posting period variant assigned to the company code only allows posting in periods 08 and 09 of fiscal year 2026.

## Investigation Steps:
1. Attempted to post invoice in MIRO — received posting period error.
2. Checked open posting periods in OB52.
3. Found that period 07/2026 was closed for all account types.
4. Consulted with the FI team lead to determine if period 07 should be reopened.
5. Verified no period-end close activities were pending for period 07.

## Resolution:
1. Obtained approval from the FI team lead and controller to reopen period 07.
2. Opened transaction OB52.
3. Modified the posting period variant to allow posting in period 07/2026 for account type "K" (vendors).
4. Saved the changes.
5. The clerk successfully posted the vendor invoice.
6. After all pending invoices were posted, period 07 was closed again for account type "K".

## Related Process: Procure-to-Pay (P2P), Record-to-Report

## Lessons Learned:
- Posting periods control when financial transactions can be recorded.
- Establish clear deadlines for invoice submission to avoid late postings.
- Consider keeping a special period open for late adjustments rather than reopening regular periods.
- Document all period reopening requests for audit purposes.

## Note: This is a synthetic incident created for educational purposes. It does not represent a real company incident.
