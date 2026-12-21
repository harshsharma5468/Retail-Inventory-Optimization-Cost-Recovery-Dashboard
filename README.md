# Retail Inventory Optimization & Cost Recovery Dashboard

## Project Overview
This project implements a comprehensive analytics solution for identifying and addressing excess retail inventory. Using advanced SQL, Python statistical analysis, and business intelligence tools, we provide actionable insights to recover costs and optimize inventory management processes.

## Business Problem
Retailers often struggle with excess inventory that ties up capital and warehouse space without generating revenue. This project addresses the challenge of identifying slow-moving inventory and quantifying its financial impact to enable data-driven decisions for cost recovery.

## Review the analysis

- [Excess inventory SQL](sql/1_excess_inventory.sql) — stock aging and estimated recoverable value.
- [Supplier risk](sql/2_supplier_risk.sql) and [lost margin](sql/3_lost_margin.sql) queries.
- [Scenario simulation](python/scenario_simulation.py) — modeled reduction in excess inventory.
- [Power BI DAX](powerbi/DAX_formulas.txt) and [Tableau calculations](tableau/calculated_fields.txt).

## Solution Components

### 1. Data Sources
- **Sales Data**: Brazilian E-Commerce Dataset (Olist) for transaction patterns
- **Inventory Data**: Walmart Sales Forecast Dataset for stock levels
- **Supplier Data**: US Census Import Data for vendor reliability metrics

### 2. Technical Architecture
- **Database**: MySQL with ANSI SQL-compliant queries
- **Analytics**: Python with pandas, scipy.stats for statistical validation
- **Visualization**: Power BI DAX and Tableau calculated-field templates for building executive dashboards
- **Validation**: 95% confidence intervals and hypothesis testing (p < 0.05)

### 3. Business Logic Implementation
- **Excess Inventory Rule**: Items with `days_since_last_sale > 180` AND `current_stock > 0`
- **Cost Recovery Formula**: `(current_stock * cost_per_unit) * 0.7`
- **Statistical Validation**: Hypothesis testing to investigate relationships between inventory variables

## Key Features

### Advanced SQL Analytics
- Excess inventory identification queries
- Supplier risk assessment
- Lost margin calculations
- Comprehensive data quality checks

### Statistical Analysis
- Hypothesis testing for inventory correlations
- Confidence interval calculations
- Scenario simulation for inventory reduction impact
- Data quality validation with 5% null threshold

### Business Intelligence Dashboards
- Power BI with pre-built DAX formulas for key metrics
- Tableau calculated fields for complex aggregations
- Executive-level KPIs and trend analysis

## Setup Instructions

### Prerequisites
- MySQL server installation
- Python 3.8+ with pip
- Access to the specified datasets or synthetic data generation capability

### Installation Steps
1. Clone the repository
2. Install Python dependencies: `pip install -r requirements.txt`
3. Set up MySQL database and configure connection parameters
4. Run data download script: `sh setup/download_data.sh`
5. Execute SQL scripts in sequence to populate the database

### Configuration
Update the database connection parameters in `setup/db_connection.py` with your MySQL credentials.

## Usage

### Data Processing Pipeline
1. Run `python python/data_validation.py` to validate data quality
2. Execute `python/statistical_analysis.ipynb` for exploratory analysis
3. Run `python python/scenario_simulation.py` to model inventory reduction impacts

### Dashboard Creation
Import the DAX formulas in `powerbi/DAX_formulas.txt` into Power BI Desktop
Import the calculated fields in `tableau/calculated_fields.txt` into Tableau

## Illustrative scenario results

The [executive summary](executive_summary.md) contains historical scenario estimates; these figures are not independently reproduced here and are not realized savings. The 70% recovery factor is a modeling assumption, not an observed recovery rate.

- Identification of $1.25M in excess inventory requiring action
- Reported statistical relationship between inventory age and stock levels (p < 0.05)
- Scenario modeling showing potential $187K savings from 15% inventory reduction
- Actionable recommendations for immediate cost recovery

## Ethical Considerations
Validate regional coverage, dataset provenance, and database access controls before using results for operational decisions.


## 📊 Power BI Dashboard Setup

