# Procure-to-Pay (P2P) Process

## What is Procure-to-Pay?

Procure-to-Pay (P2P) is the end-to-end procurement process in SAP, covering everything from identifying the need for materials to paying the vendor. It primarily involves SAP MM (Materials Management) and SAP FI (Financial Accounting) modules.

## P2P Process Steps

### Step 1: Purchase Requisition
- An internal document requesting the procurement of materials or services.
- Transaction: ME51N (Create Purchase Requisition)
- Can be created manually by users or automatically by MRP (Material Requirements Planning).
- Contains: material, quantity, delivery date, plant, cost center.
- May require approval based on the organization's release strategy.

### Step 2: Vendor Selection
- Identify potential vendors for the required materials.
- Request for Quotation (RFQ): ME41
- Compare quotations: ME49
- Select the best vendor based on price, quality, delivery time, and reliability.
- Maintain source list if required.

### Step 3: Purchase Order Creation
- A formal order sent to the vendor.
- Transaction: ME21N (Create Purchase Order)
- Can be created with reference to a purchase requisition or RFQ.
- Contains:
  - Vendor information
  - Material, quantity, and price
  - Delivery date and plant
  - Payment terms
  - Incoterms (shipping terms)

### Step 4: Goods Receipt
- When materials arrive at the plant.
- Transaction: MIGO (Goods Receipt)
- Movement Type: 101 (GR against PO)
- System checks:
  - Is the quantity within tolerance?
  - Is the delivery date acceptable?
- Creates:
  - Material Document (updates inventory)
  - Accounting Document:
    - Debit: Stock Account
    - Credit: GR/IR Clearing Account

### Step 5: Invoice Verification
- The vendor sends an invoice, which is entered and verified in SAP.
- Transaction: MIRO (Invoice Verification)
- Three-Way Match:
  - PO price and quantity
  - GR quantity
  - Invoice amount
- If matched, creates an accounting document:
  - Debit: GR/IR Clearing Account
  - Credit: Vendor Payable Account
- If discrepancies exist, the invoice may be blocked for payment.

### Step 6: Payment
- Pay the vendor based on payment terms.
- Transaction: F-53 (Manual Payment) or F110 (Automatic Payment Program)
- Creates:
  - Debit: Vendor Payable Account
  - Credit: Bank Account
- The vendor account is cleared.

## P2P Document Flow

```
Purchase Requisition → Purchase Order → Goods Receipt → Invoice → Payment
```

## Common P2P Issues

1. **Purchase Requisition Not Released** — Stuck in approval workflow.
2. **PO Price Discrepancy** — Price on PO doesn't match the vendor invoice.
3. **GR Quantity Mismatch** — Received quantity differs from PO quantity.
4. **Invoice Blocked** — Three-way match fails; invoice is blocked for payment.
5. **Wrong GL Account** — Incorrect account assignment on the PO.
6. **Vendor Master Data Incomplete** — Missing bank details or payment terms.
7. **Posting Period Closed** — Cannot post GR or invoice because the posting period is closed.

## P2P vs O2C

| Aspect | Procure-to-Pay (P2P) | Order-to-Cash (O2C) |
|--------|----------------------|---------------------|
| Direction | Company buys from vendors | Company sells to customers |
| Primary Module | SAP MM | SAP SD |
| Starting Point | Purchase Requisition | Sales Order |
| Key Document | Purchase Order | Sales Order |
| Financial Impact | Vendor Payable (liability) | Customer Receivable (asset) |
| End Point | Vendor Payment | Customer Payment |

## Why P2P is Important for Interviews

P2P demonstrates understanding of:
- Procurement processes
- Inventory management
- Financial integration
- Three-way matching (a key accounting control)
- Vendor management
