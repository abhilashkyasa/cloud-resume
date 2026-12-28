"""Visitor counter behind CloudFront /api/visits.

POST adds one visit and returns the new total. GET only reads the total.
"""
import json
import os

import boto3

COUNTER_KEY = {"id": "site"}
_table = None


def _get_table():
    # Created on first use, then reused while the Lambda environment is warm.
    global _table
    if _table is None:
        _table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
    return _table


def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json", "cache-control": "no-store"},
        "body": json.dumps(body),
    }


def handler(event, context):
    method = event["requestContext"]["http"]["method"]

    if method == "POST":
        # ADD is atomic, so simultaneous visitors never overwrite each other.
        result = _get_table().update_item(
            Key=COUNTER_KEY,
            UpdateExpression="ADD visits :one",
            ExpressionAttributeValues={":one": 1},
            ReturnValues="UPDATED_NEW",
        )
        return _response(200, {"visits": int(result["Attributes"]["visits"])})

    if method == "GET":
        item = _get_table().get_item(Key=COUNTER_KEY).get("Item", {})
        return _response(200, {"visits": int(item.get("visits", 0))})

    return _response(405, {"error": "Use GET or POST"})
