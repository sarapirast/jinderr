import boto3

TABLE_NAME = "Jobs"
REGION = "us-west-1"  #  region

dynamodb = boto3.client("dynamodb", region_name=REGION)

def main():
    existing = dynamodb.list_tables()["TableNames"]
    if TABLE_NAME in existing:
        print(f"Table {TABLE_NAME} already exists.")
        return

    resp = dynamodb.create_table(
        TableName=TABLE_NAME,
        AttributeDefinitions=[
            {"AttributeName": "job_id", "AttributeType": "S"},
        ],
        KeySchema=[
            {"AttributeName": "job_id", "KeyType": "HASH"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )

    print("Creating table...", resp["TableDescription"]["TableStatus"])

if __name__ == "__main__":
    main()
