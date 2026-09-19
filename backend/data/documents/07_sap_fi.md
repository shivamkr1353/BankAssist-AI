# SAP FI (Financial Accounting)

## What is SAP FI?

SAP FI (Financial Accounting) is the core financial module in SAP ERP. It records all financial transactions, maintains the general ledger, and generates financial statements. SAP FI ensures compliance with international accounting standards and local legal requirements.

## Key Organizational Elements in SAP FI

1. **Client** — The highest organizational level in SAP. Represents the entire corporate group.
2. **Company Code** — Represents a legally independent entity within the client. Each company code has its own balance sheet and profit/loss statement.
3. **Business Area** — Used for internal reporting across company codes.
4. **Fiscal Year Variant** — Defines the fiscal year structure (periods, special periods).

## SAP FI Sub-Modules

### 1. General Ledger (FI-GL)
The general ledger is the central repository for all financial postings. Every financial transaction in SAP ultimately creates an entry in the general ledger.

Key concepts:
- **Chart of Accounts** — A list of all GL accounts used by a company code.
- **Account Groups** — Categorize GL accounts (assets, liabilities, expenses, revenue).
- **Document Principle** — Every posting creates a document with a unique document number.
- **Double-Entry Bookkeeping** — Every debit has a corresponding credit.

### 2. Accounts Payable (FI-AP)
Manages vendor invoices and payments:
- Vendor invoice posting.
- Payment processing (automatic payment program).
- Vendor aging reports.
- Down payments to vendors.

### 3. Accounts Receivable (FI-AR)
Manages customer invoices and incoming payments:
- Customer invoice posting (often automatic from SAP SD billing).
- Incoming payment processing.
- Customer aging reports.
- Dunning (payment reminders).
- Credit management.

### 4. Asset Accounting (FI-AA)
Manages fixed assets:
- Asset acquisition.
- Depreciation calculation and posting.
- Asset retirement and transfer.
- Asset reports.

### 5. Bank Accounting (FI-BL)
Manages bank transactions:
- Bank master data.
- Bank reconciliation.
- Electronic bank statements.

## Key Financial Processes

### Period-End Closing
At the end of each accounting period, several activities are performed:
1. Post recurring entries.
2. Post accruals and deferrals.
3. Run depreciation.
4. Foreign currency valuation.
5. GR/IR clearing.
6. Financial statement generation.

### Year-End Closing
Additional activities at fiscal year end:
1. Carry forward balances.
2. Close the fiscal year.
3. Generate annual financial statements.
4. Audit preparation.

## Important SAP FI Transaction Codes

| T-Code | Description |
|--------|-------------|
| FB01 | Post Document |
| FB02 | Change Document |
| FB03 | Display Document |
| F-28 | Incoming Payment |
| F-53 | Outgoing Payment |
| FS00 | GL Account Master |
| FK01 | Create Vendor Master |
| FD01 | Create Customer Master |
| F.01 | Financial Statements |
| FAGL_FC_VAL | Foreign Currency Valuation |

## Integration with Other Modules

- **SAP SD** — Billing documents automatically create accounting entries (revenue recognition, customer receivable).
- **SAP MM** — Goods receipt creates material stock entries. Invoice verification posts vendor payable.
- **SAP CO** — Cost allocations, overhead calculations, profitability analysis.
- **SAP HR** — Payroll results create accounting entries.
- **SAP AA** — Asset postings create GL entries.
