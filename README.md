# WebSocket Client & Server

A simple WebSocket-based client-server implementation in Python using FastAPI. This project demonstrates async communication between a client and server for performing remote calculations.

## Features

- **WebSocket Server**: FastAPI-based server that handles calculation requests
- **WebSocket Client**: Async client for calling server functions
- **Type Safety**: Full type hints and Pydantic models for request/response validation
- **Error Handling**: Comprehensive error handling for network issues and invalid inputs
- **Testing**: Unit tests and end-to-end tests included

## Requirements

- Python 3.13 or higher
- Poetry (for dependency management)

## Setup

### 1. Install Poetry (if not already installed)

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Install Dependencies

```bash
poetry install
```

This will install all required dependencies including:
- FastAPI (Web framework with WebSocket support)
- Uvicorn (ASGI server)
- websockets (WebSocket client library)
- Pydantic (Data validation)
- pytest (Testing framework)

### 3. Activate Virtual Environment

```bash
poetry shell
```

## Running the Server

Start the WebSocket server:

```bash
python -m src.server
```

Or using uvicorn directly:

```bash
uvicorn src.server:app --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000` and accept WebSocket connections at `ws://localhost:8000/ws`.

## Running the Client

In a separate terminal, run the client demonstration:

```bash
python -m src.client
```

This will execute multiple calculation calls and display the results.