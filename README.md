# Healthcare Operations – Patient Journey Intelligence Platform

## An End-to-End Healthcare Data Engineering and Business Intelligence Project

## 1. Project Overview

The Healthcare Operations – Patient Journey Intelligence Platform is an end-to-end data engineering and analytics solution designed to transform raw healthcare operational data into structured, reliable, and meaningful insights.

The platform integrates healthcare datasets, performs data profiling and cleaning, resolves patient identities, builds a relational MySQL data warehouse, automates ETL workflows, analyzes patient journeys, and generates business intelligence insights through SQL analytics and management dashboards.

## 2. Project Objectives

- Profile and understand healthcare source datasets.
- Clean inconsistent and duplicate healthcare records.
- Perform patient identity resolution.
- Design and implement a relational healthcare data warehouse.
- Develop modular Python ETL workflows.
- Analyze patient journeys and reconcile healthcare records.
- Implement a data quality validation framework.
- Generate healthcare business intelligence using SQL.
- Develop management dashboards for operational monitoring.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and ETL development |
| Pandas | Data profiling and transformation |
| MySQL | Relational healthcare data warehouse |
| SQL | Data analysis and business intelligence |
| Git & GitHub | Version control and collaboration |
| BI / Dashboard Tools | Management reporting and visualization |

## 4. Project Architecture

```text
Healthcare Source Data
        |
        v
Source Profiling and Data Discovery
        |
        v
Data Cleaning and Patient Identity Resolution
        |
        v
MySQL Healthcare Data Warehouse
        |
        v
Modular Python ETL Pipeline
        |
        v
Patient Journey and Reconciliation
        |
        v
Data Quality Framework
        |
        v
SQL Business Intelligence
        |
        v
Management Dashboard
        |
        v
Healthcare Operational Insights
```

## 5. Mission-Wise Implementation

### Mission A – Source Profiling and Data Discovery
- Explore healthcare source datasets.
- Analyze data structures, columns, and record counts.
- Identify missing values and duplicate records.
- Understand source data characteristics.

### Mission B – Cleaning and Patient Identity Resolution
- Clean inconsistent healthcare records.
- Handle missing and invalid values.
- Identify duplicate patient records.
- Improve patient identity consistency.

### Mission C – MySQL Healthcare Data Warehouse
- Design a relational healthcare database.
- Create 11 relational tables.
- Implement primary and foreign key constraints.
- Create indexes for improved query performance.
- Develop an Entity Relationship Diagram.
- Prepare a data dictionary.
- Implement transaction-based warehouse loading.

### Mission D – Modular Python ETL Pipeline
- Develop reusable Python ETL components.
- Implement data extraction and transformation.
- Organize loading operations into modular workflows.
- Support automated data processing.

### Mission E – Patient Journey and Reconciliation
- Analyze patient journeys across healthcare datasets.
- Integrate relevant operational records.
- Reconcile patient and transaction information.
- Identify inconsistencies across datasets.

### Mission F – Data Quality Framework
- Implement data quality validation.
- Check completeness and consistency.
- Identify duplicate and missing records.
- Support reliable data processing.

### Mission G – SQL Business Intelligence
Develop SQL analytics for:
- Daily appointment analysis.
- Appointment-to-visit conversion.
- Patient waiting-time analysis.
- Consultation duration.
- Daily billing revenue.
- Bill and payment reconciliation.
- Laboratory turnaround time.
- Inpatient admission summaries.
- Pending laboratory orders.
- Patient revisit analysis.
- Prescribed versus dispensed medicines.
- Department operational scorecards.

### Mission H – Management Dashboard
- Develop management dashboard components.
- Visualize healthcare operational indicators.
- Monitor hospital performance.
- Present analytical insights for management decisions.

## 6. Healthcare Datasets

The project processes the following healthcare datasets:

