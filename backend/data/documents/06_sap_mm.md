# SAP MM (Materials Management)

## What is SAP MM?

SAP MM (Materials Management) is a core module in SAP ERP that handles all aspects of material procurement, inventory management, and goods movement. It covers the entire procurement cycle from purchasing to goods receipt to invoice verification.

## Key Organizational Elements in SAP MM

1. **Plant** — A manufacturing facility, warehouse, or distribution center. Each plant belongs to a company code.
2. **Storage Location** — A sub-division of a plant where materials are physically stored.
3. **Purchasing Organization** — The organizational unit responsible for procurement activities.
4. **Purchasing Group** — A group of buyers responsible for specific procurement activities.

## SAP MM Master Data

### Material Master Data
The material master is the central repository for all information about materials/products. It contains multiple views:

1. **Basic Data** — Material description, unit of measure, material group.
2. **Purchasing View** — Purchasing group, order unit, planned delivery time.
3. **MRP View** — MRP type, reorder point, safety stock, lot size.
4. **Storage View** — Storage conditions, temperature requirements.
5. **Accounting View** — Valuation class, price control (standard or moving average).
6. **Sales View** — Sales unit, delivery plant, tax classification.

### Vendor Master Data
Vendor master data contains information about suppliers:

1. **General Data** — Vendor name, address, communication details.
2. **Company Code Data** — Payment terms, bank details, reconciliation account.
3. **Purchasing Data** — Order currency, purchasing conditions, partner functions.

## Key SAP MM Processes

### 1. Procurement Cycle

#### Purchase Requisition (ME51N)
An internal request to purchase materials. Can be created manually or generated automatically by MRP.

#### Request for Quotation - RFQ (ME41)
Sent to multiple vendors to compare prices and terms.

#### Purchase Order (ME21N)
A formal order sent to a vendor to supply materials. The PO contains:
- Vendor information
- Material details (quantity, price, delivery date)
- Delivery address
- Payment terms

#### Goods Receipt (MIGO)
When materials arrive at the plant:
- Quantity is checked against the PO.
- Quality inspection may be triggered.
- Inventory is updated.
- An accounting document is created (stock account debited, GR/IR account credited).

#### Invoice Verification (MIRO)
The vendor's invoice is checked against the PO and goods receipt:
- Three-way match: PO quantity/price vs. GR quantity vs. Invoice amount.
- If matched, the invoice is posted and payment is scheduled.

#### Payment
Vendor payment is processed through SAP FI.

### 2. Inventory Management

SAP MM tracks all goods movements:

- **Goods Receipt (101)** — Material received from vendor.
- **Goods Issue (201)** — Material consumed or issued.
- **Stock Transfer (301)** — Material moved between plants or storage locations.
- **Transfer Posting (309)** — Change material type or valuation.

### Stock Types:
- **Unrestricted Use** — Available for use.
- **Quality Inspection** — Pending quality check.
- **Blocked Stock** — Not available for use.

### 3. Material Requirements Planning (MRP)

MRP automatically calculates:
- What materials are needed.
- How much is needed.
- When they are needed.

Based on:
- Sales orders and forecasts (demand).
- Current inventory levels.
- Lead times and safety stock.

## Important SAP MM Transaction Codes

| T-Code | Description |
|--------|-------------|
| MM01 | Create Material Master |
| MM02 | Change Material Master |
| MM03 | Display Material Master |
| ME21N | Create Purchase Order |
| ME22N | Change Purchase Order |
| ME51N | Create Purchase Requisition |
| MIGO | Goods Movement |
| MIRO | Invoice Verification |
| MMBE | Stock Overview |
| MB52 | Warehouse Stocks |

## Integration with Other Modules

- **SAP FI** — Goods receipt and invoice posting create accounting documents.
- **SAP SD** — Availability check, goods issue for sales deliveries.
- **SAP PP** — MRP generates planned orders; production consumes materials.
- **SAP QM** — Quality inspections triggered at goods receipt.
- **SAP WM** — Warehouse management for detailed storage bin management.
