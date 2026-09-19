# Order-to-Cash (O2C) Process

## What is Order-to-Cash?

Order-to-Cash (O2C or OTC) is one of the most important end-to-end business processes in SAP. It covers the complete cycle from when a customer places an order to when the company receives payment. The O2C process primarily involves SAP SD (Sales and Distribution) and SAP FI (Financial Accounting) modules.

## O2C Process Steps

### Step 1: Pre-Sales Activities

**Inquiry**
- A customer contacts the company asking about products, prices, or availability.
- Transaction: VA11 (Create Inquiry)
- The inquiry is recorded but does not create any obligation.

**Quotation**
- Based on the inquiry, a formal quotation is created with specific prices, quantities, and validity period.
- Transaction: VA21 (Create Quotation)
- The quotation can be used as a reference when creating a sales order.

### Step 2: Sales Order Creation

- The customer confirms the order, and a sales order is created in SAP.
- Transaction: VA01 (Create Sales Order)
- The sales order contains:
  - Customer information (sold-to party, ship-to party)
  - Material details (product, quantity, price)
  - Delivery date (requested and confirmed)
  - Payment terms
  - Shipping information

**Automatic Checks:**
- **Availability Check (ATP)** — Does the company have enough stock?
- **Credit Check** — Is the customer within their credit limit?
- **Pricing** — Automatic pricing determination based on condition records.

### Step 3: Delivery

**Outbound Delivery Creation**
- Transaction: VL01N
- A delivery document is created based on the sales order.

**Picking**
- Warehouse workers pick the items from storage locations.
- A transfer order may be created in SAP WM.

**Packing**
- Items are packed for shipping.
- Packing information is recorded in the delivery document.

**Goods Issue**
- Transaction: VL02N (Post Goods Issue)
- Reduces inventory in SAP MM.
- Creates an accounting document (Cost of Goods Sold debit, Inventory credit).
- The material document confirms that goods have left the warehouse.

### Step 4: Billing

**Invoice Creation**
- Transaction: VF01
- A billing document (invoice) is created based on the delivery.
- The invoice automatically creates an accounting document:
  - Debit: Customer Receivable (FI-AR)
  - Credit: Revenue Account (FI-GL)
  - Credit: Tax Account (if applicable)

### Step 5: Payment

**Customer Payment**
- Transaction: F-28 (Post Incoming Payment)
- When the customer pays:
  - Debit: Bank Account
  - Credit: Customer Receivable
- The customer account is cleared.

## O2C Document Flow

The document flow connects all documents in the O2C process:

```
Inquiry → Quotation → Sales Order → Delivery → Billing Document → Accounting Document → Payment
```

Each document references the previous one, creating a complete audit trail.

## Common O2C Issues

1. **Incomplete Customer Master Data** — Missing sales area data prevents order creation.
2. **Credit Block** — Customer exceeds credit limit; order is blocked.
3. **Availability Issues** — Insufficient stock to fulfill the order.
4. **Pricing Errors** — Missing or incorrect condition records.
5. **Delivery Block** — Order has a delivery block that must be released.
6. **Billing Block** — Delivery has a billing block.
7. **Partner Determination Errors** — Missing partner functions (sold-to, ship-to, bill-to, payer).

## Why O2C is Important for Interviews

O2C is the most commonly asked end-to-end process in SAP interviews because:
- It spans multiple modules (SD, MM, FI, WM).
- It demonstrates understanding of integration.
- It covers both operational and financial aspects.
- Most businesses have a sales process, making it universally relevant.
