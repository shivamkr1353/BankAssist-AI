# SAP ERP (Enterprise Resource Planning)

## What is ERP?

Enterprise Resource Planning (ERP) is a type of software that organizations use to manage and integrate the important parts of their businesses. An ERP software system integrates planning, purchasing, inventory, sales, marketing, finance, human resources, and more into a single system.

## What is SAP ERP?

SAP ERP is SAP's flagship enterprise resource planning software. It provides a centralized system where all business data flows through integrated modules. SAP ERP is used by thousands of organizations worldwide, from mid-size companies to Fortune 500 enterprises.

## SAP ERP Architecture

SAP ERP follows a three-tier architecture:

1. **Presentation Layer** — The user interface (SAP GUI or web browser).
2. **Application Layer** — The business logic and processing (SAP Application Server).
3. **Database Layer** — The data storage (database server).

## SAP ECC vs SAP S/4HANA

| Feature | SAP ECC | SAP S/4HANA |
|---------|---------|-------------|
| Database | Any supported DB (Oracle, SQL Server, DB2) | SAP HANA only |
| Architecture | Traditional disk-based | In-memory computing |
| UI | SAP GUI primarily | SAP Fiori (web-based) |
| Data Model | Aggregate tables | Simplified data model |
| Deployment | On-premise | On-premise, Cloud, or Hybrid |
| Maintenance | End of mainstream maintenance 2027 | Actively developed |

## Key Business Processes in SAP ERP

### Order-to-Cash (O2C)
The end-to-end sales process from receiving a customer order to receiving payment. Involves SAP SD and SAP FI modules.

### Procure-to-Pay (P2P)
The end-to-end procurement process from purchasing materials to paying vendors. Involves SAP MM and SAP FI modules.

### Plan-to-Produce
The manufacturing process from planning production to delivering finished goods. Involves SAP PP module.

### Record-to-Report
The financial process from recording transactions to generating financial reports. Involves SAP FI and SAP CO modules.

## Master Data in SAP

Master data is the core data that is shared across the organization. The main types of master data in SAP are:

1. **Customer Master** — Information about customers (address, payment terms, sales area data).
2. **Material Master** — Information about materials/products (description, units, pricing).
3. **Vendor Master** — Information about suppliers (address, payment terms, purchasing data).
4. **GL Account Master** — Chart of accounts and general ledger account definitions.

## SAP Implementation Methodology

SAP projects typically follow the ASAP (Accelerated SAP) methodology:

1. **Project Preparation** — Define scope, timeline, and team.
2. **Business Blueprint** — Document business requirements.
3. **Realization** — Configure the system and develop custom programs.
4. **Final Preparation** — Testing, training, and data migration.
5. **Go-Live & Support** — Launch the system and provide ongoing support.
