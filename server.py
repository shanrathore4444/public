cat << 'EOF' > server.py
from flask import Flask, request
import datetime
import os

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    html = """
    <html>
    <head>
        <title>Live GPS Cloud Tracker (Latest 5)</title>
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
        <h1>🛰️ Live GPS Cloud Tracker (Showing Latest 5 Locations)</h1>
        <p>Dashboard auto-refreshes every 3 seconds...</p>
        <table>
            <tr><th>#</th><th>Latitude</th><th>Longitude</th><th>Timestamp</th><th>Google Maps</th></tr>
    """
    
    if os.path.exists("received_locations.txt"):
        with open("received_locations.txt", "r") as f:
            lines = f.readlines()
            for i, line in enumerate(reversed(lines)):
                parts = line.strip().split(" - Time: ")
                if len(parts) == 2:
                    coords = parts[0].replace("Lat: ", "").replace("Lon: ", "").split(", ")
                    if len(coords) == 2:
                        lat, lon = coords[0], coords.1 if len(coords)>1 else coords[1]
                        lat, lon = coords[0], coords[1]
                        maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
                        html += f"<tr><td>{i+1}</td><td>{lat}</td><td>{lon}</td><td>{parts[1]}</td><td><a href='{maps_link}' target='_blank'>Open Map 🗺️</a></td></tr>"
    
    html += """
        </table>
    </body>
    </html>
    """
    return html

@app.route('/location.php', methods=['GET'])
def receive_location():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    if not lat or not lon:
        return "Invalid", 400
        
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[+] LIVE LOCATION [{now}] ---> Latitude: {lat} | Longitude: {lon}")
    
    # Read existing lines
    lines = []
    if os.path.exists("received_locations.txt"):
        with open("received_locations.txt", "r") as f:
            lines = f.readlines()
            
    # Append new location
    lines.append(f"Lat: {lat}, Lon: {lon} - Time: {now}\n")
    
    # Keep only the latest 5 entries (delete older ones)
    if len(lines) > 5:
        lines = lines[-5:]
        
    # Write back
    with open("received_locations.txt", "w") as f:
        f.writelines(lines)
        
    return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
EOF