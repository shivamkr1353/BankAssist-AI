# Customer Master Data in SAP

## What is Customer Master Data?

Customer master data is a central record in SAP that contains all the information about a company's customers. It is shared across SAP SD (Sales and Distribution) and SAP FI (Financial Accounting) modules. Customer master data must be maintained correctly for sales orders, deliveries, billing, and payment processing to function properly.

## Structure of Customer Master Data

Customer master data is organized into three levels:

### 1. General Data (Client Level)
This data applies across the entire SAP system, regardless of company code or sales area.

Fields include:
- **Customer Number** — Unique identifier for the customer.
- **Customer Name** — Legal name of the customer.
- **Search Term** — Short code for easy searching.
- **Address** — Street, city, postal code, country.
- **Communication** — Phone, fax, email.
- **Tax Information** — Tax numbers, tax classification.
- **Industry Key** — Classification of the customer's industry.

### 2. Company Code Data (FI Level)
This data is specific to a company code and is relevant for financial accounting.

Fields include:
- **Reconciliation Account** — The GL account where customer transactions are posted (e.g., trade receivables).
- **Payment Terms** — When payment is due (e.g., Net 30, 2% 10 Net 30).
- **Dunning Procedure** — Rules for sending payment reminders.
- **Withholding Tax** — Tax withholding information.
- **Bank Details** — Customer's bank information for electronic payments.

### 3. Sales Area Data (SD Level)
This data is specific to a sales area (Sales Organization + Distribution Channel + Division).

Fields include:
- **Sales District** — Geographic sales region.
- **Customer Group** — Classification for pricing and reporting.
- **Currency** — The currency used for transactions with this customer.
- **Pricing Procedure** — Which pricing procedure to use.
- **Shipping Conditions** — Standard shipping method.
- **Delivering Plant** — Default plant for deliveries.
- **Incoterms** — International commercial terms (e.g., FOB, CIF).
- **Payment Terms** — Sales-specific payment terms (may differ from FI).
- **Partner Functions** — Roles such as Sold-to Party, Ship-to Party, Bill-to Party, Payer.

## Customer Account Groups

Customer account groups control:
- The number range for customer numbers.
- Which fields are required, optional, or hidden.
- The screen layout for customer master maintenance.

Common account groups:
- **Sold-to Party** — The customer who places the order.
- **Ship-to Party** — The customer who receives the goods.
- **Bill-to Party** — The customer who receives the invoice.
- **Payer** — The customer who makes the payment.
- **One-Time Customer** — Used for customers with no ongoing relationship.

## Partner Functions

Partner functions define the different roles a customer can play in a sales transaction:

1. **SP (Sold-to Party)** — Places the order.
2. **SH (Ship-to Party)** — Receives the delivery.
3. **BP (Bill-to Party)** — Receives the invoice.
4. **PY (Payer)** — Makes the payment.

A single customer can serve multiple partner functions, or different customers can be assigned to each role.

## Transaction Codes

| T-Code | Description |
|--------|-------------|
| XD01 | Create Customer (Centrally) |
| XD02 | Change Customer (Centrally) |
| XD03 | Display Customer (Centrally) |
| VD01 | Create Customer (Sales) |
| FD01 | Create Customer (Accounting) |
| BP | Business Partner (S/4HANA) |

## Common Issues with Customer Master Data

1. **Missing Sales Area Data** — Customer exists but not maintained for the required sales area. Sales orders cannot be created.
2. **Missing Partner Functions** — If sold-to, ship-to, bill-to, or payer is missing, the order will fail.
3. **Incorrect Reconciliation Account** — Wrong GL account in company code data.
4. **Missing Payment Terms** — No payment terms maintained, causing issues in billing and payment.
5. **Blocked Customer** — Customer may be blocked for ordering, delivery, or billing.

## Customer Master Data in S/4HANA

In SAP S/4HANA, customer master data management has changed:
- The Business Partner (BP) transaction replaces XD01/VD01/FD01.
- Customer and vendor data are unified under the Business Partner concept.
- BP roles determine which views are available (customer, vendor, or both).
