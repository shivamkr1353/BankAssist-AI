# SAP SD (Sales and Distribution)

## What is SAP SD?

SAP SD (Sales and Distribution) is one of the most important modules in SAP ERP. It handles all sales-related business processes including customer inquiries, quotations, sales orders, deliveries, billing, and customer payments. SAP SD is closely integrated with other modules like SAP MM, SAP FI, and SAP PP.

## Key Organizational Elements in SAP SD

1. **Sales Organization** — The organizational unit responsible for selling products and services. A company can have multiple sales organizations for different regions or product lines.
2. **Distribution Channel** — The channel through which products reach customers (e.g., direct sales, wholesale, retail, online).
3. **Division** — A product group or product line within the company.
4. **Sales Area** — The combination of Sales Organization + Distribution Channel + Division. This is a critical concept in SAP SD.
5. **Sales Office** — A physical office location where sales activities are conducted.
6. **Sales Group** — A group of sales personnel within a sales office.

## SAP SD Master Data

### Customer Master Data
Customer master data contains all information about a company's customers. It is organized in three levels:

1. **General Data** — Data that applies across the entire organization (name, address, tax numbers). Created at client level.
2. **Company Code Data** — Financial data specific to a company code (payment terms, bank details, reconciliation account).
3. **Sales Area Data** — Sales-specific data for a particular sales area (pricing, shipping, billing preferences).

### Material Master Data (Sales View)
The material master contains product information. The sales-relevant views include:
- Sales Organization 1 & 2 views (sales unit, delivering plant, tax classification).
- Sales General/Plant view (availability check, transportation group).

### Pricing
SAP SD pricing is controlled through condition techniques:
- **Condition Types** — Define the type of price, discount, or surcharge (e.g., PR00 for base price).
- **Condition Tables** — Define the key combination for pricing (e.g., customer + material).
- **Access Sequences** — Define the order in which the system searches for pricing conditions.
- **Pricing Procedures** — Define the sequence and rules for calculating the final price.

## Key SAP SD Processes

### 1. Pre-Sales
- **Inquiry (VA11)** — Customer asks about products/services.
- **Quotation (VA21)** — Company provides a formal offer with prices and terms.

### 2. Sales Order Processing
- **Sales Order (VA01)** — Customer places an order. The sales order is the central document in SAP SD.
- **Availability Check** — System checks if requested quantity is available.
- **Credit Check** — System verifies the customer's credit limit.

### 3. Delivery
- **Outbound Delivery (VL01N)** — Create a delivery document for the sales order.
- **Picking** — Identify and collect the items from the warehouse.
- **Packing** — Pack items for shipment.
- **Goods Issue (VL02N)** — Post goods issue to reduce inventory and update accounting.

### 4. Billing
- **Invoice (VF01)** — Create a billing document based on the delivery.
- **Accounting Document** — The billing document automatically creates an accounting entry in SAP FI.

### 5. Payment
- **Customer Payment** — Recorded in SAP FI when the customer pays the invoice.

## Important SAP SD Transaction Codes

| T-Code | Description |
|--------|-------------|
| VA01 | Create Sales Order |
| VA02 | Change Sales Order |
| VA03 | Display Sales Order |
| VL01N | Create Outbound Delivery |
| VL02N | Change Outbound Delivery |
| VF01 | Create Billing Document |
| VF02 | Change Billing Document |
| VA11 | Create Inquiry |
| VA21 | Create Quotation |
| XD01 | Create Customer Master |
| VD01 | Create Customer (Sales) |

## Integration with Other Modules

- **SAP FI** — Billing creates accounting documents. Customer payments are recorded in FI.
- **SAP MM** — Availability check uses MM inventory data. Goods issue updates MM stock.
- **SAP PP** — Sales orders can trigger production orders.
- **SAP CO** — Cost of goods sold is posted to controlling.
