import json
import boto3
import os

s3 = boto3.client('s3')
BUCKET = 'bandsync-uploads-111007547732'

def lambda_handler(event, context):
    params = event.get('queryStringParameters') or {}
    show_id = params.get('showId', 'show-1')
    set_id  = params.get('setId',  'set-1')

    key = f"uploads/{show_id}/{set_id}/drill.csv"

    url = s3.generate_presigned_url(
        'put_object',
        Params={'Bucket': BUCKET, 'Key': key, 'ContentType': 'text/csv'},
        ExpiresIn=300
    )

    return {
        'statusCode': 200,
        'headers': {'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json'},
        'body': json.dumps({'uploadUrl': url, 'key': key})
    }
