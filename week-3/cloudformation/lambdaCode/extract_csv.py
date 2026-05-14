import numpy
import pandas as pd
import os
import logging
from typing import Optional
from guid_generator import generate_unique_id
import io
import boto3 as boto
from load_to_redshift import insert_into_db
import datetime

# Setup logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def extract_and_transform(bucket, path) -> Optional[pd.DataFrame]:
    try:
        # Read without headers and assign by position

        try:
            #Gets bucket and reads the CSV
            s3 = boto.client("s3")
            csv_return = s3.get_object(Bucket = bucket, Key = path)
            csv_text = csv_return["Body"].read().decode("utf-8")


            logger.info("Reading CSV")

            df = pd.read_csv(io.StringIO(csv_text), header=None)
            logger.info("Reading finished")

        except Exception as whoops:
            logger.error(f"Failed to get bucket or object: {whoops}")
            return None
        
        try:
            df.columns = ['timestamp', 'branch', 'customer_name', 'products', 'order_total', 'payment_method', 'card_number']
        
        except Exception as whoops:
            logger.error(f"Failed to add headers {whoops}")

        # Drop PII
        df = df.drop(['customer_name', 'card_number'], axis=1, errors='ignore')


        # Generate IDs
        df['orderGUID'] = [generate_unique_id(id_type="order") for _ in range(len(df))]

        df['locationGUID'] = df.apply(
            lambda row: generate_unique_id(
                id_type="location",
                branch_name=row['branch']
            ), axis=1
        )

        df['productGUID'] = df.apply(
            lambda row: generate_unique_id(
                id_type="product",
                product_name=row['products'],
                branch_name=row['branch']
            ), axis=1
        )


        # Split and explode products column
        df['products'] = df['products'].str.split(',')
        df = df.explode('products')

        # Normalise product name and price
        df['products'] = df['products'].astype(str).str.strip()
        df['product_name'] = df['products'].str.split('-').str[0].str.strip() 
        df['price'] = df['products'].str.split('-').str[-1].str.strip().astype(float)
        try:
            df['timestamp'] = pd.to_datetime(df['timestamp'], format='%d/%m/%Y %H:%M')
        except Exception as nooo:
            logger.error(f"Error - Failed to convert to date time: {nooo}")


        insert_into_db(df)

    except Exception as e:
        logger.error(f"Failed to process {e}")
        return None



