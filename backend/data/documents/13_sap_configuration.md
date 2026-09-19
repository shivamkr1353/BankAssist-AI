# Basic SAP Configuration Concepts

## What is SAP Configuration?

SAP configuration (also called customizing) is the process of setting up SAP to match a company's specific business requirements. Instead of writing custom code, consultants configure the system using SAP's built-in settings. Configuration is done through the Implementation Guide (IMG), accessed via transaction SPRO.

## Enterprise Structure Configuration

The first step in any SAP implementation is defining the enterprise structure:

### Client
- The highest level in SAP.
- Represents the entire corporate group.
- All data at client level is shared across the organization.

### Company Code
- Represents a legally independent entity.
- Has its own balance sheet and profit & loss statement.
- Each company code is assigned to a client.

### Plant
- A manufacturing facility, warehouse, or distribution center.
- Each plant is assigned to a company code.

### Sales Organization
- Responsible for selling products.
- Assigned to a company code.

### Distribution Channel
- The method of product distribution (e.g., direct, wholesale).
- Assigned to a sales organization.

### Division
- Product line or product group.
- Assigned to a sales organization.

### Purchasing Organization
- Responsible for procurement.
- Assigned to a company code or plant.

## Configuration vs Development

| Aspect | Configuration | Development |
|--------|---------------|-------------|
| Method | IMG settings, table entries | ABAP programming, Fiori apps |
| Performed by | Functional consultants | Technical consultants (ABAP developers) |
| Risk | Lower (using standard features) | Higher (custom code can introduce bugs) |
| Upgrades | Usually preserved during upgrades | May need rework after upgrades |
| Tool | SPRO (IMG) | SE38, SE80, Eclipse ADT |

## Key Configuration Areas

### Number Ranges
- Define the range of numbers for documents (sales orders, purchase orders, material numbers).
- Can be internal (system-assigned) or external (user-defined).

### Document Types
- Control the behavior of documents.
- Examples: Standard Order (OR), Returns (RE), Standard PO (NB).

### Pricing Configuration
1. Define condition types (price, discount, surcharge, tax).
2. Define condition tables (key combinations).
3. Define access sequences (search order).
4. Define pricing procedures (calculation schema).
5. Assign pricing procedure to sales area.

### Output Determination
- Configure how and when documents are printed or sent electronically.
- Output types, conditions, and partner functions.

### Partner Determination
- Define which partner functions are required for each transaction.
- Set up partner determination procedures.

### Credit Management
- Define credit control areas.
- Assign credit limits to customers.
- Configure automatic credit checks.

## Transport System

Changes made in the development system are transported to quality and production through the transport system:

1. **Customizing Request** — Contains configuration changes.
2. **Workbench Request** — Contains development objects (programs, tables).
3. **Transport Route** — DEV → QAS → PRD.

Steps:
1. Make changes in DEV.
2. Save changes to a transport request.
3. Release the transport request.
4. Import the transport into QAS for testing.
5. After successful testing, import into PRD.

## Best Practices

1. Always document configuration changes.
2. Test all changes in the quality system before production.
3. Prefer configuration over custom development when possible.
4. Follow SAP's recommended best practices.
5. Use meaningful descriptions for all configuration entries.
