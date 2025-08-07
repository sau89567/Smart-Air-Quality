import json
import sqlite3
import boto3
import time

lambda_client = boto3.client('lambda', region_name='us-east-1')

conn = sqlite3.connect('edge_data.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS readings (
    timestamp REAL, sensor_id TEXT, PM2_5 REAL, CO2 REAL, NO2 REAL)''')
    
def send_alert_to_lambda(data):
    response = lambda_client.invoke(
        FunctionName='StoreAlertToS3',
        InvocationType='RequestResponse',
        Payload=json.dumps(data)
    )
    result = json.loads(response['Payload'].read())
    print("Lambda response:", result)

def handle_sensor_data(data):
    start = time.time()
    print(f"Received: {data}")

    if data['PM2_5'] > 100 or data['CO2'] > 400 or data['NO2'] > 30:
        print("Anomaly detected! Sending to Lambda...")
        cloud_start = time.time()
        send_alert_to_lambda(data)
        cloud_end = time.time()
        print(f"Cloud latency: {cloud_end - cloud_start:.3f} seconds")
    else:
        c.execute("INSERT INTO readings VALUES (?, ?, ?, ?, ?)",
                  (data['timestamp'], data['sensor_id'], data['PM2_5'], data['CO2'], data['NO2']))
        conn.commit()

    end = time.time()
    print(f"Edge processing time: {end - start:.3f} seconds")

