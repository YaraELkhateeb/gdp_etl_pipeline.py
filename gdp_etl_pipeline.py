import requests 
from bs4 import BeautifulSoup
import pandas as pd
import sqlite3
import numpy as np 
import datetime
from io import StringIO  # جديد هنا
pd.set_option('display.max_columns', None)  # يعرض كل الأعمدة
pd.set_option('display.width', None)        # يوسع العرض حسب حجم البيانات
pd.set_option('display.max_colwidth', None) # يظهر النصوص الطويلة كاملة
# URL والـheaders
url = 'https://web.archive.org/web/20230902185326/https://en.wikipedia.org/wiki/List_of_countries_by_GDP_%28nominal%29'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/115.0 Safari/537.36"
}

# الأعمدة المطلوبة
table_attribs = [('Country/Territory','Country/Territory'), 
                 ('IMF[1][13]','Estimate'), 
                 ('IMF[1][13]','Year')]

csv_path="Countries_by_GDP.csv"

db_url='World_Economies.db'
table_name='Countries_by_GDP'

query_statement=f'Select * from {table_name} where "IMF[1][13]_Estimate">100'
conn=sqlite3.connect(db_url)
def extract(url, table_attribs):
    # جلب الصفحة
    response_df = requests.get(url, headers=headers)
    soup_df = BeautifulSoup(response_df.text, 'html.parser')
    
    # استخراج جميع الجداول
    table_soup = soup_df.find_all('table')
    
    # تحويل الجدول الثالث لـ DataFrame مع StringIO لتجنب التحذير
    gdp_df = pd.read_html(StringIO(str(table_soup[2])))[0]
    
    
    gdp_df.columns = ['_'.join(col).strip() for col in gdp_df.columns.values]
    
    # اختيار الأعمدة المطلوبة
    selected_columns = ['Country/Territory_Country/Territory', 
                        'IMF[1][13]_Estimate', 
                        'IMF[1][13]_Year']
    gdp_df_selected = gdp_df[selected_columns]
    
    return gdp_df_selected

def transform(df):
    df['IMF[1][13]_Estimate']=round(pd.to_numeric(df['IMF[1][13]_Estimate'],errors='coerce').fillna(0)/1000,2)
    df['IMF[1][13]_Year'] = df['IMF[1][13]_Year'].astype(str).str[-4:]
    df['IMF[1][13]_Year'] = pd.to_numeric(df['IMF[1][13]_Year'], errors='coerce').fillna(0).astype(int)
    return df


def load_to_csv(df, csv_path):
    df.to_csv(csv_path,index=False)

def load_to_db(df, sql_connection, table_name):
    df.to_sql(table_name,sql_connection, if_exists='replace', index=False)

def run_query(query_statement, sql_connection):
    response_query=pd.read_sql(query_statement,sql_connection)
    print(response_query)


def log_progress(message):
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open('etl_project_log.txt', 'a') as f:
        f.write(f'[{timestamp}] {message}\n')

log_progress("ETL process Started successfully")
log_progress("Extract process started successfully")
df = extract(url, table_attribs)
log_progress("Extract process completed successfully")

log_progress("Transform process started successfully")
df=transform(df)
log_progress("Transform process completed successfully")

log_progress("load process started successfully")
load_to_csv(df,csv_path)
load_to_db(df,conn,table_name)
log_progress("load process completed successfully")
run_query(query_statement,conn)


log_progress("ETL process completed successfully")
conn.close
