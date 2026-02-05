# CMPE 273 – Lab 1: Your First Distributed System

A tiny distributed system with two services that communicate over HTTP, demonstrating basic logging and independent failure handling.

## Architecture

```
┌─────────────────┐         HTTP GET           ┌─────────────────┐
│                 │  /echo?msg=hello           │                 │
│  Service B      │ ─────────────────────────► │  Service A      │
│  (Client)       │                            │  (Echo API)     │
│  Port: 8081     │ ◄───────────────────────── │  Port: 8080     │
│                 │      {"echo":"hello"}      │                 │
└─────────────────┘                            └─────────────────┘
```

## Endpoints

| Service  | Endpoint               | Response                         |
| -------- | ---------------------- | -------------------------------- |
| A (8080) | `GET /health`          | `{"status":"ok"}`                |
| A (8080) | `GET /echo?msg=X`      | `{"echo":"X"}`                   |
| B (8081) | `GET /health`          | `{"status":"ok"}`                |
| B (8081) | `GET /call-echo?msg=X` | Combined response from Service A |

## How to Run Locally

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/krishnapanjiyar/CMPE273_Lab1.git
cd lab1

# Install dependencies
pip install -r requirements.txt
```

### Start the Services

**Terminal 1 - Start Service A (Echo API):**

```bash
cd provider
python app.py
```

**Terminal 2 - Start Service B (Client):**

```bash
cd consumer
python app.py
```

## Testing

### Success Case

With both services running:

```bash
curl "http://127.0.0.1:8081/call-echo?msg=hello"
```

**Expected Output:**

```json
{
  "message_sent": "hello",
  "service": "B",
  "service_a_latency_ms": 5.23,
  "service_a_response": {
    "echo": "hello"
  }
}
```

**Service B Logs:**

```
2024-01-15 10:30:45,123 - SERVICE_B - INFO - Called Service A | status=200 | latency=5.23ms
2024-01-15 10:30:45,125 - SERVICE_B - INFO - endpoint=/call-echo | method=GET | status=200 | latency=8.45ms
```

**Service A Logs:**

```
2024-01-15 10:30:45,122 - SERVICE_A - INFO - endpoint=/echo | method=GET | status=200 | latency=0.52ms
```

---

### Failure Case

1. **Stop Service A** (Ctrl+C in Terminal 1)
2. **Run the same curl command:**

```bash
curl "http://127.0.0.1:8081/call-echo?msg=hello"
```

**Expected Output (HTTP 503):**

```json
{
  "detail": "Could not connect to Service A. Is it running?",
  "error": "Service A unavailable"
}
```

**Service B Logs:**

```
2024-01-15 10:32:10,456 - SERVICE_B - ERROR - CONNECTION ERROR | Service A is unreachable at http://127.0.0.1:8080
2024-01-15 10:32:10,458 - SERVICE_B - INFO - endpoint=/call-echo | method=GET | status=503 | latency=12.34ms
```

---

## What Makes This Distributed?

This system is distributed because it consists of two independent processes (Service A and Service B) running separately and communicating over the network via HTTP. Each service has its own lifecycle—they can be started, stopped, and fail independently. Service B cannot directly call functions in Service A; instead, it must send a network request and wait for a response. This introduces real-world challenges like network latency, timeouts, and partial failures. When Service A goes down, Service B doesn't crash—it detects the failure and responds gracefully with a 503 error. This independence and network-based communication are the defining characteristics of a distributed system, as opposed to a monolithic application where all components share the same process and memory.

---

## Project Structure

```
lab1/
├── README.md           # This file
├── requirements.txt    # Python dependencies
├── provider/
│   └── app.py         # Service A - Echo API (port 8080)
└── consumer/
    └── app.py         # Service B - Client (port 8081)
```

## Key Concepts Demonstrated

1. **Independent Processes**: Each service runs in its own terminal/process
2. **Network Communication**: Services communicate via HTTP, not direct function calls
3. **Timeout Handling**: Service B uses a 3-second timeout when calling Service A
4. **Failure Detection**: Service B returns 503 when Service A is unavailable
5. **Request Logging**: Both services log endpoint, method, status, and latency

## FAQ

**What happens on timeout?**  
If Service A takes longer than 3 seconds to respond, Service B catches a `Timeout` exception and returns HTTP 503 with an error message. This prevents Service B from hanging indefinitely.

**What happens if Service A is down?**  
Service B catches a `ConnectionError` and returns HTTP 503 with a clear error message. Service B continues running and can serve other requests.

**What do the logs show?**  
Every request is logged with: timestamp, service name, endpoint, HTTP method, status code, and latency in milliseconds. Errors are logged at ERROR level for easy identification.

## Author

Krishna Panjiyar
