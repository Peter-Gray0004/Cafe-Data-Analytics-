import json
import logging

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)

def lambda_handler(event, context):
    print("hello team")
    LOGGER.info("Lambda triggered")

    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]
        LOGGER.info(f"File uploaded: s3://{bucket}/{key}")

    return {
        'statusCode': 200,
        'body': json.dumps('ETL Lambda ran successfully!')
    }
