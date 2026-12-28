import json

import boto3
import pytest
from moto import mock_aws

import handler


def call(method):
    response = handler.handler({"requestContext": {"http": {"method": method}}}, None)
    return response["statusCode"], json.loads(response["body"])


@pytest.fixture(autouse=True)
def table(monkeypatch):
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
        monkeypatch.setenv(name, "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "ap-south-1")
    monkeypatch.setenv("TABLE_NAME", "visits-test")
    monkeypatch.setattr(handler, "_table", None)
    with mock_aws():
        boto3.client("dynamodb").create_table(
            TableName="visits-test",
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        yield


def test_starts_at_zero():
    assert call("GET") == (200, {"visits": 0})


def test_post_increments():
    assert call("POST") == (200, {"visits": 1})
    assert call("POST") == (200, {"visits": 2})


def test_get_does_not_increment():
    call("POST")
    call("GET")
    assert call("GET") == (200, {"visits": 1})


def test_other_methods_rejected():
    assert call("DELETE")[0] == 405
