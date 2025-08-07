from flask import Flask, request, jsonify
from collections import defaultdict

app = Flask(__name__)
alerts = defaultdict(list)

@app.route('/fog/alert', methods=['POST'])
def receive_alert():
    data = request.json
    sensor_id = data['sensor_id']
    alerts[sensor_id].append(data)
    print(f"Alert received: {data}")
    return jsonify({'status': 'received'}), 200

@app.route('/fog/stats', methods=['GET'])
def get_stats():
    stats = {}
    for sid, records in alerts.items():
        stats[sid] = {
            'count': len(records),
            'latest_PM2_5': records[-1]['PM2_5'],
            'latest_NO2': records[-1]['NO2']
        }
    return jsonify(stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
