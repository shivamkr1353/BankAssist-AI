# SAP Troubleshooting Basics

## Common SAP Issues and How to Resolve Them

This document covers common issues that SAP users and consultants encounter, along with systematic approaches to troubleshooting.

## General Troubleshooting Approach

1. **Understand the Error** — Read the error message carefully. SAP error messages contain a message number (e.g., V1 515) that can be looked up for detailed information.
2. **Check the Logs** — Use transaction SLG1 (Application Log) or SM21 (System Log) to find detailed error information.
3. **Reproduce the Issue** — Try to reproduce the error to understand the exact conditions.
4. **Check Master Data** — Many issues are caused by incomplete or incorrect master data.
5. **Check Configuration** — Verify that the relevant configuration is correct.
6. **Check Authorizations** — Ensure the user has the necessary authorization objects.
7. **Search SAP Notes** — SAP Notes (support.sap.com) contain solutions for known issues.

## Common Sales (SD) Issues

### Sales Order Cannot Be Created
**Symptoms:** Error when trying to create a sales order in VA01.

**Common Causes:**
1. Customer master data not maintained for the sales area (sales organization + distribution channel + division).
2. Material not extended to the sales organization or plant.
3. Missing partner functions (sold-to, ship-to, bill-to, payer).
4. Pricing procedure not determined.
5. User lacks authorization for the sales organization.

**Resolution Steps:**
1. Check customer master in XD03 — verify sales area data exists.
2. Check material master in MM03 — verify sales views exist.
3. Check partner functions in the customer master.
4. Verify pricing procedure assignment in OVKK.
5. Check user authorizations with SU53.

### Delivery Cannot Be Created
**Symptoms:** Error when creating outbound delivery in VL01N.

**Common Causes:**
1. Shipping point not determined.
2. Sales order has a delivery block.
3. No confirmed quantity (availability check failed).
4. Route not determined.

**Resolution Steps:**
1. Check shipping point determination (shipping point = shipping condition + loading group + plant).
2. Check for delivery blocks in the sales order (VA02).
3. Check availability in MD04.
4. Check route determination in the order.

### Billing Cannot Be Created
**Symptoms:** Error when creating invoice in VF01.

**Common Causes:**
1. Delivery not posted (goods issue not done).
2. Billing block on the delivery or order.
3. Pricing error in the document.
4. Revenue account determination not configured.

## Common Procurement (MM) Issues

### Purchase Order Cannot Be Created
**Symptoms:** Error in ME21N.

**Common Causes:**
1. Vendor master data incomplete (missing purchasing organization data).
2. Material master missing purchasing view.
3. No valid source of supply.
4. User authorization issues.

### Goods Receipt Errors
**Symptoms:** Error in MIGO.

**Common Causes:**
1. PO item already fully received (over-delivery not allowed).
2. Movement type incorrect.
3. Storage location not maintained.
4. Posting period closed.

### Invoice Verification Errors
**Symptoms:** Invoice blocked in MIRO.

**Common Causes:**
1. Price variance exceeds tolerance (three-way match failure).
2. Quantity variance exceeds tolerance.
3. Purchase order not found or incorrect.
4. Tax code mismatch.

## Common Financial (FI) Issues

### Document Cannot Be Posted
**Symptoms:** Error in FB01 or automatic posting.

**Common Causes:**
1. Posting period closed (OB52).
2. Document type not allowed for the posting date.
3. Account is blocked for posting.
4. Debit/credit imbalance.
5. Tax code incorrect or missing.

### Payment Issues
**Symptoms:** Automatic payment program (F110) does not process vendor/customer.

**Common Causes:**
1. Payment terms not maintained.
2. Bank details missing or incorrect.
3. Payment method not allowed for the country/company code.
4. Invoice is blocked for payment.
5. Payment run already executed for the period.

## SAP Error Message Types

| Type | Icon | Meaning |
|------|------|---------|
| E | Red circle | Error — Processing stops. Must be resolved. |
| W | Yellow triangle | Warning — Processing can continue if confirmed. |
| I | Blue circle | Information — Informational message. |
| S | Green checkmark | Success — Operation completed successfully. |
| A | Red circle | Abend — Critical error. Transaction terminates. |

## Useful Troubleshooting Transaction Codes

| T-Code | Description |
|--------|-------------|
| SU53 | Authorization Check (last failed check) |
| SLG1 | Application Log |
| SM21 | System Log |
| ST22 | ABAP Dump Analysis |
| SM37 | Background Job Overview |
| SE16 | Data Browser (view table contents) |
| SPRO | IMG (Configuration) |
| OB52 | Open/Close Posting Periods |
