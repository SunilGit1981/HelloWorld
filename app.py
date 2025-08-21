from flask import Flask, jsonify, render_template_string, request
import datetime
import requests

app = Flask(__name__)

NEWS_API_KEY = 'df6e7c5a751b4b0983b3a22eab3f6a08'  # Replace with your NewsAPI.org API key

@app.route('/')
def index():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Current Time, Photo & Bangalore Headlines</title>
    </head>
    <body>
        <h1>Get Current Time & Capture Photo</h1>
        <video id="video" width="320" height="240" autoplay></video>
        <br>
        <button onclick="captureAndSend()">Show Time & Capture Photo</button>
        <p id="time"></p>
        <img id="photo" style="display:none; border:1px solid #333;"/>
        <canvas id="canvas" width="320" height="240" style="display:none;"></canvas>
        <h2>Top 10 Bangalore Headlines</h2>
        <ul id="headlines"></ul>
        <script>
            // Access the webcam
            const video = document.getElementById('video');
            navigator.mediaDevices.getUserMedia({ video: true })
                .then(stream => { video.srcObject = stream; })
                .catch(err => { alert('Camera access denied: ' + err); });

            function captureAndSend() {
                const canvas = document.getElementById('canvas');
                const context = canvas.getContext('2d');
                context.drawImage(video, 0, 0, canvas.width, canvas.height);
                const imageData = canvas.toDataURL('image/png');
                fetch('/capture', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ image: imageData })
                })
                .then(response => response.json())
                .then(data => {
                    document.getElementById('time').innerText = data.system_time;
                    const photo = document.getElementById('photo');
                    photo.src = data.image;
                    photo.style.display = 'block';
                });
            }

            // Fetch Bangalore headlines on page load
            window.onload = function() {
                fetch('/headlines')
                    .then(response => response.json())
                    .then(data => {
                        const headlinesList = document.getElementById('headlines');
                        headlinesList.innerHTML = '';
                        data.headlines.forEach(headline => {
                            const li = document.createElement('li');
                            const a = document.createElement('a');
                            a.href = headline.url;
                            a.target = '_blank';
                            a.innerText = headline.title;
                            li.appendChild(a);
                            headlinesList.appendChild(li);
                        });
                    });
            }
        </script>
    </body>
    </html>
    """)

@app.route('/capture', methods=['POST'])
def capture():
    data = request.get_json()
    image_data = data.get('image', '')
    now = datetime.datetime.now()
    return jsonify({
        'system_time': now.isoformat(),
        'image': image_data
    })

@app.route('/headlines')
def headlines():
    # NewsAPI does not support city-specific queries directly, so we use 'Bangalore' as a keyword
    url = (
        f'https://newsapi.org/v2/everything?'
        f'q=Bangalore&'
        f'language=en&'
        f'sortBy=publishedAt&'
        f'apiKey={NEWS_API_KEY}&'
        f'pageSize=10'
    )
    try:
        response = requests.get(url)
        articles = response.json().get('articles', [])
        headlines = [{'title': a['title'], 'url': a['url']} for a in articles[:10]]
    except Exception:
        headlines = []
    return jsonify({'headlines': headlines})

if __name__ == '__main__':
    app.run(debug=True)