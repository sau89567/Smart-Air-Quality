import json
import sqlite3
import paho.mqtt.client as mqtt
import boto3

BROKER = 'broker.hivemq.com'
TOPIC = 'fog/iot/data'

def send_alert_to_lambda(data):
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    response = lambda_client.invoke(
        FunctionName='StoreAlertToS3',
        InvocationType='RequestResponse',
        Payload=json.dumps(data)
    )
    result = json.loads(response['Payload'].read())
    print("Lambda response:", result)

conn = sqlite3.connect('edge_data.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS readings (
    timestamp REAL, sensor_id TEXT, PM2_5 REAL, CO2 REAL, NO2 REAL)''')

def on_message(client, userdata, msg):
    data = json.loads(msg.payload)
    print(f"Received: {data}")

    if data['PM2_5'] > 100 or data['CO2'] > 400 or data['NO2'] > 30:
        print("Anomaly detected! Sending to Lambda...")
        send_alert_to_lambda(data)
    else:
        c.execute("INSERT INTO readings VALUES (?, ?, ?, ?, ?)",
                  (data['timestamp'], data['sensor_id'], data['PM2_5'], data['CO2'], data['NO2']))
        conn.commit()

client = mqtt.Client()
client.on_message = on_message
client.connect(BROKER, 1883)
client.subscribe(TOPIC)
client.loop_forever()