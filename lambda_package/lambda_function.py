import os
import sys
import json
import boto3
import logging
import requests

from typing import Any
from datetime import datetime, timezone

from services.job_fetcher.job_fetcher import fetch_jsearch, fetch_usajobs, fetch_grants


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FASTAPI_URL = os.environ.get("FASTAPI_URL")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# needa be updated later on based on the actual names on aws
BUCKET = os.environ.get("S3_BUCKET_NAME")
PREFIX = os.environ.get("S3_KEY_PREFIX", "raw_data/")


def upload_json(s3, key, data):
    s3.put_object(Bucket=BUCKET, Key=key, Body=json.dumps(data), ContentType="application/json")
    logger.info(f"Uploaded s3://{BUCKET}/{key}")


def handler(event, context):
    if not BUCKET:
        raise RuntimeError("S3_BUCKET_NAME env var is required")

    status = "success"

    s3 = boto3.client("s3")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    jsearch_data: dict[str, Any] = {}
    usajobs_data: dict[str, Any] = {}
    grants_data: dict[str, Any] = {}

    jsearch_key: str = ""
    usajobs_key: str = ""
    grants_key: str = ""

    # loading raw data from job_fetcher2
    try:
        logger.info("Fetching JSearch jobs...")
        jsearch_data = fetch_jsearch()
    except Exception as e:
        logger.error(f"Failed to fetch JSearch jobs: {e}")
        status = "failed"

    try:
        logger.info("Fetching USAJOBS jobs...")
        usajobs_data = fetch_usajobs()
    except Exception as e:
        logger.error(f"Failed to fetch USAJOBS jobs: {e}")
        status = "failed"

    try:
        logger.info("Fetching Grants jobs...")
        grants_data = fetch_grants()
    except Exception as e:
        logger.error(f"Failed to fetch Grants jobs: {e}")
        status = "failed"


    # initialize keys
    if jsearch_data:
        jsearch_key = f"{PREFIX}jsearch_{timestamp}.json"
    else:
        logger.warning("No JSearch data found")

    if usajobs_data:
        usajobs_key = f"{PREFIX}usajobs_{timestamp}.json"
    else:
        logger.warning("No USAJOBS data found")

    if grants_data:
        grants_key = f"{PREFIX}grants_{timestamp}.json"
    else:
        logger.warning("No Grants data found")


    # uploading to bucket
    if jsearch_data and jsearch_key:
        upload_json(s3, jsearch_key, jsearch_data)

    if usajobs_data and usajobs_key:
        upload_json(s3, usajobs_key, usajobs_data)

    if grants_data and grants_key:
        upload_json(s3, grants_key, grants_data)

    logger.info("All the job.json uploaded to S3")

    # check if url valid
    if FASTAPI_URL:
        try:
            requests.post(f"{FASTAPI_URL}/reload", timeout=10)
        except requests.RequestException as e:
            logger.error(f"Failed to call /reload: {e}")
            status = "failed"

    return {
        "status": status
    }


if __name__ == "__main__":
    if not BUCKET:
        logger.error("Set S3_BUCKET_NAME environment variable")
        sys.exit(1)
    logger.info(json.dumps(handler({}, None), indent=2))
