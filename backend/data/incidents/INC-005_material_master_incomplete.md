# SYNTHETIC INCIDENT REPORT (Educational Example)

## Incident ID: INC-005

## Title: Material Master Incomplete — Missing Accounting View

## Severity: Medium

## Status: Resolved

## Module: SAP MM / SAP FI

## Problem Description:
A goods receipt cannot be posted for material M-2050 at plant 1000. The system returns error: "Valuation data for material M-2050 / plant 1000 does not exist." The material was recently created but goods movements fail.

## Root Cause:
Material M-2050 was created with Basic Data and Purchasing views only. The Accounting view (which contains valuation class and price control) was not maintained for plant 1000. Without valuation data, SAP cannot determine which GL accounts to post to during goods receipt.

## Investigation Steps:
1. Attempted goods receipt in MIGO — received valuation data error.
2. Displayed material master in MM03 — found Basic Data and Purchasing views exist.
3. Checked Accounting 1 view — view not maintained for plant 1000.
4. Checked MRP views — also not maintained.
5. Identified that the material was created hastily without completing all required views.

## Resolution:
1. Extended the material master (MM01) to plant 1000 with the following views:
   - MRP 1 (MRP type, reorder point)
   - MRP 2 (planned delivery time, lot size)
   - Accounting 1 (valuation class, price control = moving average, moving average price)
   - Accounting 2 (cost details)
2. Set the price control to "V" (moving average) with an initial price based on the PO price.
3. Assigned the correct valuation class for automatic account determination.
4. Saved the material master.
5. Successfully posted the goods receipt in MIGO.
6. Verified the accounting document was created correctly (stock account debited, GR/IR account credited).

## Related Process: Procure-to-Pay (P2P)

## Lessons Learned:
- Material master creation should follow a checklist ensuring all required views are maintained.
- At minimum, materials that will be procured need: Basic Data, Purchasing, MRP, and Accounting views.
- Implement a material master creation workflow with approval steps.
- Consider using material master templates to pre-fill standard values.
- The valuation class is critical — it drives automatic account determination for all goods movements.

## Note: This is a synthetic incident created for educational purposes. It does not represent a real company incident.
