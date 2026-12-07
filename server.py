from flask import Flask, request
import datetime
import os

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    html = """
    <html>
    <head>
        <title>Live GPS Cloud Tracker</title>
        <meta http-equiv="refresh" content="3">
        <style>
            body { font-family: Arial, sans-serif; background: #121212; color: #fff; padding: 30px; }
            h1 { color: #4CAF50; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; background: #1e1e1e; }
            th, td { padding: 12px; border: 1px solid #333; text-align: left; }
            th { background: #333; }
            a { color: #4CAF50; text-decoration: none; font-weight: bold; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>🛰️ Live GPS Cloud Tracker (24/7 Cloud)</h1>
        <p>Dashboard auto-refreshes every 3 seconds...</p>
        <table>
            <tr><th>#</th><th>Latitude</th><th>Longitude</th><th>Timestamp</th><th>Google Maps</th></tr>
    """
    if os.path.exists("received_locations.txt"):
        with open("received_locations.txt", "r") as f:
            lines = f.readlines()
            for i, line in enumerate(reversed(lines[-50:])):
                parts = line.strip().split(" - Time: ")
                if len(parts) == 2:
                    coords = parts[0].replace("Lat: ", "").replace("Lon: ", "").split(", ")
                    if len(coords) == 2:
                        lat, lon = coords[0], coords[1]
                        maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
                        html += f"<tr><td>{i+1}</td><td>{lat}</td><td>{lon}</td><td>{parts[1]}</td><td><a href='{maps_link}' target='_blank'>Open Map 🗺️</a></td></tr>"
    html += "</table></body></html>"
    return html

@app.route('/location.php', methods=['GET'])
def receive_location():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    if not lat or not lon:
        return "Invalid", 400
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[+] LIVE LOCATION [{now}] ---> Latitude: {lat} | Longitude: {lon}")
    with open("received_locations.txt", "a") as f:
        f.write(f"Lat: {lat}, Lon: {lon} - Time: {now}\n")
    return "OK", 200

if __name__ == '__main__':
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)