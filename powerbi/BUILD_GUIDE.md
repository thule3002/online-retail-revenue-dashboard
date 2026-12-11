# 🛠️ Build guide: Online Retail Revenue Dashboard

Plan for about 4–6 hours across one or two sittings. All numbers in the checklist at the end come from the same data, so you can confirm every visual is right.

**Two ways to build it**

| | Power BI Desktop (recommended) | Power BI in the browser |
|---|---|---|
| Where | Any Windows PC: campus lab, or a Windows virtual machine on a Mac | app.powerbi.com, signed in with a school or work account |
| Load data | Get data → Text/CSV, load the six files in `data/` | Upload `data/online_retail_model.xlsx` (all six tables in one file) |
| Save | File → Save as `Online_Retail_Revenue_Dashboard.pbix` | Download the report as a `.pbix` if your license allows, otherwise export to PDF |

---

## Step 1 · Load the data

Load all six tables: `dim_date`, `dim_product`, `dim_customer`, `dim_country`, `fact_orders`, `fact_product_month`.

In **Power Query** (Transform data), check these column types, then Close & Apply:

| Table | Column | Type |
|---|---|---|
| dim_date | Date, MonthStart | Date |
| fact_orders | Date | Date |
| fact_orders | Revenue | Fixed decimal number |
| fact_orders | InvoiceNo, OrderType | Text |
| fact_product_month | Date | Date |
| fact_product_month | GrossSales, CancelledSales | Fixed decimal number |
| dim_product | StockCode | Text |
| all tables | every …Key column | Whole number |

## Step 2 · Build the data model

**Model view → drag to create these relationships** (all one-to-many, single direction):

| From (one side) | To (many side) |
|---|---|
| dim_date[Date] | fact_orders[Date] |
| dim_date[Date] | fact_product_month[Date] |
| dim_customer[CustomerKey] | fact_orders[CustomerKey] |
| dim_country[CountryKey] | fact_orders[CountryKey] |
| dim_product[ProductKey] | fact_product_month[ProductKey] |

Then:
1. Select `dim_date` → **Mark as date table** → Date column: `Date`.
2. Sort columns (select column → Column tools → Sort by column):
   - `dim_date[MonthName]` by `FiscalMonthNo` (so months run Dec → Nov)
   - `dim_date[Weekday]` by `WeekdayNo`
   - `dim_customer[Segment]` by `SegmentOrder`
3. Hide the key columns in report view (right-click → Hide in report view).

> **Why two fact tables?** `fact_orders` has one row per invoice, which is right for sales, orders, customers and countries. `fact_product_month` has one row per product per month, which keeps product analysis fast. Both share `dim_date`, so one fiscal-year slicer filters every page. This is a classic star schema, and a good thing to explain in an interview.

## Step 3 · Add the measures

1. Home → **Enter data** → name the table `_Measures` → Load.
2. Open `powerbi/measures.dax`. For each measure: select `_Measures` → **New measure** → paste one measure (name, `=`, and formula).
3. Delete the default `Column1` from `_Measures`.
4. Set formats (Measure tools):
   - Currency, 0 decimals: Gross Sales, Cancelled Sales, Net Sales, Gross Sales PY, Peak Season Sales, Registered Sales, Sales at Risk, Product Gross / Cancelled / Net Sales
   - Currency, 2 decimals: Avg Order Value, Avg Order Value PY
   - Percentage, 1 decimal: every `%`, `Rate` and `Share` measure
   - Whole number: Orders, Customers, Units, Retained / New Customers, Product Rank, Products for 80% of Sales

## Step 4 · Apply the theme

View → Themes → **Browse for themes** → `powerbi/theme.json`. This gives blush page backgrounds, white cards and the rose palette.

## Step 5 · Build the five pages

Canvas size: 16:9 (1280 × 720). Put the same **FiscalYear slicer** (tile style, single select, default FY2011) top-right on every page: build it once, then copy-paste and choose **Sync** when asked.

### Page 1 · Executive Overview
- **Title text box:** "Revenue Performance · FY2011" and a subtitle "Fiscal year runs December to November".
- **5 KPI cards** in a row (Card (new) visual, with the YoY measure as a reference label):
  - Gross Sales + Sales YoY %
  - Orders + Orders YoY %
  - Avg Order Value + AOV YoY %
  - Customers + Customers YoY %
  - Cancellation Rate + Cancellation Rate PY
- **Line chart:** X = dim_date[MonthName], Y = Gross Sales and Gross Sales PY. Title: "Monthly sales vs last year".
- **Clustered bar chart:** Y = dim_country[Region], X = Gross Sales, Tooltips = Sales YoY %.
- **Text box, "What the data says":** three short bullets from the Key findings in the README.

