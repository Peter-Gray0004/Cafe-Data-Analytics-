import psycopg2
import csv
import os
from datetime import datetime
from guid_generator import generate_unique_id

# Local Postgres connection string
conn_info = "host=localhost port=5432 user=user password=password dbname=cafeData"

def load_locations(csv_path):
    with psycopg2.connect(conn_info) as conn:
        with conn.cursor() as cur:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # skip header
                for row in reader:
                    location_id, location_name = row
                    cur.execute(
                        """
                        INSERT INTO location (locationGUID, locationName)
                        VALUES (%s, %s)
                        ON CONFLICT (locationGUID) DO NOTHING   
                        """,
                        (location_id, location_name)
                    )
        conn.commit()
    print("Locations loaded")

def load_orders(csv_path):
    with psycopg2.connect(conn_info) as conn:
        with conn.cursor() as cur:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)
                for row in reader:
                    orderGUID, timestamp_raw, order_total, payment_method = row
                    timestamp = datetime.strptime(timestamp_raw, "%d/%m/%Y %H:%M")

                    cur.execute(
                        "SELECT locationGUID FROM location LIMIT 1"
                    )
                    result = cur.fetchone()
                    locationKey = result[0] if result else 'XX0000'

                    cur.execute(
                        """
                        INSERT INTO orders (orderGUID, locationKey, orderTotal, orderTime, payMethod)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (orderGUID, locationKey, order_total, timestamp, payment_method)
                    )
        conn.commit()
    print("Orders loaded")

def load_basket(csv_path):
    with psycopg2.connect(conn_info) as conn:
        with conn.cursor() as cur:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)
                for row in reader:
                    orderGUID, product_name, price = row
                    cur.execute("SELECT locationKey FROM orders WHERE orderGUID = %s LIMIT 1", (orderGUID,))
                    result = cur.fetchone()
                    locationKey = result[0] if result else 'XX0000'

                    productGUID = generate_unique_id("product", product_name=product_name, branch_name=locationKey)

                    cur.execute("""
                        INSERT INTO products (productGUID, locationKey, productName, productPrice)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (productGUID) DO NOTHING
                    """, (productGUID, locationKey, product_name, price))

                    cur.execute("""
                        INSERT INTO orderContent (orderGUID, orderProduct)
                        VALUES (%s, %s)
                    """, (orderGUID, productGUID))
        conn.commit()
    print("Basket loaded (products + orderContent)")

if __name__ == '__main__':
    base = os.path.dirname(__file__)
    out_dir = os.path.join(base, 'output')

    load_locations(os.path.join(out_dir, 'location.csv'))
    load_orders(os.path.join(out_dir, 'transaction.csv'))
    load_basket(os.path.join(out_dir, 'basket.csv'))

    print("All data loaded into local Postgres")