# Generate GUIDs

import uuid
import random
import string
import psycopg2

conn_info = "host=localhost port=5432 user=user password=password dbname=cafeData"


def generate_order_guid():
    # Generates an 8-character random string for orders (GUID).
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def generate_product_uid(product_name, branch_name):
    # Generate Product UID: first char of product + first char of branch + 4-digit number.
    #  Example: Coffee (C) + London (L) = CL1234
    
    first_char_product = product_name[0].upper()
    first_char_branch = branch_name[0].upper()
    random_number = random.randint(1000, 9999)
    return f"{first_char_product}{first_char_branch}{random_number}"

def generate_location_id(location_name):
    # Generate Location ID: first two chars of location + 4-digit number.
    # Example: London = LO1234
    
    first_two_chars = location_name[:2].upper()
    random_number = random.randint(1000, 9999)
    return f"{first_two_chars}{random_number}"

def generate_unique_id(id_type, product_name=None, branch_name=None):
    # Generate a Unique ID for orders, products and locations.

    while True:
        unique_id = generate_candidate(id_desc = id_type, prod_name = product_name, location_name = branch_name)
        if check_guid(guid = unique_id, id_type = id_type) == True:
            break

    return unique_id



def generate_candidate(id_desc, prod_name, location_name):
    if id_desc == "order":
        return generate_order_guid()
    elif id_desc == "product":
        return generate_product_uid(prod_name, location_name)
    elif id_desc == "location":
        return generate_location_id(location_name)
    else:
        raise ValueError("Invalid id_type")

def check_guid(guid, id_type):
  
    if id_type == "order":
        return compare_guid(uid = guid, table= "orders", column = "orderGUID")
    elif id_type == "product":
        return compare_guid(uid = guid, table= "products", column = "productGUID")
    elif id_type == "location":
        return compare_guid(uid = guid, table= "location", column = "locationGUID")





def compare_guid(uid, table, column):
    try:
        with psycopg2.connect(conn_info) as conn:

            cursor = conn.cursor()

            
            query = f"SELECT 1 FROM {table} WHERE {column} = %s LIMIT 1"
            cursor.execute(query, (uid,))
            if cursor.fetchone() is None:
                return True
            else:
                print ("There was a duplicate ID, regenerating")
                return False
    except Exception as whoops:
        print(whoops)
        return True


# Example usage

if __name__ == "__main__":
    # Generate Order GUIDs
    order_guid = generate_unique_id(id_type = "order", product_name="Latte", branch_name="Manchester")
    print("Order GUID:", order_guid)

    # Generate Product UIDs
    product_uid = generate_unique_id(id_type = "product", product_name="Latte", branch_name="Manchester")
    print("Product UID:", product_uid)

    # Generate Location IDs
    location_id = generate_unique_id(id_type = "location", product_name="Latte", branch_name="Manchester")
    print("Location ID:", location_id)