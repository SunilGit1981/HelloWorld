from flask import Flask, request, render_template_string
import requests
from math import radians, sin, cos, sqrt, atan2

app = Flask(__name__)

# Sample data for major hospitals in Bangalore (add more for demonstration)
HOSPITALS = [
    {
        "name": "Manipal Hospital",
        "address": "98, HAL Airport Road, Bangalore, Karnataka 560017",
        "lat": 12.9606,
        "lng": 77.6416,
        "maps_url": "https://goo.gl/maps/6r6w8v5v8v8v8v8v6"
    },
    {
        "name": "Apollo Hospitals",
        "address": "154/11, Bannerghatta Road, Bangalore, Karnataka 560076",
        "lat": 12.9081,
        "lng": 77.5838,
        "maps_url": "https://goo.gl/maps/2k8v8v8v8v8v8v8v8"
    },
    {
        "name": "Fortis Hospital",
        "address": "154, Bannerghatta Road, Opposite IIM-B, Bangalore, Karnataka 560076",
        "lat": 12.9007,
        "lng": 77.5950,
        "maps_url": "https://goo.gl/maps/3v8v8v8v8v8v8v8v8"
    },
    {
        "name": "Narayana Health",
        "address": "258/A, Bommasandra Industrial Area, Bangalore, Karnataka 560099",
        "lat": 12.8342,
        "lng": 77.6845,
        "maps_url": "https://goo.gl/maps/4v8v8v8v8v8v8v8v8"
    },
    # Add more hospitals for pagination demonstration
    {
        "name": "Columbia Asia Hospital",
        "address": "26/4, Brigade Gateway, Malleshwaram, Bangalore, Karnataka 560055",
        "lat": 13.0116,
        "lng": 77.5560,
        "maps_url": "https://goo.gl/maps/5v8v8v8v8v8v8v8v8"
    },
    {
        "name": "Aster CMI Hospital",
        "address": "No. 43/2, New Airport Road, Sahakar Nagar, Bangalore, Karnataka 560092",
        "lat": 13.0602,
        "lng": 77.5913,
        "maps_url": "https://goo.gl/maps/6v8v8v8v8v8v8v8v8"
    },
    {
        "name": "Vikram Hospital",
        "address": "71/1, Millers Road, Bangalore, Karnataka 560052",
        "lat": 12.9897,
        "lng": 77.5946,
        "maps_url": "https://goo.gl/maps/7v8v8v8v8v8v8v8v8"
    },
    {
        "name": "Sakra World Hospital",
        "address": "SY NO 52/2 & 52/3, Devarabeesanahalli, Bangalore, Karnataka 560103",
        "lat": 12.9352,
        "lng": 77.6974,
        "maps_url": "https://goo.gl/maps/8v8v8v8v8v8v8v8v8"
    },
    {
        "name": "BGS Gleneagles Global Hospital",
        "address": "67, Uttarahalli Road, Kengeri, Bangalore, Karnataka 560060",
        "lat": 12.9172,
        "lng": 77.5011,
        "maps_url": "https://goo.gl/maps/9v8v8v8v8v8v8v8v8"
    },
    {
        "name": "St. John's Medical College Hospital",
        "address": "Sarjapur Road, Bangalore, Karnataka 560034",
        "lat": 12.9345,
        "lng": 77.6271,
        "maps_url": "https://goo.gl/maps/10v8v8v8v8v8v8v8v8"
    },
    # Add more as needed...
]

def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c

@app.route('/')
def hospitals():
    # Get user's location from query params, else use a default (Bangalore center)
    user_lat = request.args.get('lat', type=float, default=12.9716)
    user_lng = request.args.get('lng', type=float, default=77.5946)
    page = request.args.get('page', type=int, default=1)
    per_page = request.args.get('per_page', type=int, default=5)  # Show 5 hospitals per page

    hospitals_with_distance = []
    for h in HOSPITALS:
        distance = haversine(user_lat, user_lng, h['lat'], h['lng'])
        hospitals_with_distance.append({
            **h,
            "distance_km": round(distance, 2)
        })

    hospitals_with_distance.sort(key=lambda x: x['distance_km'])

    # Pagination logic
    total = len(hospitals_with_distance)
    start = (page - 1) * per_page
    end = start + per_page
    paginated = hospitals_with_distance[start:end]
    total_pages = (total + per_page - 1) // per_page

    html = """
    <html>
    <head>
        <title>Bangalore Hospitals</title>
        <style>
            table { border-collapse: collapse; width: 80%; margin: 40px auto; }
            th, td { border: 1px solid #ccc; padding: 10px; text-align: left; }
            th { background: #f2f2f2; }
            .pagination { text-align: center; margin: 20px; }
            .pagination a, .pagination span {
                display: inline-block; padding: 8px 16px; margin: 2px;
                border: 1px solid #ccc; text-decoration: none; color: #333;
            }
            .pagination .active { background: #007bff; color: #fff; border-color: #007bff; }
        </style>
        <script>
            window.onload = function() {
                if (navigator.geolocation) {
                    navigator.geolocation.getCurrentPosition(function(position) {
                        document.getElementById('lat').value = position.coords.latitude.toFixed(6);
                        document.getElementById('lng').value = position.coords.longitude.toFixed(6);
                    });
                }
            }
        </script>
    </head>
    <body>
        <h2 style="text-align:center;">Major Hospitals in Bangalore</h2>
        <table>
            <tr>
                <th>Name</th>
                <th>Address</th>
                <th>Google Maps</th>
                <th>Distance (km)</th>
            </tr>
            {% for h in hospitals %}
            <tr>
                <td>{{ h.name }}</td>
                <td>{{ h.address }}</td>
                <td><a href="{{ h.maps_url }}" target="_blank">View Map</a></td>
                <td>{{ h.distance_km }}</td>
            </tr>
            {% endfor %}
        </table>
        <div class="pagination">
            {% if page > 1 %}
                <a href="?lat={{ user_lat }}&lng={{ user_lng }}&page=1&per_page={{ per_page }}">&laquo; First</a>
                <a href="?lat={{ user_lat }}&lng={{ user_lng }}&page={{ page-1 }}&per_page={{ per_page }}">&lt; Prev</a>
            {% endif %}
            <span class="active">Page {{ page }} of {{ total_pages }}</span>
            {% if page < total_pages %}
                <a href="?lat={{ user_lat }}&lng={{ user_lng }}&page={{ page+1 }}&per_page={{ per_page }}">Next &gt;</a>
                <a href="?lat={{ user_lat }}&lng={{ user_lng }}&page={{ total_pages }}&per_page={{ per_page }}">Last &raquo;</a>
            {% endif %}
        </div>
        <div style="text-align:center;">
            <form method="get">
                <label>Latitude: <input type="text" id="lat" name="lat" value="{{ user_lat }}"></label>
                <label>Longitude: <input type="text" id="lng" name="lng" value="{{ user_lng }}"></label>
                <input type="hidden" name="page" value="1">
                <label>Per Page: <input type="number" name="per_page" value="{{ per_page }}" min="1" max="20" style="width:60px;"></label>
                <button type="submit">Update Location</button>
            </form>
            <p><small>If prompted, allow location access for automatic detection.</small></p>
        </div>
    </body>
    </html>
    """
    return render_template_string(
        html,
        hospitals=paginated,
        user_lat=user_lat,
        user_lng=user_lng,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )

if __name__ == '__main__':
    app.run(debug=True, port=5050)