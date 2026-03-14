from py_compile import main

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import datetime as dt
import logging
import sqlite3

url = 'https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks'
table_attribs = ["Name", "MC_USD_Billion", "MC_GBP_Billion", "MC_EUR_Billion", "MC_INR_Billion"]
csv_path = './Largest_banks_data.csv'
table_name = 'Largest_banks'
db_name = 'Banks.db'
log_file = 'bank_data_log.txt'
import os
exchange_rates_csv = os.path.join(os.path.dirname(__file__), 'exchange_rate.csv')


# Code for ETL operations on Country-GDP data

# Importing the required libraries

def log_progress(message):
    timestamp_format = '%Y-%m-%d-%H:%M:%S' # Year-Monthname-Day-Hour-Minute-Second
    now = dt.datetime.now() 
    timestamp = now.strftime(timestamp_format)
    with open("bank_data_log.txt","a") as f:
        f.write(timestamp + ',' + message + '\n')
    

def extract(url, table_attribs):
    page = requests.get(url).text
    data = BeautifulSoup(page,'html.parser')
    
    tables = data.find_all('tbody')
    
    # First table has the market cap data with USD billion column
    df = pd.DataFrame(columns=table_attribs)
    rows = tables[0].find_all('tr')
    
    for row in rows:
        col = row.find_all('td')
        
        # First table has 3 columns: Rank, Name, MC_USD_Billion
        if len(col) >= 3:
            # Get the bank name directly from column 1
            name = col[1].get_text(strip=True)
            
            # Skip if name is empty or just whitespace
            if not name or name.isspace():
                continue
            
            # Get market cap value in USD
            mc_usd = col[2].get_text(strip=True)
            
            # Remove any trailing characters and commas
            mc_usd = mc_usd.replace(',', '')
            if mc_usd and mc_usd[-1] in 'BC':
                mc_usd = mc_usd[:-1]
            
            try:
                mc_usd_float = float(mc_usd)
                data_dict = {"Name": name,
                             "MC_USD_Billion": mc_usd_float,
                             "MC_GBP_Billion": mc_usd_float,
                             "MC_EUR_Billion": mc_usd_float,
                             "MC_INR_Billion": mc_usd_float}
                df1 = pd.DataFrame(data_dict, index=[0])
                df = pd.concat([df,df1], ignore_index=True)
            except (ValueError, IndexError):
                continue
    
    print(df)
    return df

def transform(df, exchange_rates_csv):
    exchange_rates = pd.read_csv(exchange_rates_csv)
    #convert to dictionary for easier access
    exchange_dict = exchange_rates.set_index('Currency')['Rate'].to_dict()
    gbp_rate = exchange_dict.get('GBP', 1)
    eur_rate = exchange_dict.get('EUR', 1)
    inr_rate = exchange_dict.get('INR', 1)
   
    df['MC_GBP_Billion'] = round(df['MC_USD_Billion'] * gbp_rate, 2)
    df['MC_EUR_Billion'] = round(df['MC_USD_Billion'] * eur_rate, 2)
    df['MC_INR_Billion'] = round(df['MC_USD_Billion'] * inr_rate, 2)
   
    return df



def load_to_csv(df, output_path):
   df.to_csv(output_path, index=False)

def load_to_db(df, sql_connection, table_name):
    df.to_sql(table_name, sql_connection, if_exists='replace', index=False)

def run_query(query_statement, sql_connection):
    print(query_statement)
    query_output = pd.read_sql_query(query_statement, sql_connection)
    print(query_output)

''' Here, you define the required entities and call the relevant
functions in the correct order to complete the project. Note that this
portion is not inside any function.'''


if __name__ == '__main__':
    log_progress('ETL Job Started')
    
    df = extract(url, table_attribs)
    log_progress('Data extraction complete')
     
    df = pd.read_csv(csv_path)
    df_transform = transform(df, exchange_rates_csv)
    log_progress('Data transformation complete')
    print(df_transform)
    
    
    
    
    logging.basicConfig(filename=log_file, level=logging.INFO, format='%(asctime)s:%(levelname)s:%(message)s')
    load_to_csv(df_transform, csv_path)
    log_progress('Data loaded to CSV')
    
    
    sql_connection = sqlite3.connect(db_name)
    load_to_db(df_transform, sql_connection, table_name)
    log_progress('Data loaded to database')
    
    
    # print contents of the database table
    print("\n--- All Bank Data ---")
    query_statement = f"SELECT * FROM {table_name}"
    run_query(query_statement, sql_connection)

    # print average market capitalization of all banks in billion GBP
    print("\n--- Average Market Cap (GBP) ---")
    query_statement = f"SELECT AVG(MC_GBP_Billion) AS Avg_MC_GBP_Billion FROM {table_name}"
    run_query(query_statement, sql_connection)

    # print only names of top 5 banks
    print("\n--- Top 5 Banks by USD Market Cap ---")
    query_statement = f"SELECT Name FROM {table_name} ORDER BY MC_USD_Billion DESC LIMIT 5"
    run_query(query_statement, sql_connection)
    
    log_progress('Queries executed successfully')
    
    
    
    log_progress('ETL Job Completed')
    
    print("df", df)
