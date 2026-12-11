"""Prepare the Power BI data model from the public UCI Online Retail II dataset.

Usage:  python prepare_data.py online_retail_II.xlsx ../data
Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii  (CC BY 4.0)

Cleaning steps
  1. Combine both sheets (Dec 2009 - Dec 2011) and drop exact duplicate rows.
  2. Standardize stock codes to upper case (170 products appeared under both cases).
  3. Remove non-product lines: postage, fees, manual adjustments, samples, gift vouchers.
  4. Remove lines with a zero or negative price.
  5. Split invoices into sales (positive quantity) and cancellations (invoice number starts with C).
  6. Keep two full fiscal years, December 2009 to November 2011.
"""
import sys, pathlib, numpy as np, pandas as pd
RAW = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)

raw = pd.concat(pd.read_excel(RAW, sheet_name=None, dtype={'Invoice': str, 'StockCode': str}).values(), ignore_index=True)
raw.columns = ['invoice', 'stock', 'desc', 'qty', 'dt', 'price', 'cust', 'country']
raw = raw.drop_duplicates()
raw['stock'] = raw.stock.str.strip().str.upper()   # 85123a and 85123A are the same product
raw['cancel'] = raw.invoice.str.startswith('C')
NON_PRODUCT = r'^(POST|DOT|M|C2|D|S|B|CRUK|PADS|BANK CHARGES|AMAZONFEE|ADJUST\d*|TEST\d*|GIFT_.*|DCGS.*)$'
p = raw[~raw.stock.str.upper().str.match(NON_PRODUCT) & (raw.price > 0)].copy()
p['rev'] = p.qty * p.price
sales = p[~p.cancel & (p.qty > 0)]
canc = p[p.cancel]
df = pd.concat([sales.assign(OrderType='Sale'), canc.assign(OrderType='Cancellation')], ignore_index=True)
df = df.rename(columns={'dt':'ts'})
df = df[(df.ts >= '2009-12-01') & (df.ts < '2011-12-01')].copy()   # two full fiscal years, Dec-Nov
df['Date'] = df.ts.dt.normalize()

# ---- dim_product (one label per code: most common description)
prod = (df[df.OrderType=='Sale'].groupby('stock').desc
          .agg(lambda x: x.dropna().str.strip().mode().iat[0] if x.notna().any() else 'UNKNOWN'))
prod = prod.reindex(df.stock.unique()).fillna('UNKNOWN')
dim_product = pd.DataFrame({'StockCode': prod.index, 'Description': prod.str.title().values})
dim_product['Product'] = dim_product.Description + ' (' + dim_product.StockCode + ')'
dim_product = dim_product.sort_values('StockCode').reset_index(drop=True)
dim_product.insert(0, 'ProductKey', range(1, len(dim_product)+1))
pkey = dict(zip(dim_product.StockCode, dim_product.ProductKey))

# ---- dim_country with region
REGION = {'United Kingdom':'United Kingdom','EIRE':'Europe','Channel Islands':'Europe','Netherlands':'Europe','Germany':'Europe',
 'France':'Europe','Spain':'Europe','Switzerland':'Europe','Sweden':'Europe','Belgium':'Europe','Norway':'Europe','Portugal':'Europe',
 'Denmark':'Europe','Finland':'Europe','Italy':'Europe','Austria':'Europe','Poland':'Europe','Cyprus':'Europe','Greece':'Europe',
 'Iceland':'Europe','Malta':'Europe','Lithuania':'Europe','Czech Republic':'Europe','European Community':'Europe',
 'Australia':'Asia-Pacific','Japan':'Asia-Pacific','Singapore':'Asia-Pacific','Hong Kong':'Asia-Pacific','Korea':'Asia-Pacific','Thailand':'Asia-Pacific',
 'USA':'Americas','Canada':'Americas','Brazil':'Americas','West Indies':'Americas',
 'Israel':'Middle East & Africa','Bahrain':'Middle East & Africa','United Arab Emirates':'Middle East & Africa','Saudi Arabia':'Middle East & Africa',
 'Bermuda':'Americas','Lebanon':'Middle East & Africa','RSA':'Middle East & Africa','Nigeria':'Middle East & Africa'}
countries = sorted(df.country.unique())
dim_country = pd.DataFrame({'Country': countries})
dim_country['Region'] = dim_country.Country.map(REGION).fillna('Other / Unspecified')
dim_country['Market'] = np.where(dim_country.Country=='United Kingdom', 'Domestic (UK)', 'International')
dim_country.insert(0, 'CountryKey', range(1, len(dim_country)+1))
ckey = dict(zip(dim_country.Country, dim_country.CountryKey))

# ---- fact_orders: one row per invoice
df['CustomerKey'] = df.cust.fillna(0).astype(int)
fo = (df.groupby(['invoice','OrderType']).agg(OrderTime=('ts','min'), Date=('Date','min'), CustomerKey=('CustomerKey','first'),
        Country=('country','first'), Revenue=('rev','sum'), Units=('qty','sum'), Lines=('stock','size')).reset_index())
fo['CountryKey'] = fo.Country.map(ckey); fo['Hour'] = fo.OrderTime.dt.hour
fact_orders = fo.rename(columns={'invoice':'InvoiceNo'})[['InvoiceNo','Date','Hour','CustomerKey','CountryKey','OrderType','Revenue','Units','Lines']]
fact_orders['Revenue'] = fact_orders.Revenue.round(2)
fact_orders = fact_orders.sort_values(['Date','InvoiceNo']).reset_index(drop=True)

