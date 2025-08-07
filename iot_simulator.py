import time
import json
import random
import edge_node 

def generate_data():
    return {
        'timestamp': time.time(),
        'sensor_id': f'sensor_{random.randint(1, 5)}',
        'PM2_5': round(random.uniform(10, 150), 2),
        'CO2': round(random.uniform(400, 1000), 2),
        'NO2': round(random.uniform(10, 80), 2)
    }

while True:
    data = generate_data()
    print("Simulating:", data)
    edge_node.handle_sensor_data(data)
    time.sleep(5)
