# NovaMart – Automated ETL Pipeline Development and Troubleshooting

## Project Overview

NovaMart is a retail data engineering project developed as part of the Day 04 HCL Hackathon. The project focuses on building and monitoring an ETL (Extract, Transform, Load) pipeline to process retail sales data, validate data quality, load records into a MySQL database, and verify pipeline execution.

The pipeline works with sales orders, customer details, product information, and store data. It also supports incremental batch comparison, data quality monitoring, execution summaries, and post-load verification.

## Project Objectives

- Extract data from multiple CSV source files.
- Validate records and identify invalid data.
- Transform sales data and calculate net sales.
- Load valid records into a MySQL database.
- Maintain pipeline execution logs.
- Support incremental loading by identifying new records.
- Generate data quality scorecards and run summaries.
- Verify database records and reconcile source, valid, rejected, and loaded counts.

## ETL Workflow

```text
CSV Source Files
       |
       v
    Extraction
       |
       v
 Data Validation
       |
       v
 Data Transformation
       |
       v
   MySQL Loading
       |
       v
 Monitoring and Audit
       |
       v
 Reconciliation and Reports
```

## Technologies Used

- **Python** – ETL development and automation
- **Pandas** – Data processing and analysis
- **MySQL** – Database storage and verification
- **MySQL Connector** – Python database connectivity
- **CSV** – Source and output data files
- **Logging** – Pipeline execution tracking
- **Git and GitHub** – Version control and collaboration
- **VS Code** – Development environment

## Project Structure

```text
NovaMart-ETL-Pipeline/
│
├── config/
│   └── config.json
│
├── data/
│   ├── sales_orders.csv
│   ├── customers.csv
│   ├── products.csv
│   ├── stores.csv
│   └── sales_orders_batch2.csv
│
├── reports/
│   ├── logs/
│   ├── run_summaries/
│   └── scorecards/
│
├── screenshots/
│   └── Task H to M/
│
├── sql/
│   └── novamart_schema.sql
│
├── src/
│   ├── extraction/
│   ├── incremental_loading/
│   ├── monitoring/
│   ├── pipeline/
│   ├── config_loader.py
│   └── test_extraction.py
│
├── .gitignore
└── README.md
```

## Tasks and Implementation

### Tasks A–G: Core ETL Pipeline

The core ETL implementation covers source extraction, data validation, transformation, database schema creation, warehouse loading, reconciliation, and recovery.

### Tasks H–M: Pipeline Configuration, Monitoring and Verification

| Task | Description |
|---|---|
| H | Configurable pipeline using a JSON configuration file |
| I | Reusable pipeline modules, logging, utility functions, and extraction structure |
| J | Incremental batch comparison to identify new and existing records |
| K | Data quality scorecard generation |
| L | Pipeline execution summary generation |
| M | Post-load database verification and reconciliation |

The H–M integration runner coordinates configuration loading, incremental comparison, monitoring reports, and read-only database verification.

## Data Quality Results

The generated scorecard reported the following results:

| Metric | Result |
|---|---:|
| Total Source Records | 5,000 |
| Valid Records | 4,824 |
| Rejected Records | 176 |
| Data Quality Score | 96.48% |
| Duplicate Order IDs | 1 |

The scorecard also checks missing values, invalid quantities, invalid unit prices, and invalid customer, product, and store references.

Report location:

`reports/scorecards/data_quality_scorecard.csv`

## Incremental Loading Results

The second batch was compared against the existing sales batch.

| Metric | Result |
|---|---:|
| Incoming Records | 1,000 |
| Existing Records | 500 |
| New Records | 500 |
| Duplicate Records | 1 |

This comparison identifies records that are new to the existing batch.

## Database Verification

Database: `NovaMart_ETL_DB`

| Table | Records |
|---|---:|
| customers | 500 |
| products | 150 |
| stores | 30 |
| sales | 4,824 |
| rejected_records | 176 |
| etl_run_log | 1 |

### Reconciliation

- Source Records = 5,000
- Valid Records = 4,824
- Rejected Records = 176
- Loaded Records = 4,824

**Validation checks:**

- Valid + Rejected = Source: PASS
- Valid = Loaded: PASS

## Generated Reports

- `reports/logs/pipeline.log` – Pipeline execution logs
- `reports/scorecards/data_quality_scorecard.csv` – Data quality metrics
- `reports/run_summaries/pipeline_run_summary.csv` – Pipeline execution summary

## How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/ayujais45/NovaMart-ETL-Pipeline.git
cd NovaMart-ETL-Pipeline
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install pandas mysql-connector-python
```

### 4. Configure MySQL

- Start your MySQL server.
- Create the database and tables using `sql/novamart_schema.sql`.
- Update database connection details in `config/config.json`.
- Set your MySQL password through the `MYSQL_PASSWORD` environment variable.

For PowerShell:

```powershell
$env:MYSQL_PASSWORD = Read-Host "Enter MySQL password"
```

### 5. Run the H–M integration verification

```bash
python src/pipeline/pipeline_runner.py
```

The runner verifies configuration, incremental batch comparison, scorecard generation, run summary generation, and post-load database reconciliation.

**Note:** The H–M runner does not independently execute a fresh warehouse load. The core warehouse loading process is handled separately by the existing ETL loading implementation.

## Team Contributions

The project was developed collaboratively.

- **Ayushi Jaiswal:** Tasks H–M – Configuration, reusable pipeline structure, incremental loading verification, data quality scorecard, run summary, and post-load verification.
- **Jangam Pallavi:** Core ETL implementation, Tasks A–G.
- **Chalamsetty Nivas Krishna:** Incident analysis and related project components.
- **Duttala Navadeep Reddy:** SQL database checks and related project components.

## Repository

GitHub: https://github.com/ayujais45/NovaMart-ETL-Pipeline

## Conclusion

The NovaMart project demonstrates a structured approach to retail ETL processing, data quality monitoring, incremental batch comparison, database verification, and execution reporting. The implementation provides visibility into data processing results and helps ensure that valid and rejected records are properly accounted for.