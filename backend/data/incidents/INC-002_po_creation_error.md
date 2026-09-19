# SYNTHETIC INCIDENT REPORT (Educational Example)

## Incident ID: INC-002

## Title: Purchase Order Creation Error — Vendor Not Maintained

## Severity: Medium

## Status: Resolved

## Module: SAP MM

## Problem Description:
A buyer cannot create a purchase order for vendor 200456 in purchasing organization 1000. The system returns error: "Purchasing data for vendor 200456 / purch. org. 1000 does not exist."

## Root Cause:
The vendor master data was created at the general data level only. The purchasing organization data was not maintained for purchasing organization 1000. Without purchasing data, SAP cannot create purchase orders for this vendor.

## Investigation Steps:
1. Attempted to create PO in ME21N — received error about missing purchasing data.
2. Displayed vendor master in XK03 — confirmed general data exists.
3. Checked purchasing organization data — found it was not maintained for Purch. Org. 1000.
4. Verified purchasing organization 1000 exists in the system.
5. Confirmed no purchase info records exist for this vendor.

## Resolution:
1. Opened vendor master in change mode (XK02).
2. Selected purchasing organization 1000.
3. Maintained the required purchasing data:
   - Order currency (USD)
   - Payment terms
   - Incoterms
   - Planned delivery time
   - Schema group for purchasing
4. Saved the vendor master data.
5. Created purchase info records for frequently ordered materials.
6. Successfully created the purchase order in ME21N.

## Related Process: Procure-to-Pay (P2P)

## Lessons Learned:
- Vendor master data requires purchasing organization data for each purchasing organization that will do business with the vendor.
- Establish a checklist for vendor onboarding to ensure all required data is maintained.
- Purchase info records should be created for regular vendors to streamline PO creation.

## Note: This is a synthetic incident created for educational purposes. It does not represent a real company incident.
