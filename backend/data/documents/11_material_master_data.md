# Material Master Data in SAP

## What is Material Master Data?

The material master is the central source of information about all materials (products, raw materials, spare parts, services) in SAP. It is one of the most important master data objects and is used across multiple modules including SAP MM, SAP SD, SAP PP, SAP FI, and SAP QM.

## Material Master Views

The material master is organized into views, each relevant to a specific functional area:

### Basic Data Views
- **Basic Data 1 & 2** — Material description, unit of measure, material group, weight, dimensions.
- **Classification** — Characteristics and class assignments.

### Sales Views
- **Sales Org 1 & 2** — Sales unit, delivering plant, tax classification, material group.
- **Sales General/Plant** — Availability check group, transportation group, loading group.

### Purchasing Views
- **Purchasing** — Base unit of measure, purchasing group, planned delivery time, over/under delivery tolerance.
- **Purchase Order Text** — Default text for purchase orders.

### MRP Views
- **MRP 1** — MRP type (deterministic, consumption-based), reorder point, MRP controller.
- **MRP 2** — Planned delivery time, GR processing time, safety stock.
- **MRP 3** — Strategy group, availability check.
- **MRP 4** — BOM explosion, repetitive manufacturing settings.

### Storage Views
- **General Plant Data / Storage 1** — Issue storage location, temperature conditions.
- **Warehouse Management** — WM-specific settings.

### Quality Management Views
- **Quality Management** — QM procurement key, inspection type settings.

### Accounting Views
- **Accounting 1 & 2** — Valuation class, price control (S = standard, V = moving average), standard price or moving average price.

### Costing Views
- **Costing 1 & 2** — Cost elements, overhead groups.

## Material Types

Material types control:
- Which views are available.
- Number ranges for material numbers.
- Whether the material is stocked or non-stocked.
- Which accounts are used for valuation.

Common material types:
- **ROH (Raw Materials)** — Materials consumed in production.
- **HALB (Semi-Finished Goods)** — Intermediate products.
- **FERT (Finished Goods)** — Products sold to customers.
- **HAWA (Trading Goods)** — Products purchased and resold without modification.
- **DIEN (Services)** — Service materials.

## Price Control

Two methods of inventory valuation:

### Standard Price (S)
- Material is always valued at a fixed standard price.
- Price differences are posted to a price difference account.
- Used for finished goods and semi-finished goods.

### Moving Average Price (V)
- Material price adjusts with each goods receipt.
- New price = (Old Stock Value + GR Value) / (Old Quantity + GR Quantity).
- Used for raw materials and trading goods.

## Units of Measure

- **Base Unit of Measure** — The unit used for inventory management.
- **Order Unit** — The unit used for purchasing.
- **Sales Unit** — The unit used for selling.
- Conversion factors are maintained between different units.

## Transaction Codes

| T-Code | Description |
|--------|-------------|
| MM01 | Create Material Master |
| MM02 | Change Material Master |
| MM03 | Display Material Master |
| MMBE | Stock Overview |
| MM60 | Materials with Negative Stocks |

## Common Material Master Issues

1. **Missing Views** — Material created without required views (e.g., no purchasing view means PO cannot reference it).
2. **Wrong Valuation** — Incorrect price control or standard price.
3. **Missing Plant Data** — Material exists at client level but not extended to the required plant.
4. **Unit of Measure Errors** — Incorrect conversion between base unit and order/sales unit.
5. **MRP Configuration** — Wrong MRP type or lot size causing incorrect planning.
