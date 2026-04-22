import json
from calculator import calculate_link_budget

def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        results = calculate_link_budget(**body)
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps(results)
        }
    except Exception as e:
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": str(e)})
        }