| Dataset | Description |
|---|---|
| Patient Master | Patient demographic and registration information |
| Department Master | Hospital department details |
| Appointments | Appointment records |
| Visits | Patient consultation records |
| Lab Orders | Laboratory test information |
| Prescriptions | Prescribed medicine information |
| Pharmacy Dispensing | Medicine dispensing records |
| Admissions and Discharge | Inpatient admission information |
| Bills | Healthcare billing records |
| Payments | Payment transactions |

**Data Privacy:** Original healthcare source datasets and potentially sensitive patient information are excluded from this repository.

## 7. Data Warehouse Design

The relational MySQL warehouse consists of 11 tables:

1. Patient
2. Department
3. Doctor
4. Appointment
5. Visit
6. Lab_Order
7. Prescription
8. Pharmacy_Dispensing
9. Admission
10. Bill
11. Payment

The warehouse uses surrogate primary keys, source identifiers, foreign key relationships, and indexes.

### Supporting Documentation
- `documentation/data_dictionary.md`
- `documentation/er_diagram.md`

## 8. Repository Structure

```text
Healthcare-Operations-Patient-Journey-Intelligence-Platform/
│
├── README.md
├── config/
├── src/
├── tests/
│
└── CarePoint_Healthcare_Data_Engineering/
    ├── documentation/
    │   ├── data_dictionary.md
    │   ├── data_quality_report.csv
    │   └── er_diagram.md
    │
    ├── sql/
    │   ├── schema.sql
    │   └── mission_g_*.sql
    │
    ├── src/
    │   ├── data_profiling.py
    │   └── load_warehouse.py
    │
    └── .gitignore
```

## 9. Expected Outcomes

- Improved visibility into patient journeys.
- Better healthcare data consistency.
- Structured healthcare data storage.
- Automated data processing.
- Reliable data quality validation.
- Appointment and consultation performance analysis.
- Billing and payment monitoring.
- Laboratory and pharmacy operational insights.
- Management-level healthcare reporting.

## 10. Installation and Execution

### Prerequisites
- Python 3.x
- MySQL Server
- Pandas
- mysql-connector-python

### Clone the repository

```bash
git clone https://github.com/pavanyadi777-cmd/Healthcare-Operations-Patient-Journey-Intelligence-Platform.git
```

### Navigate to the project

```bash
cd Healthcare-Operations-Patient-Journey-Intelligence-Platform/CarePoint_Healthcare_Data_Engineering
```

### Install dependencies

```bash
pip install pandas mysql-connector-python
```

### Create the database

```sql
CREATE DATABASE carepoint_healthcare;
```

### Create warehouse tables

```bash
mysql -u root -p carepoint_healthcare < sql/schema.sql
```

### Run data profiling

```bash
python src/data_profiling.py
```

### Load the warehouse

Place authorized healthcare CSV files in the required local `data/` directory, then run:

```bash
python src/load_warehouse.py
```

### Execute SQL analytics

```bash
mysql -u root -p carepoint_healthcare < sql/mission_g_business_intelligence.sql
```

**Note:** Healthcare source CSV files are not included in the repository. The data loading workflow requires authorized local source files.

## 11. Learning Outcomes

- Healthcare data engineering.
- Python and Pandas data processing.
- Data profiling and data quality management.
- Relational database design.
- MySQL and advanced SQL.
- ETL pipeline development.
- Patient journey analysis.
- Data reconciliation.
- Business intelligence and dashboard development.
- Version control and collaborative development.

## 12. Future Enhancements

- Cloud-based healthcare data storage.
- Automated scheduled ETL execution.
- Advanced patient journey analytics.
- Predictive healthcare operational analytics.
- Real-time dashboard integration.
- Enhanced data governance and monitoring.

## 13. Project Information

**Project Name:** Healthcare Operations – Patient Journey Intelligence Platform

**Domain:** Healthcare Data Engineering and Business Intelligence

**Project Type:** End-to-End Data Engineering and Analytics

**Core Technologies:** Python, Pandas, MySQL, SQL, ETL and BI Tools