### Step 1: Install Power BI Desktop
1. Download from [Microsoft Power BI Desktop](https://powerbi.microsoft.com/desktop/)
2. Install and launch Power BI Desktop

### Step 2: Connect to MySQL Database
1. Click **Get Data** → **More...**
2. Search for **MySQL** and select it
3. Enter connection details:
   ```
   Server: localhost:3306
   Database: retail_inventory
   ```
4. Choose **Database** authentication
5. Enter your MySQL username/password
6. Select **DirectQuery** mode (recommended for real-time data)

### Step 3: Load Required Tables
Select these tables:
- `inventory`
- `products` 
- `stores`
- `sales`
- `suppliers`
- `orders`

Click **Load**

### Step 4: Create Measures Using DAX Formulas

In Power BI, click **Modeling** tab → **New Measure** and add these:

```dax
Excess Value = 
SUMX(
  FILTER(Inventory, Inventory[days_since_last_sale] > 180),
  Inventory[current_stock] * Inventory[cost_per_unit]
)

Cost Recovery Potential = 
SUMX(
  FILTER(Inventory, Inventory[days_since_last_sale] > 180),
  Inventory[current_stock] * Inventory[cost_per_unit] * 0.7
)

Excess Inventory Count = 
COUNTROWS(
  FILTER(Inventory, Inventory[days_since_last_sale] > 180 && Inventory[current_stock] > 0)
)

Total Inventory Value = 
SUMX(Inventory, Inventory[current_stock] * Inventory[cost_per_unit])

Excess as % of Total = 
DIVIDE([Cost Recovery Potential], [Total Inventory Value], 0)

Avg Days Since Last Sale = 
AVERAGE(Inventory[days_since_last_sale])

Store Excess Rank = 
RANKX(
  ALL(Stores[store_name]),
  CALCULATE([Cost Recovery Potential], ALLEXCEPT(Stores, Stores[store_name])),
  ,
  DESC,
  DENSE
)
```

### Step 5: Build Dashboard Pages

Create these visuals:

**Page 1: Executive Summary**
- Card: Total Excess Value
- Card: Number of Excess Items  
- Column chart: Excess Value by Product Category

**Page 2: Store Performance**
- Map: Excess Value by Location
- Bar chart: Top 10 Stores by Excess Inventory

**Page 3: Supplier Analysis**
- Table: Supplier Risk Score
- Scatter plot: On-Time Rate vs Delivery Delay

---

## 📈 Tableau Dashboard Setup

### Step 1: Install Tableau Desktop
1. Download from [Tableau Desktop](https://www.tableau.com/products/desktop)
2. Install and launch Tableau Desktop

### Step 2: Connect to MySQL
1. Select **MySQL** from data sources
2. Enter connection details:
   ```
   Server: localhost
   Port: 3306
   Username: your_username
   Password: your_password
   Default Database: retail_inventory
   ```
3. Click **Sign In**

### Step 3: Select Tables
Drag and drop these tables:
- `inventory`
- `products`
- `stores`
- `sales`

Join them using relationships:
- `inventory.product_id` → `products.product_id`
- `inventory.store_id` → `stores.store_id`

### Step 4: Create Calculated Fields

Go to **Analysis** → **Create Calculated Field** and add:

```tableau
Excess Value:
IF [days_since_last_sale] > 180 THEN [current_stock] * [cost_per_unit] END

Cost Recovery Potential:
IF [days_since_last_sale] > 180 THEN [current_stock] * [cost_per_unit] * 0.7 END

Excess Inventory Flag:
IF [days_since_last_sale] > 180 AND [current_stock] > 0 THEN "Yes" ELSE "No" END

Store Excess Value:
{ FIXED [store_name]:
  SUM(
    IF [days_since_last_sale] > 180
    THEN [current_stock] * [cost_per_unit]
    END
  )
}

Category Excess %:
{ FIXED [product_category_name]:
  SUM(
    IF [days_since_last_sale] > 180
    THEN [Cost Recovery Potential]
    END
  ) / TOTAL(SUM([Cost Recovery Potential]))
}
```

### Step 5: Build Dashboards

**Dashboard 1: Executive Overview**
- Sheet 1: KPI Cards (Total Excess Value, Item Count, Average Days)
- Sheet 2: Horizontal bar chart (Top 10 Categories by Excess Value)

**Dashboard 2: Geographic Analysis**  
- Sheet 1: Map showing excess inventory by store location
- Sheet 2: Treemap of stores by excess value

**Dashboard 3: Action Plan**
- Sheet 1: Detail table of excess inventory items
- Sheet 2: Timeline of inventory aging

---

## 🚀 Quick Start Dashboard Template

### Power BI Quick Setup:
1. **Open Power BI Desktop**
2. **Get Data** → **MySQL Database**
3. **Enter**: `localhost:3306` and `retail_inventory`
4. **Load tables**: inventory, products, stores
5. **Create measure**:
   ```dax
   Excess Value = SUMX(FILTER(Inventory, Inventory[days_since_last_sale] > 180), Inventory[current_stock] * Inventory[cost_per_unit])
   ```
6. **Visualizations**: Drag measures to charts

### Tableau Quick Setup:
1. **Open Tableau Desktop**
2. **Connect to MySQL**: localhost:3306, retail_inventory
3. **Select tables**: inventory, products, stores
4. **Create calculated field**:
   ```tableau
   IF [days_since_last_sale] > 180 THEN [current_stock] * [cost_per_unit] END
   ```
5. **Build viz**: Drag fields to Rows/Columns/Shapes

---

## 📋 Dashboard Components Checklist

**For Both Tools:**
- [ ] Excess inventory KPIs
- [ ] Geographic distribution map
- [ ] Category-wise breakdown
- [ ] Time-based trends
- [ ] Store performance ranking
- [ ] Cost recovery potential
- [ ] Actionable recommendations

**Export Options:**
- **Power BI**: Publish to Power BI Service
- **Tableau**: Publish to Tableau Server/Online

---

## 🎯 Expected Output

The prior executive summary describes the following illustrative outputs; actual dashboard values depend on loaded data:
- **$1.24M+** in excess inventory value
- **125+** excess inventory items  
- **Top-performing stores** by excess value
- **High-risk product categories**
- **Actionable insights** for inventory reduction

Refresh behavior depends on your BI tool connection mode and configuration. This repository provides SQL, analysis scripts and BI calculation templates, not a packaged or hosted dashboard.

