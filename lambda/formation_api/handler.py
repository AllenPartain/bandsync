import json
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('bandsync-drill')

def decimal_to_float(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError

def lambda_handler(event, context):
    params = event.get('queryStringParameters') or {}
    show_id = params.get('showId', 'show-1')
    set_id  = params.get('setId',  'set-1')

    print(f"Formation request: show={show_id} set={set_id}")

    response = table.query(
        KeyConditionExpression=boto3.dynamodb.conditions.Key('showId').eq(show_id) &
                               boto3.dynamodb.conditions.Key('sk').begins_with(f'SET#{set_id}#PERFORMER#')
    )

    performers = []
    for item in response['Items']:
        performers.append({
            'id': item['performerId'],
            'x': item['x'],
            'y': item['y']
        })

    return {
        'statusCode': 200,
        'headers': {
            'Access-Control-Allow-Origin': '*',
            'Content-Type': 'application/json'
        },
        'body': json.dumps({
            'showId': show_id,
            'setId': set_id,
            'performers': performers
        }, default=decimal_to_float)
    }