# ---- fact_product_month: product x month grain
df['MonthStart'] = df.ts.dt.to_period('M').dt.to_timestamp()
pm = df.groupby(['MonthStart','stock']).apply(lambda t: pd.Series({
        'GrossSales': t.loc[t.OrderType=='Sale','rev'].sum(), 'CancelledSales': -t.loc[t.OrderType=='Cancellation','rev'].sum(),
        'UnitsSold': t.loc[t.OrderType=='Sale','qty'].sum(), 'Orders': t.loc[t.OrderType=='Sale','invoice'].nunique()}), include_groups=False).reset_index()
pm['ProductKey'] = pm.stock.map(pkey)
fact_product_month = pm.rename(columns={'MonthStart':'Date'})[['Date','ProductKey','GrossSales','CancelledSales','UnitsSold','Orders']]
for c in ['GrossSales','CancelledSales']: fact_product_month[c] = fact_product_month[c].round(2)
fact_product_month[['UnitsSold','Orders']] = fact_product_month[['UnitsSold','Orders']].astype(int)

# ---- dim_customer with RFM segment for the latest fiscal year (FY2011)
s = df[(df.OrderType=='Sale') & (df.CustomerKey>0)]
s11 = s[s.ts >= '2010-12-01']
cr = s11.groupby('CustomerKey').agg(LastOrder=('Date','max'), Orders=('invoice','nunique'), Sales=('rev','sum'))
first = s.groupby('CustomerKey').Date.min()
cr['RecencyDays'] = (pd.Timestamp('2011-12-01') - cr.LastOrder).dt.days
cr['R'] = pd.qcut(cr.RecencyDays, 4, labels=[4,3,2,1]).astype(int)
cr['F'] = pd.qcut(cr.Orders.rank(method='first'), 4, labels=[1,2,3,4]).astype(int)
cr['M'] = pd.qcut(cr.Sales, 4, labels=[1,2,3,4]).astype(int)
def seg(r):
    if r.R>=3 and r.F>=3 and r.M>=3: return 'Champions'
    if r.R>=3 and r.F>=2: return 'Loyal'
    if r.R>=3: return 'New / Promising'
    if r.F>=3 or r.M>=3: return 'At Risk'
    return 'Lost / Hibernating'
cr['Segment'] = cr.apply(seg, axis=1)
allc = pd.DataFrame(index=sorted(df.loc[df.CustomerKey>0,'CustomerKey'].unique()))
dim_customer = allc.join(cr[['Segment','R','F','M','RecencyDays']]).join(first.rename('FirstPurchase'))
dim_customer['Segment'] = dim_customer.Segment.fillna('No FY2011 purchase')
home = df[df.CustomerKey>0].groupby('CustomerKey').country.agg(lambda x: x.mode().iat[0])
dim_customer['HomeCountry'] = home
dim_customer = dim_customer.rename_axis('CustomerKey').reset_index()
dim_customer = pd.concat([pd.DataFrame([{'CustomerKey':0,'Segment':'Guest (no ID)','HomeCountry':'Unknown'}]), dim_customer], ignore_index=True)
for c in ['R','F','M','RecencyDays']: dim_customer[c] = dim_customer[c].astype('Int64')
dim_customer['SegmentOrder'] = dim_customer.Segment.map({'Champions':1,'Loyal':2,'New / Promising':3,'At Risk':4,'Lost / Hibernating':5,'No FY2011 purchase':6,'Guest (no ID)':7})

# ---- dim_date (fiscal year runs December to November)
d = pd.DataFrame({'Date': pd.date_range('2009-12-01','2011-11-30')})
d['FiscalYear'] = 'FY' + np.where(d.Date.dt.month==12, d.Date.dt.year+1, d.Date.dt.year).astype(str)
d['FiscalMonthNo'] = (d.Date.dt.month % 12) + 1
d['MonthName'] = d.Date.dt.strftime('%b'); d['MonthStart'] = d.Date.dt.to_period('M').dt.to_timestamp()
d['YearMonth'] = d.Date.dt.strftime('%Y-%m')
d['FiscalQuarter'] = 'Q' + ((d.FiscalMonthNo-1)//3+1).astype(str)
d['Weekday'] = d.Date.dt.strftime('%a'); d['WeekdayNo'] = d.Date.dt.weekday + 1
d['Season'] = np.where(d.Date.dt.month.isin([9,10,11]), 'Peak (Sep-Nov)', 'Rest of year')
dim_date = d

tables = {'dim_date':dim_date,'dim_product':dim_product,'dim_customer':dim_customer,'dim_country':dim_country,
          'fact_orders':fact_orders,'fact_product_month':fact_product_month}
for n,t in tables.items():
    t.to_csv(OUT/f'{n}.csv', index=False, date_format='%Y-%m-%d')
    print(f'{n:20s} {len(t):>7,} rows  {(OUT/f"{n}.csv").stat().st_size/1e6:5.2f} MB')
with pd.ExcelWriter(OUT/'online_retail_model.xlsx', engine='openpyxl') as xw:
    for n,t in tables.items(): t.to_excel(xw, sheet_name=n, index=False)
print('xlsx', round((OUT/'online_retail_model.xlsx').stat().st_size/1e6,2),'MB')
