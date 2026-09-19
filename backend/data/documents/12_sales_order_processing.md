# Sales Order Processing in SAP

## What is a Sales Order?

A sales order is a document in SAP SD that records a customer's request to purchase goods or services. It is the central document in the Order-to-Cash process and drives all subsequent processes including delivery, billing, and accounting.

## Sales Order Creation

### Transaction Code: VA01

### Required Information
To create a sales order, the following information is needed:

1. **Order Type** — Defines the business transaction (e.g., OR = Standard Order, RE = Returns).
2. **Sales Organization** — The organizational unit responsible for the sale.
3. **Distribution Channel** — How the product reaches the customer (e.g., direct, wholesale).
4. **Division** — The product line.
5. **Sold-to Party** — The customer placing the order.
6. **Purchase Order Number** — The customer's reference number.
7. **Material** — The product being ordered.
8. **Quantity** — How many units.
9. **Requested Delivery Date** — When the customer wants the goods.

### Automatic Processes During Order Creation

When a sales order is created, SAP automatically performs several checks:

#### 1. Availability Check (ATP - Available to Promise)
- Checks if the requested quantity is available on the requested date.
- Considers: current stock, planned receipts (purchase orders, production orders), and planned issues (other sales orders).
- If insufficient stock, the system can propose a partial delivery or a later delivery date.

#### 2. Pricing
- The pricing procedure determines the final price.
- The system searches for applicable condition records based on access sequences.
- Common condition types:
  - PR00 — Base price
  - K004 — Material discount
  - K005 — Customer/material discount
  - MWST — Tax

#### 3. Credit Check
- Verifies the customer's credit limit.
- If the order value plus outstanding receivables exceeds the credit limit, the order may be blocked.
- Credit blocks require release by an authorized person.

#### 4. Partner Determination
- Automatically determines partner functions (sold-to, ship-to, bill-to, payer).
- Based on the partner determination procedure assigned to the sales document type.

## Sales Order Structure

A sales order consists of three levels:

### Header Level
- Data that applies to the entire order.
- Customer information, document date, payment terms, shipping conditions.

### Item Level
- Data specific to each line item.
- Material, quantity, price, plant, storage location.

### Schedule Line Level
- Data about delivery scheduling for each item.
- Delivery date, confirmed quantity, movement type.

## Sales Document Types

| Document Type | Description |
|---------------|-------------|
| OR | Standard Order |
| RE | Returns |
| CR | Credit Memo Request |
| DR | Debit Memo Request |
| SO | Rush Order |
| CS | Cash Sales |

## Sales Order Status

Sales orders have various statuses:
- **Open** — Order created but not yet fully processed.
- **Partially Delivered** — Some items delivered, others pending.
- **Fully Delivered** — All items delivered.
- **Partially Billed** — Some deliveries billed, others pending.
- **Completed** — All processing finished.
- **Rejected** — Order items rejected (reason for rejection recorded).

## Common Sales Order Issues and Troubleshooting

### 1. Cannot Create Sales Order
**Possible Causes:**
- Customer master data missing for the sales area.
- Material not extended to the relevant sales organization.
- Missing partner functions in customer master.
- User authorization issues.

### 2. Pricing Errors
**Possible Causes:**
- No condition records maintained for the customer/material combination.
- Pricing procedure not assigned to the sales area.
- Condition records expired (validity date passed).

### 3. Credit Block
**Resolution:**
- Check credit limit in transaction FD32.
- Release credit block in VKM1 or VKM3.
- Increase credit limit if justified.

### 4. Availability Issues
**Resolution:**
- Check stock in MMBE.
- Check production orders or purchase orders for planned receipts.
- Consider rescheduling or partial delivery.

### 5. Delivery Block
**Possible Causes:**
- Manual delivery block on the order.
- Credit block prevents delivery.
- Incomplete data (missing shipping point or route).

## Important Transaction Codes

| T-Code | Description |
|--------|-------------|
| VA01 | Create Sales Order |
| VA02 | Change Sales Order |
| VA03 | Display Sales Order |
| VA05 | List of Sales Orders |
| V.02 | Incomplete Sales Orders |
| VKM1 | Credit Management - Blocked Orders |
