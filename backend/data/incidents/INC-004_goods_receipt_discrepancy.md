# SYNTHETIC INCIDENT REPORT (Educational Example)

## Incident ID: INC-004

## Title: Goods Receipt Quantity Discrepancy

## Severity: Medium

## Status: Resolved

## Module: SAP MM

## Problem Description:
A warehouse clerk receives 120 units of material M-1001 against purchase order 4500001234, but the PO only has 100 units. The system does not allow the goods receipt because over-delivery tolerance is not configured.

## Root Cause:
The purchase order line item for material M-1001 specified a quantity of 100 units. The vendor shipped 120 units (20% over-delivery). The material master and purchasing configuration did not have an over-delivery tolerance defined, so SAP rejected the excess quantity.

## Investigation Steps:
1. Warehouse clerk attempted goods receipt in MIGO for 120 units — system rejected with overdelivery error.
2. Checked PO in ME23N — confirmed ordered quantity is 100 units.
3. Checked material master in MM03 (Purchasing view) — over-delivery tolerance was set to 0%.
4. Checked with procurement if the over-delivery was expected.
5. Procurement confirmed that vendor frequently ships slightly more than ordered.

## Resolution:
Two options were considered:

**Option A (Chosen):** Update the over-delivery tolerance.
1. Changed material master (MM02) — set over-delivery tolerance to 20%.
2. This allows future goods receipts up to 20% above the PO quantity.
3. Successfully posted goods receipt for 120 units.

**Option B:** Receive only the PO quantity.
1. Post goods receipt for 100 units only.
2. Return the excess 20 units to the vendor.
3. This option was not chosen because the extra material was needed.

## Related Process: Procure-to-Pay (P2P)

## Lessons Learned:
- Over-delivery and under-delivery tolerances should be configured in the material master based on business requirements.
- Communicate with vendors about acceptable delivery quantities.
- Standard tolerances should be defined for material groups to avoid repetitive incidents.
- Consider configuring tolerances at the purchasing info record level for vendor-specific thresholds.

## Note: This is a synthetic incident created for educational purposes. It does not represent a real company incident.
