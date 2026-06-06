# azure-di-financial-sample

> **Copyright 2026 Ambreen Zaver, Callisto Tech.**
> Sample code licensed under MIT (matching Azure Samples conventions).
> See [LICENSE](LICENSE) for details.

Sample code demonstrating structured key-value extraction, normalization, and
reconciliation of financial documents using **Azure Document Intelligence**.

Contributed by **Ambreen Zaver, Callisto Tech** as a community sample for the
[Azure Samples — Document Intelligence Code Samples](https://github.com/Azure-Samples/document-intelligence-code-samples) repository.

---

## What this sample does

Standard Azure Document Intelligence output returns raw string KV pairs.
Financial reconciliation workflows need typed numeric values. This sample adds
a post-processing layer on top of the `prebuilt-document` model:

**Normalization** — converts raw Azure DI strings to Python `Decimal`:

| Raw value | Normalized |
|---|---|
| `"$75,000"` | `75000` |
| `"(12,500)"` | `-12500` (parenthetical negative) |
| `"75,000 USD"` | `75000` (trailing currency code stripped) |
| `"12.5%"` | `0.125` |
| `"N/A"`, `""` | `None` |

**Non-negative field protection** — W-2 box values printed in parentheses are
positive amounts (not losses). The `non_negative` parameter suppresses negative
parsing for those fields.

**Reconciliation** — compares extracted values against reference values from an
authoritative system and assigns severity ratings:

| Severity | Condition |
|---|---|
| `HIGH` | Absolute delta ≥ $500 |
| `MEDIUM` | Absolute delta ≥ $100 |
| `LOW` | Any non-zero delta below $100 |

---

## Supported form types

| Form | Description |
|---|---|
| IRS Form 1040 | Individual income tax return |
| W-2 | Wage and tax statement |
| Schedule C | Self-employment / business income |
| Schedule E | Rental and royalty income |
| Schedule K-1 (Form 1065) | Partnership income |

---

## Prerequisites

- Python 3.8+
- An Azure Document Intelligence resource ([create one](https://aka.ms/azsdk/documentintelligence))

```bash
pip install azure-ai-documentintelligence
pip install python-dotenv   # optional — for .env file support
```

---

## Setup

Set your credentials as environment variables:

**macOS / Linux:**
```bash
export DOCUMENTINTELLIGENCE_ENDPOINT=https://<resource>.cognitiveservices.azure.com/
export DOCUMENTINTELLIGENCE_API_KEY=<your-key>
```

**Windows:**
```cmd
setx DOCUMENTINTELLIGENCE_ENDPOINT https://<resource>.cognitiveservices.azure.com/
setx DOCUMENTINTELLIGENCE_API_KEY <your-key>
```
*(Restart terminal after `setx`.)*

Or create a `.env` file in the sample folder:
```
DOCUMENTINTELLIGENCE_ENDPOINT=https://<resource>.cognitiveservices.azure.com/
DOCUMENTINTELLIGENCE_API_KEY=<your-key>
```

---

## Run

```bash
cd "Python(v4.0)/Pre_or_post_processing_samples"
python sample_analyze_financial_documents.py
```

---

## Sample output

```
--- Form 1040 ---
FIELD                          EXTRACTED    REFERENCE      DELTA  SEVERITY
------------------------------------------------------------------------
agi                             83200.00      83200.00       0.00  LOW
wages                           82000.00      82000.00       0.00  LOW
total_tax                       11500.00      11500.00       0.00  LOW
tax_withheld                    13200.00      13200.00       0.00  LOW

--- W-2 ---
FIELD                          EXTRACTED    REFERENCE      DELTA  SEVERITY
------------------------------------------------------------------------
wages                           82000.00      82000.00       0.00  LOW
federal_withheld                13200.00      13200.00       0.00  LOW
ss_wages                        82000.00      82000.00       0.00  LOW

--- Schedule C ---
FIELD                          EXTRACTED    REFERENCE      DELTA  SEVERITY
------------------------------------------------------------------------
gross_receipts                  45000.00      45000.00       0.00  LOW
net_profit                      37400.00      37400.00       0.00  LOW

--- Schedule E ---
FIELD                          EXTRACTED    REFERENCE      DELTA  SEVERITY
------------------------------------------------------------------------
rental_income                   18000.00      18000.00       0.00  LOW

--- Schedule K-1 (1065) ---
FIELD                          EXTRACTED    REFERENCE      DELTA  SEVERITY
------------------------------------------------------------------------
ordinary_income                 18400.00      18400.00       0.00  LOW
interest_income                   320.00        320.00       0.00  LOW
```

---

## Key functions

| Function | Description |
|---|---|
| `normalize_value(raw, allow_negative)` | Parse raw Azure DI string to `Decimal` |
| `resolve_field_name(raw_key, field_map)` | Map Azure DI label to canonical field name |
| `extract_fields(client, pdf_bytes, ...)` | Submit to Azure DI, normalize all KV pairs |
| `reconcile(fields, reference_values, ...)` | Compute delta and severity vs reference |

---

## Adapting for your own forms

1. Build a `field_map` dict mapping Azure DI raw labels (lowercase) to your canonical field names
2. Pass `non_negative={"field_a", "field_b"}` for any field that should never be negative
3. Pass `reference_values={"field_a": 75000}` to `reconcile()` to enable delta scoring

```python
MY_FIELD_MAP = {
    "adjusted gross income": "agi",
    "wages salaries tips":   "wages",
}

fields = extract_fields(
    client, pdf_bytes,
    field_map=MY_FIELD_MAP,
    source_doc_type="IRS Form 1040",
)

fields = reconcile(fields, reference_values={"agi": 75000, "wages": 68000})
```

---

## Sample data

All PDFs in `Data/` were generated with entirely fictional data:

- **Names:** James Harrington (fictional)
- **SSNs:** `XXX-XX-1234` (masked — not a real SSN)
- **EINs:** `12-3456789`, `98-7654321` (fictional)
- **Addresses:** 742 Evergreen Terrace, Springfield IL (fictional)
- **Dollar amounts:** representative but invented

No real taxpayer data was used. Do not add real tax documents to this repository.

---

## File structure

```
azure-di-financial-sample/
├── Data/
│   ├── f1040_filled.pdf        # Synthetic IRS Form 1040
│   ├── fw2_filled.pdf          # Synthetic W-2
│   ├── f1040sc_filled.pdf      # Synthetic Schedule C
│   ├── f1040se_filled.pdf      # Synthetic Schedule E
│   └── f1065sk1_filled.pdf     # Synthetic Schedule K-1 (1065)
└── Python(v4.0)/
    └── Pre_or_post_processing_samples/
        ├── sample_analyze_financial_documents.py
        └── README_financial_documents.md
```

---

## Additional resources

- [Azure Document Intelligence documentation](https://aka.ms/azsdk/documentintelligence)
- [prebuilt-document model](https://learn.microsoft.com/azure/ai-services/document-intelligence/concept-general-document)
- [Python SDK reference](https://aka.ms/azsdk/python/documentintelligence/docs)
- [Azure Samples — Document Intelligence](https://github.com/Azure-Samples/document-intelligence-code-samples)

---

## License

MIT License — see [LICENSE](LICENSE).
Copyright 2026 Ambreen Zaver, Callisto Tech.
