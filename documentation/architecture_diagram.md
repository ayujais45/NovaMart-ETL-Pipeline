# NovaMart – ETL Pipeline Architecture Diagram

## Project Architecture

This diagram illustrates the overall architecture of the NovaMart Automated ETL Pipeline, including source data extraction, validation, transformation, MySQL warehouse loading, monitoring, and verification.

```mermaid
flowchart TD
    A["Source CSV Files<br/>Sales Orders, Customers,<br/>Products and Stores"]
    B["A-G: Core ETL Pipeline"]
    C["Data Extraction and Profiling"]
    D["Data Validation and Cleaning"]
    E["Valid Records"]
    F["Rejected Records"]
    G["Data Transformation<br/>Net Sales Calculation"]
    H[("MySQL Data Warehouse")]
    I["H-M: Configuration<br/>JSON Configuration"]
    J["Reusable Python Modules<br/>Logging and Utilities"]
    K["Incremental Batch Comparison"]
    L["Data Quality Scorecard"]
    M["Pipeline Run Summary"]
    N["Post-Load Verification"]
    O["Final Reports and Reconciliation"]
    P["Section 6<br/>Incident Analysis"]
    Q["Section 7<br/>SQL Checks"]

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    G --> H
    F --> H

    I --> J
    J --> K
    J --> L
    J --> M
    H --> L
    H --> M
    H --> N
    K --> O
    L --> O
    M --> O
    N --> O
    H --> P
    H --> Q
```

## Architecture Components

1. **Source Data:** Retail sales, customer, product, and store CSV files.
2. **Core ETL (Tasks A–G):** Extraction, profiling, validation, cleaning, transformation, and warehouse loading.
3. **MySQL Warehouse:** Stores valid sales, master data, rejected records, and ETL execution logs.
4. **Pipeline Configuration (Task H):** Centralized JSON configuration for file paths, database settings, and validation rules.
5. **Reusable Modules (Task I):** Modular Python utilities, extraction structure, and logging.
6. **Incremental Loading (Task J):** Compares incoming records with existing records to identify new and duplicate records.
7. **Data Quality Scorecard (Task K):** Generates data quality metrics.
8. **Pipeline Run Summary (Task L):** Reports execution status, record counts, and duration.
9. **Post-Load Verification (Task M):** Checks database counts and reconciliation conditions.
10. **Additional Team Components:** Incident analysis and SQL checks.

**Note:** The H–M integration runner coordinates configuration, incremental comparison, report generation, and read-only warehouse verification. The core warehouse-loading process is handled separately by the ETL loading implementation.
