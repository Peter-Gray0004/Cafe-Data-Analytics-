# load_to_redshift.py
# Week 2: Load normalised CSVs into AWS Redshift


import boto3
import json
import psycopg2 as psycopg
import pandas as pd
from createTables import table_sql
import logging

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)

def get_db_info(prefix="/c0ff33_and_a_byt3_redshift_settings"):
    #creates connenction to SSM
    ssm = boto3.client("ssm")

    #gets where the credentials are stored
    credentials = ssm.get_parameter(Name = "/c0ff33_and_a_byt3_redshift_settings")

    #stores the JSON thats within the parameter store
    raw_params = credentials['Parameter']['Value']

    #converts the JSON into a dictionary
    dict_db_params = json.loads(raw_params)
    return dict_db_params



def insert_into_db(df):
    db_conn_info = get_db_info()
    conn_string = f"dbname = {db_conn_info.get("database-name")} host={db_conn_info.get("host")} password={db_conn_info.get("password")} user={db_conn_info.get("user")} port={db_conn_info.get("port")}" 
    #create table
    if not createTables(conn_string):
        try:

            with psycopg.connect(conn_string) as conn:
                cursor = conn.cursor()

                cursor.execute(table_sql)

        except Exception as oopsie:
            LOGGER.error(f"Error - Failed to create table: {oopsie}")
    


    try:
        with psycopg.connect(conn_string) as conn:
            cursor = conn.cursor()
            LOGGER.info("Loading data into DB")
            for each in df.itertuples(index=False):

                #Inserts location data
                locID = each.locationGUID
                locName = each.branch
                cursor.execute('''INSERT INTO location (locationGUID, locationName)
                                VALUES(%s,%s);''',
                                (locID, locName))
            
                ordGUID = each.orderGUID
                ordTotal = each.order_total
                ordTime = each.timestamp
                payType = each.payment_method
                cursor.execute('''INSERT INTO orders (orderGUID, locationKey, orderTotal, orderTime, payMethod)
                                VALUES(%s,%s,%s,%s,%s);''',
                                (ordGUID, locID, ordTotal, ordTime, payType))
                
                prodGUID = each.productGUID
                prodName = each.product_name
                prodPrice = each.price

                cursor.execute('''INSERT INTO products (productGUID, locationKey, productName, productPrice)
                                VALUES(%s,%s,%s,%s);''',
                                (prodGUID, locID, prodName, prodPrice))
                

                cursor.execute('''INSERT INTO orderContent (orderGUID, orderProduct)
                                VALUES(%s,%s);''',
                                (ordGUID, prodGUID))
                
                LOGGER.info("Loading data into DB")
            cursor.close()
            conn.commit()
                    
    except Exception as e:
        LOGGER.error(f"Error - Failed to insert into DB: {e}")
        return False
        


def createTables(conn_string):
    try:

        with psycopg.connect(conn_string) as conn:

            cursor = conn.cursor()

            cursor.execute("""
                            SELECT EXISTS (
                                SELECT 1
                                FROM information_schema.tables
                                WHERE table_schema = 'public' 
                                AND table_name = 'products'
                           )""")
            exists = cursor.fetchone()[0]

            return exists

    except Exception as oopsie:
        LOGGER.error(f"Error - Failed to check database for table: {oopsie}")