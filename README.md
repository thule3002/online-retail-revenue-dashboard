<div align="center">

# 🛍️ Online Retail Revenue Dashboard

### ✨ Why is revenue flat, and where should a growing online retailer focus next?

![Power BI](https://img.shields.io/badge/Power_BI-F9E6AC?style=for-the-badge&logo=powerbi&logoColor=333333)
![DAX](https://img.shields.io/badge/DAX-FADADD?style=for-the-badge)
![Power Query](https://img.shields.io/badge/Power_Query-E8DDF5?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-B9D9EB?style=for-the-badge&logo=python&logoColor=243B53)
![pandas](https://img.shields.io/badge/pandas-E8DDF5?style=for-the-badge&logo=pandas&logoColor=150458)

**Personal project**

[📸 Dashboard](#-the-dashboard) · [💡 Findings](#-key-findings) · [🎯 Recommendations](#-recommendations) · [🧮 DAX measures](powerbi/measures.dax) · [📂 Data](data/) · [🌐 Case study](https://vuanhthule.com/project-retail-dashboard.html)

</div>

---

## 🌷 A little about this project

A UK-based online gift retailer sells home décor, party supplies and seasonal gifts to customers in about 40 countries, many of them small shops buying wholesale. Leadership sees revenue that **barely grew last year** and wants to know why, and where to focus next.

I played the role of the company's business analyst: I cleaned **two years of real transactions (about 1 million order lines)**, built a star-schema data model, wrote **49 DAX measures**, and designed a **five-page Power BI dashboard** that answers five business questions:

1. 📈 How is revenue trending, and how seasonal is it?
2. 🧸 Which products drive revenue?
3. 💗 Who are the best customers, and are they coming back?
4. 🌍 Which markets are growing or shrinking?
5. ↩️ How much revenue is lost to cancellations?

## ✨ Project at a glance (FY2011)

| 💰 Gross sales | 📈 vs last year | 🧾 Orders | 🛒 Avg order value | 👥 Customers | ↩️ Cancellation rate |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **$9.63M** | **+2.5%** | **18,957** (−4.0%) | **$508** (+6.8%) | **4,293** (+1.3%) | **3.1%** |

> The fiscal year runs **December to November**, so FY2011 is Dec 2010 – Nov 2011.

## 📸 The dashboard

| Page | What it answers |
|---|---|
| **1 · Executive Overview** | Five KPI cards with year-over-year change, monthly sales vs last year, sales by region |
| **2 · Trends & Seasonality** | Sales by fiscal month, peak-season share, weekday × hour heatmap, orders vs order value |
| **3 · Products** | Products sold and the 80/20 split, top 15 products, Pareto chart |
| **4 · Customers** | Retention, new customers, top-10% share, revenue at risk, RFM segments (share of customers vs share of sales) and a segment scorecard |
| **5 · Markets** | UK vs international growth, sales growth by region, country table with YoY change |

<div align="center">

![Executive overview](dashboard/01-overview.png)

</div>

<details>
<summary><b>See the other four pages</b></summary>

![Trends](dashboard/02-trends.png)
![Products](dashboard/03-products.png)
![Customers](dashboard/04-customers.png)
![Markets](dashboard/05-markets.png)

</details>

## 💡 Key findings

<div align="center">
<img src="assets/retail-monthly.svg" width="49%" alt="Monthly sales FY2010 vs FY2011">
<img src="assets/retail-pareto.svg" width="49%" alt="Pareto chart of product sales">
<img src="assets/retail-segments.svg" width="49%" alt="Customer segments">
<img src="assets/retail-markets.svg" width="49%" alt="Change in sales by country">
</div>

1. **Growth came from bigger orders, not more of them.** Sales grew only 2.5% (+$236K). Orders fell 4.0% and units fell 6.7%, but the average order grew 6.8% to $508. Each customer ordered less often: 4.11 orders, down from 4.29.
2. **The business is very seasonal.** September to November brings in **37% of annual sales**, and November alone 15%. The pattern was the same in both years.
3. **A small share of products carries the business.** **829 of 3,781 products (21.9%) bring in 80% of net sales**, and the top 1% (37 products) bring in 17%. Best seller: the Regency Cakestand 3 Tier ($159K), well ahead of the White Hanging Heart T-Light Holder and Party Bunting (about $97K each).
4. **Sales depend on a small group of customers.** The **top 10% of customers bring in 61% of registered-customer sales**. "Champions" are 30% of customers but **74% of sales**. Another **911 "At Risk" customers ($1.39M)** used to buy often but have gone quiet. Retention from last year is 64%.
5. **Growth is coming from outside the UK.** The UK is 85% of sales but grew just 1%. International sales grew **12%**, led by Australia (+$108K), France (+$51K) and Japan (+$32K). Asia-Pacific more than quadrupled ($47K → $194K) while Europe was flat (+1.4%). International orders are also larger ($822 vs $475 in the UK).
6. **Two "problems" turn out to be single accounts.** Ireland's 25% drop is really **one wholesale customer** cutting back by $70K (Ireland has only three customers). The rise in cancellations (2.6% → 3.1%) is mostly **one $77K bulk order** cancelled the same day. Without it, the rate fell to 2.3%.

## 🎯 Recommendations

| # | Recommendation | Why |
|:---:|---|---|
| 1 | **Launch a win-back campaign for "At Risk" customers** | 911 customers worth $1.39M. Recovering a quarter of it (~$350K) would beat all of last year's growth. |
| 2 | **Get customers ordering more often** | Reorder reminders and a loyalty tier. Bringing orders per customer back to 4.29 is worth roughly $370K a year (about 800 more orders at $467). |
| 3 | **Plan inventory and marketing for September to November** | 37% of sales land in three months. Stock the top 21% of products by August and start holiday campaigns early. |
| 4 | **Invest in international growth** | +12% growth and bigger orders. Prioritize France, Germany and Australia with localized shipping and a dedicated account manager. |
| 5 | **Start a key-account program** | The top 10% of customers bring in 61% of sales, and losing one Irish customer moved a whole country. Regular check-ins with top accounts reduce that risk. |
| 6 | **Flag unusually large orders before processing** | One mistaken $77K order drove most of the cancellation increase. A simple review threshold would catch these. |

## 🪄 How it works

```mermaid
erDiagram
    dim_date ||--o{ fact_orders : Date
    dim_date ||--o{ fact_product_month : Date
    dim_customer ||--o{ fact_orders : CustomerKey
    dim_country ||--o{ fact_orders : CountryKey
    dim_product ||--o{ fact_product_month : ProductKey
```

1. **Clean** ([`analysis/prepare_data.py`](analysis/prepare_data.py)): combine both years, drop 34K duplicate rows, remove postage, fees and manual adjustments, split sales from cancellations, and keep two full fiscal years.
2. **Model**: a star schema with two fact tables at different grains. `fact_orders` has one row per invoice (sales, orders, customers, countries). `fact_product_month` has one row per product per month (product analysis). Four dimensions: date (with fiscal year), product, customer (with RFM segment) and country (with region).
3. **Measure**: 49 DAX measures (38 analysis measures plus 11 formatted KPI labels), including time intelligence (`SAMEPERIODLASTYEAR`), customer retention (`INTERSECT` / `EXCEPT`), product ranking (`RANKX`), a Pareto running total, and top-10% customer share (`TOPN`).
4. **Visualize**: five report pages built in Power BI Service, each with a fiscal-year slicer, a custom blush theme, a weekday × hour heatmap with conditional formatting, and a plain-English "What the data says" panel.

## 📁 Explore the materials

| File | What it is |
|---|---|
| `dashboard/` | Screenshots of all five report pages (FY2011 selected) |
| `data/*.csv` | The six model tables (also combined in `online_retail_model.xlsx`) |
| `powerbi/measures.dax` | Every DAX measure, with comments |
| `powerbi/theme.json` | Custom report theme |
| `powerbi/BUILD_GUIDE.md` | Step-by-step build notes and a checklist of expected values |
| `analysis/prepare_data.py` | Python script that turns the raw data into the model |
| `assets/` | Analysis charts used in this README |

**Data source:** [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository (Chen, 2019), CC BY 4.0. Real transactions from a UK online retailer, December 2009 to December 2011.

## 🌱 Skills this project shows

- Turning a vague question ("why is revenue flat?") into specific, measurable business questions
- Data cleaning at scale: duplicates, cancellations, non-product lines, missing customer IDs
- Dimensional modeling: star schema, fact grain, a fiscal-year date table
- DAX: time intelligence, retention, ranking, Pareto and top-N analysis
- Dashboard design for executives: KPIs first, then drill into the "why"
- Checking surprising results before reporting them (the Ireland and cancellation stories)

## 🔍 Limitations

- 15% of sales come from guest checkouts with no customer ID, so customer metrics cover registered customers only.
- The data has revenue but no costs, so this is a **revenue** analysis, not a profit analysis.
- RFM segments are a snapshot as of the end of FY2011.
- Growth rates for small countries (Japan, Norway) look large because they start from a small base.

---

<div align="center">

**Built with curiosity, DAX, and a lot of cake stands. 💗**

*Personal project*

[Personal Finance Health Checker](https://github.com/thule3002/personal-finance-health-checker) · [Spokane Housing Market Analysis](https://github.com/thule3002/spokane-housing-market-analysis) · [Enigma 2.0 Portfolio](https://github.com/thule3002/enigma-portfolio-optimization) · [Costco WACC](https://github.com/thule3002/costco-wacc-analysis) · [Coffee Shop Customer Analysis](https://github.com/thule3002/coffee-shop-customer-analysis) · [Charles Book Club](https://github.com/thule3002/charles-book-club-classification) · [Back to my GitHub](https://github.com/thule3002)

</div>
