from flask import Flask, request, jsonify, render_template
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time, os

app = Flask(__name__)

REQUEST_COUNT   = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'Request latency', ['endpoint'])
VOTE_COUNT      = Counter('votes_total', 'Total votes cast', ['option'])

votes = {"Python": 0, "JavaScript": 0, "Go": 0, "Rust": 0}

@app.before_request
def start_timer():
    request.start_time = time.time()

@app.after_request
def record_metrics(response):
    latency = time.time() - request.start_time
    REQUEST_COUNT.labels(request.method, request.path, response.status_code).inc()
    REQUEST_LATENCY.labels(request.path).observe(latency)
    return response

@app.route('/')
def index():
    return render_template('index.html', votes=votes)

@app.route('/vote', methods=['POST'])
def vote():
    option = request.json.get('option')
    if option not in votes:
        return jsonify({"error": "Invalid option"}), 400
    votes[option] += 1
    VOTE_COUNT.labels(option=option).inc()
    return jsonify({"success": True, "votes": votes})

@app.route('/results')
def results():
    return jsonify(votes)

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "version": os.getenv("APP_VERSION", "1.0.0")})

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
