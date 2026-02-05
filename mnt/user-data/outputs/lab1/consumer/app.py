"""
Service B - Client
Runs on localhost:8081

Endpoints:
  GET /health           → {"status":"ok"}
  GET /call-echo?msg=X  → calls Service A and returns combined response
"""

from flask import Flask, jsonify, request
import requests
import logging
import time

# Configure logging with service name
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - SERVICE_B - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Service A configuration
SERVICE_A_URL = "http://127.0.0.1:8080"
TIMEOUT_SECONDS = 3  # Timeout for calls to Service A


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


@app.route('/call-echo', methods=['GET'])
def call_echo():
    """
    Calls Service A's /echo endpoint and returns combined response.
    
    Example: GET /call-echo?msg=hello
    
    On success: Returns combined response from Service A
    On failure: Returns 503 with error details
    """
    msg = request.args.get('msg', '')
    
    try:
        # Call Service A with timeout
        start = time.time()
        response = requests.get(
            f"{SERVICE_A_URL}/echo",
            params={"msg": msg},
            timeout=TIMEOUT_SECONDS
        )
        call_latency = (time.time() - start) * 1000
        
        # Get response from Service A
        service_a_response = response.json()
        
        logger.info(
            f"Called Service A | status={response.status_code} | "
            f"latency={call_latency:.2f}ms"
        )
        
        # Return combined response
        return jsonify({
            "service": "B",
            "message_sent": msg,
            "service_a_response": service_a_response,
            "service_a_latency_ms": round(call_latency, 2)
        })
    
    except requests.exceptions.Timeout:
        # Service A took too long to respond
        logger.error(
            f"TIMEOUT calling Service A | timeout={TIMEOUT_SECONDS}s"
        )
        return jsonify({
            "error": "Service A timeout",
            "detail": f"Service A did not respond within {TIMEOUT_SECONDS} seconds"
        }), 503
    
    except requests.exceptions.ConnectionError:
        # Service A is down or unreachable
        logger.error(
            f"CONNECTION ERROR | Service A is unreachable at {SERVICE_A_URL}"
        )
        return jsonify({
            "error": "Service A unavailable",
            "detail": "Could not connect to Service A. Is it running?"
        }), 503
    
    except requests.exceptions.RequestException as e:
        # Other request errors
        logger.error(f"REQUEST ERROR calling Service A | {str(e)}")
        return jsonify({
            "error": "Request failed",
            "detail": str(e)
        }), 503


if __name__ == '__main__':
    print("=" * 50)
    print("SERVICE B - Client")
    print("Running on: http://localhost:8081")
    print(f"Service A URL: {SERVICE_A_URL}")
    print(f"Timeout: {TIMEOUT_SECONDS} seconds")
    print("Endpoints:")
    print("  GET /health           → {\"status\":\"ok\"}")
    print("  GET /call-echo?msg=X  → calls Service A")
    print("=" * 50)
    logger.info("Starting Service B on port 8081")
    app.run(host='127.0.0.1', port=8081, debug=False)
