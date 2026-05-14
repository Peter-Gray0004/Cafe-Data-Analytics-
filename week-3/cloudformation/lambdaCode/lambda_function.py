import json
import logging
from extract_csv import extract_and_transform
LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)



def lambda_handler(event, context):
    LOGGER.info("Lambda triggered")
    



    bucket_name, file_path = bucketInfo(event)
    extract_and_transform(bucket= bucket_name, path= file_path)

    
    return {
        'statusCode': 200,
        'body': json.dumps('ETL Lambda ran successfully!')
    }


def bucketInfo(event):
    record = event['Records'][0]
    bucket = record['s3']['bucket']['name']
    key = record['s3']['object']['key']
    return bucket, key





  