### Page 2 · Sales Trends and Seasonality
- **Clustered column chart:** X = MonthName, Y = Gross Sales, Legend = FiscalYear (clear the slicer for this visual: Format → Edit interactions → None).
- **Card:** Peak Season Share, labelled "Share of sales in Sep–Nov".
- **Matrix heatmap:** Rows = dim_date[Weekday], Columns = fact_orders[Hour], Values = Gross Sales → Cell elements → Background color → gradient (white → #A0585E).
- **Line chart:** X = MonthName, Y = Avg Order Value and Orders (secondary axis). Shows fewer but larger orders.

### Page 3 · Products
- **Cards:** Products Selling, Products for 80% of Sales, % of Products for 80% of Sales.
- **Bar chart, Top 15 products:** Y = dim_product[Product], X = Product Net Sales → Filters pane → Product → Filter type **Top N** = 15 by Product Net Sales.
- **Pareto chart:** Line and clustered column chart. X = dim_product[Product] sorted by Product Net Sales descending, Column = Product Net Sales, Line = Cumulative Share of Sales. Add a constant line at 80% on the secondary axis. Turn off X-axis labels (thousands of products).
- **Table:** Product, Product Net Sales, Product Units, Product Cancellation Rate, Product Rank. Conditional formatting: data bars on Net Sales, red font when Cancellation Rate > 5%.

### Page 4 · Customers
- **Cards:** Customers, Retention Rate, New Customers, Top 10% Customer Share, Sales at Risk.
- **Clustered bar chart:** Y = dim_customer[Segment], X = Share of Customers and Share of Registered Sales. This is the key visual: Champions are 30% of customers but 74% of sales.
- **Table:** Segment, Customers, Registered Sales, Orders per Customer.
- **Filter for the page:** dim_customer[Segment] is not "Guest (no ID)".
- **Text box** explaining the segments: R = how recently they bought, F = how often, M = how much (each scored 1–4).

### Page 5 · Markets
- **Filled map or map:** Location = dim_country[Country], Bubble size = Gross Sales. If maps are disabled in your tenant, use a bar chart instead.
- **Cards:** International share (Gross Sales filtered to Market = International ÷ total), Sales YoY % for International.
- **Table:** Country, Gross Sales, Gross Sales PY, Sales YoY %, Customers. Exclude United Kingdom with a visual filter, sort by Gross Sales, conditional formatting on Sales YoY % (rose = decline, slate blue = growth).
- **Clustered bar:** dim_country[Market] by Sales YoY %. UK +1% vs international +12%.

## Step 6 · Polish
- Rename every visual title in plain language ("Monthly sales vs last year", not "Gross Sales and Gross Sales PY by MonthName").
- Add **page navigation buttons** (Insert → Buttons → Navigator → Page navigator) along the left or top.
- Add one **drill-through page** (optional): Country detail, drill-through field dim_country[Country].
- Check tooltips and turn off unused visual headers.

## Step 7 · Export for GitHub
1. Save `Online_Retail_Revenue_Dashboard.pbix`.
2. File → Export → **PDF** → `Online_Retail_Revenue_Dashboard.pdf`.
3. Take a full-page screenshot of each page (FY2011 selected): `01-overview.png`, `02-trends.png`, `03-products.png`, `04-customers.png`, `05-markets.png`.

The finished screenshots are in the `dashboard/` folder.

---

## ✅ Checklist: what your visuals should show (FiscalYear = FY2011)

| Measure | Expected |
|---|---|
| Gross Sales | $9,632,333 |
| Gross Sales PY | $9,395,886 |
| Sales YoY % | +2.5% |
| Orders | 18,957 (YoY −4.0%) |
| Avg Order Value | $508.11 (YoY +6.8%) |
| Units Sold | 5,248,634 (YoY −6.7%) |
| Customers | 4,293 (YoY +1.3%) |
| Orders per Customer | 4.11 (FY2010: 4.29) |
| Cancelled Sales | $301,810 |
| Cancellation Rate | 3.1% (FY2010: 2.6%) |
| Net Sales | $9,330,523 |
| Peak Season Share | 37.2% (FY2010: 36.1%) |
| Retained Customers | 2,708 |
| Retention Rate | 63.9% |
| New Customers | 1,585 |
| Top 10% Customer Share | 60.5% |
| Sales at Risk | $1,389,518 |
| Products Selling | 3,781 (FY2010: 4,037) |
| Products for 80% of Sales | 829 (21.9% of products; FY2010: 917) |
| #1 product | Regency Cakestand 3 Tier (22423), $158,569 net |
| Champions | 30.2% of customers, 74.1% of registered sales |
| Domestic (UK) Sales YoY % | +1.0% |
| International Sales YoY % | +12.1% |

If a number is off, the usual causes are: a relationship missing, `dim_date` not marked as a date table (breaks the PY measures), or Revenue loaded as text.
