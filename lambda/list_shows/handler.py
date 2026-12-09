import json
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('bandsync-drill')

def lambda_handler(event, context):
    # Scan for all METADATA records to find shows and sets
    response = table.scan(
        FilterExpression=boto3.dynamodb.conditions.Attr('sk').contains('#METADATA')
    )
    
    shows = {}
    for item in response['Items']:
        show_id = item['showId']
        set_id  = item['setId']
        if show_id not in shows:
            shows[show_id] = []
        shows[show_id].append(set_id)
    
    # Sort sets within each show
    for show_id in shows:
        shows[show_id].sort()
    
    result = [{'showId': k, 'sets': v} for k, v in sorted(shows.items())]
    
    return {
        'statusCode': 200,
        'headers': {'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json'},
        'body': json.dumps({'shows': result})
    }
