import pandas as pd
import os
import logging
from typing import Optional
from guid_generator import generate_order_guid, generate_location_id

# Setup logging
logging.basicConfig(
    filename='etl_errors.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def extract_and_transform(file_path: str) -> Optional[pd.DataFrame]:
    try:
        # Read without headers and assign by position
        df = pd.read_csv(file_path, header=None)
        df.columns = ['timestamp', 'branch', 'customer_name', 'products', 'order_total', 'payment_method', 'card_number']

        # Drop PII
        df = df.drop(['customer_name', 'card_number'], axis=1, errors='ignore')

        # Split and explode products column
        df['products'] = df['products'].str.split(',')
        df = df.explode('products')

        # Normalise product name and price
        df['products'] = df['products'].astype(str).str.strip()
        df['product_name'] = df['products'].str.split('-').str[0].str.strip()
        df['price'] = df['products'].str.split('-').str[-1].str.strip().astype(float)

        # Generate IDs
        df['orderGUID'] = [generate_order_guid() for _ in range(len(df))]
        df['locationID'] = df['branch'].apply(generate_location_id)

        return df
    except Exception as e:
        logging.error(f"Failed to process {os.path.basename(file_path)}: {str(e)}", exc_info=True)
        return None

def process_all(csv_dir: str):
    csvs = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]
    all_rows = []
    for f in csvs:
        path = os.path.join(csv_dir, f)
        print(f"Processing {f}...")
        d = extract_and_transform(path)
        if d is not None:
            all_rows.append(d)
            print("Success")
        else:
            print("Fail (see etl_errors.log)")

    if not all_rows:
        print("Nothing processed")
        return

    full = pd.concat(all_rows)

    # Normalise tables
    transactions = full[['orderGUID', 'timestamp', 'order_total', 'payment_method']].drop_duplicates()
    basket = full[['orderGUID', 'product_name', 'price']]
    locations = full[['locationID', 'branch']].drop_duplicates()

    out = os.path.join(csv_dir, '..', 'output')
    os.makedirs(out, exist_ok=True)
    transactions.to_csv(os.path.join(out, 'transaction.csv'), index=False)
    basket.to_csv(os.path.join(out, 'basket.csv'), index=False)
    locations.to_csv(os.path.join(out, 'location.csv'), index=False)
    print('Outputs written to output folder')

if __name__ == '__main__':
    base_dir = os.path.dirname(__file__)
    csv_folder = os.path.join(base_dir, 'CSV')
    process_all(csv_folder)
