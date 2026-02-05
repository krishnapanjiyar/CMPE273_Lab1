"""
Service A - Echo API
Runs on localhost:8080

Endpoints:
  GET /health      → {"status":"ok"}
  GET /echo?msg=X  → {"echo":"X"}
"""

from flask import Flask, jsonify, request
import logging
import time

# Configure logging with service name
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - SERVICE_A - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.before_request
def start_timer():
    """Record request start time for latency calculation."""
    request.start_time = time.time()


@app.after_request
def log_request(response):
    """Log every request with service name, endpoint, status, and latency."""
    latency_ms = (time.time() - request.start_time) * 1000
    logger.info(
        f"endpoint={request.path} | method={request.method} | "
        f"status={response.status_code} | latency={latency_ms:.2f}ms"
    )
    return response


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})


@app.route('/echo', methods=['GET'])
def echo():
    """
    Echo endpoint - returns the message passed in query parameter.
    
    Example: GET /echo?msg=hello → {"echo": "hello"}
    """
    msg = request.args.get('msg', '')
    return jsonify({"echo": msg})


if __name__ == '__main__':
    print("=" * 50)
    print("SERVICE A - Echo API")
    print("Running on: http://localhost:8080")
    print("Endpoints:")
    print("  GET /health       → {\"status\":\"ok\"}")
    print("  GET /echo?msg=X   → {\"echo\":\"X\"}")
    print("=" * 50)
    logger.info("Starting Service A on port 8080")
    app.run(host='127.0.0.1', port=8080, debug=False)
