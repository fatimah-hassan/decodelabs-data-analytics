import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import warnings
import re
warnings.filterwarnings('ignore')

change_log = []

def log(change_id, description, impact, status="Resolved"):
    change_log.append({"Change_ID": change_id, "Description": description, "Impact": impact, "Status": status})
    print(f"  [{change_id}] {description}  ->  {impact}")

random.seed(42)
np.random.seed(42)
n = 100

date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y', '%d-%b-%Y']
dates = []
for i in range(n):
    d = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 364))
    fmt = random.choice(date_formats)
    dates.append(None if random.random() < 0.05 else d.strftime(fmt))

data = {
    'Order_ID': list(range(1001, 1101)),
    'Customer_Name': [random.choice(['Alice Johnson','bob smith','CAROL WHITE','David  Brown','Eve Davis','Frank   Miller','Grace Lee','henry wilson','IVY MOORE','Jack Taylor']) for _ in range(n)],
    'Age': [random.choice([random.randint(18, 65), None]) for _ in range(n)],
    'Email': [random.choice(['alice@example.com','bob@gmail.com','carol@yahoo.com','invalid-email',None,'frank@example.com']) for _ in range(n)],
    'Purchase_Date': dates,
    'Amount': [round(random.uniform(10, 5000), 2) if random.random() > 0.1 else None for _ in range(n)],
    'Category': [random.choice(['Electronics','electronics','ELECTRONICS','Clothing','clothing','Food','FOOD','Books','books',None]) for _ in range(n)],
    'City': [random.choice(['Mumbai','MUMBAI','mumbai','Bengaluru','BLR','Bangalore','Delhi','DELHI','Chennai',None]) for _ in range(n)],
    'Status': [random.choice(['Completed','Pending','Cancelled','completed','PENDING',None]) for _ in range(n)],
    'Rating': [random.choice([random.randint(1,5), None, 0, 6]) for _ in range(n)],
}

df = pd.DataFrame(data)
for idx in random.sample(range(n), 5):
    df = pd.concat([df, df.iloc[[idx]]], ignore_index=True)

df.to_csv('raw_sales_data.csv', index=False)
original_rows = len(df)
print(f"Rows loaded: {original_rows}")
print(f"Missing values:\n{df.isnull().sum().to_string()}")

print("\nPHASE 1 - IMPUTATION")
age_missing = df['Age'].isnull().sum()
df['Age'] = df['Age'].fillna(df['Age'].median()).astype(int)
log("CR001", "Imputed Age using Median", f"Preserved {age_missing} records")

amt_missing = df['Amount'].isnull().sum()
df['Amount'] = df['Amount'].fillna(df['Amount'].median()).round(2)
log("CR002", "Imputed Amount using Median", f"Preserved {amt_missing} records")

cat_missing = df['Category'].isnull().sum()
df['Category'] = df['Category'].fillna(df['Category'].mode()[0])
log("CR003", "Imputed Category using Mode", f"Preserved {cat_missing} records")

city_missing = df['City'].isnull().sum()
df['City'] = df['City'].fillna(df['City'].mode()[0])
log("CR004", "Imputed City using Mode", f"Preserved {city_missing} records")

status_missing = df['Status'].isnull().sum()
df['Status'] = df['Status'].fillna(df['Status'].mode()[0])
log("CR005", "Imputed Status using Mode", f"Preserved {status_missing} records")

email_missing = df['Email'].isnull().sum()
df['Email'] = df['Email'].fillna('unknown@placeholder.com')
log("CR006", "Imputed Email with placeholder", f"Preserved {email_missing} records")

df.loc[~df['Rating'].isin([1,2,3,4,5]), 'Rating'] = np.nan
rating_missing = df['Rating'].isnull().sum()
df['Rating'] = df['Rating'].fillna(df['Rating'].median()).astype(int)
log("CR007", "Fixed invalid Ratings, imputed with Median", f"Cleaned {rating_missing} records")

date_missing = df['Purchase_Date'].isnull().sum()
df = df.dropna(subset=['Purchase_Date'])
log("CR008", "Dropped rows with missing Purchase_Date", f"Removed {date_missing} rows")

print("\nPHASE 2 - DUPLICATES")
before = len(df)
df = df.drop_duplicates()
removed = before - len(df)
log("CR009", "Removed duplicate rows", f"Eliminated {removed} duplicates")

print("\nPHASE 3 - STANDARDIZATION")
def parse_date(d):
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y', '%d-%b-%Y'):
        try:
            return datetime.strptime(str(d).strip(), fmt).strftime('%Y-%m-%d')
        except:
            pass
    return None

df['Purchase_Date'] = df['Purchase_Date'].apply(parse_date)
df = df.dropna(subset=['Purchase_Date'])
log("CR010", "Standardized dates to YYYY-MM-DD", "All dates ISO 8601")

df['Customer_Name'] = df['Customer_Name'].str.strip().str.title().str.replace(r'\s+', ' ', regex=True)
log("CR011", "Proper Case on Customer_Name", f"{len(df)} records fixed")

category_map = {'electronics':'Electronics','ELECTRONICS':'Electronics','clothing':'Clothing','CLOTHING':'Clothing','food':'Food','FOOD':'Food','books':'Books','BOOKS':'Books'}
df['Category'] = df['Category'].str.strip().replace(category_map)
log("CR012", "Standardized Category", "4 clean categories")

city_map = {'MUMBAI':'Mumbai','mumbai':'Mumbai','BLR':'Bengaluru','Bangalore':'Bengaluru','DELHI':'Delhi','delhi':'Delhi','CHENNAI':'Chennai','chennai':'Chennai'}
df['City'] = df['City'].str.strip().replace(city_map)
log("CR013", "Standardized City names", "All variants unified")

df['Status'] = df['Status'].str.strip().str.title()
log("CR014", "Standardized Status", "Title Case applied")

df['Amount'] = df['Amount'].round(2)
log("CR015", "2 decimal places on Amount", "Numeric precision set")

print("\nVERIFICATION")
dup_check = df.duplicated(subset=['Order_ID']).sum()
date_check = df['Purchase_Date'].apply(lambda x: bool(re.match(r'^\d{4}-\d{2}-\d{2}$', str(x)))).sum()
print(f"  Duplicate Order_IDs : {dup_check} (Target: 0)")
print(f"  Correct Date Format : {date_check}/{len(df)}")
print(f"  Nulls remaining     : {df.isnull().sum().sum()}")

df.to_csv('cleaned_sales_data.csv', index=False)
pd.DataFrame(change_log).to_csv('change_log.csv', index=False)

print(f"\nOriginal rows : {original_rows}")
print(f"Cleaned rows  : {len(df)}")
print("Files saved   : cleaned_sales_data.csv, change_log.csv")
print("PROJECT 1 COMPLETE!")