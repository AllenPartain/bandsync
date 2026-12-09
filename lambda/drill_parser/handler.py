import json
import boto3
import csv
import io
import os
from decimal import Decimal

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('bandsync-drill')

def lambda_handler(event, context):
    # Get the uploaded file info from the S3 event
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    
    print(f"Processing file: s3://{bucket}/{key}")
    
    # Download the file from S3
    response = s3.get_object(Bucket=bucket, Key=key)
    content = response['Body'].read().decode('utf-8')
    
    # Parse the key to get showId and setId
    # Expected key format: uploads/{showId}/{setId}/drill.csv
    parts = key.split('/')
    show_id = parts[1] if len(parts) > 1 else 'show-1'
    set_id  = parts[2] if len(parts) > 2 else 'set-1'
    
    # Parse CSV
    reader = csv.DictReader(io.StringIO(content))
    performers = []
    errors = []
    
    for row in reader:
        try:
            performer_id = row['id'].strip()
            x = Decimal(str(float(row['x'])))
            y = Decimal(str(float(row['y'])))
            performers.append({
                'performerId': performer_id,
                'x': x,
                'y': y
            })
        except Exception as e:
            errors.append({'row': row, 'error': str(e)})
    
    print(f"Parsed {len(performers)} performers, {len(errors)} errors")
    
    # Write each performer position to DynamoDB
    with table.batch_writer() as batch:
        for p in performers:
            batch.put_item(Item={
                'showId': show_id,
                'sk': f"SET#{set_id}#PERFORMER#{p['performerId']}",
                'performerId': p['performerId'],
                'x': p['x'],
                'y': p['y'],
                'setId': set_id,
                'status': 'pending'
            })
    
    # Write a set-level summary record
    table.put_item(Item={
        'showId': show_id,
        'sk': f"SET#{set_id}#METADATA",
        'setId': set_id,
        'performerCount': len(performers),
        'errorCount': len(errors),
        'status': 'pending',
        'sourceFile': key
    })
    
    print(f"Saved to DynamoDB. Show: {show_id}, Set: {set_id}")
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'show': show_id,
            'set': set_id,
            'performers': len(performers),
            'errors': len(errors)
        })
    }
