"""
WebSocket Server for handling calculation requests.

This server uses FastAPI with WebSocket support to process calculation
requests from clients.
"""
import asyncio
import json
import logging
import uuid
from typing import Dict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from src.models.calculation_request import CalculationRequest
from src.models.calculation_response import CalculationResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="WebSocket Calculation Server")


def calculate(a: float, b: float, operation: str) -> float:
    """
    Perform a calculation operation on two numbers.
    
    This is the core server function that performs calculations.
    It supports basic arithmetic operations: add, subtract, multiply, divide.
    
    Args:
        a: First number
        b: Second number
        operation: Operation to perform ('add', 'subtract', 'multiply', 'divide')
    
    Returns:
        The result of the calculation
    
    Raises:
        ValueError: If operation is not supported or division by zero
    """
    operation = operation.lower()
    
    if operation == 'add':
        return a + b
    elif operation == 'subtract':
        return a - b
    elif operation == 'multiply':
        return a * b
    elif operation == 'divide':
        if b == 0:
            raise ValueError("Division by zero is not allowed")
        return a / b
    else:
        raise ValueError(f"Unsupported operation: {operation}. Supported operations: add, subtract, multiply, divide")


@app.get("/test-ws")
async def test_websocket():
    """Simple HTML page for testing WebSocket connections."""
    return HTMLResponse("WebSocket connection test page")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for handling calculation requests.
    
    This endpoint:
    1. Accepts WebSocket connections
    2. Receives calculation requests as JSON
    3. Processes them using the calculate function
    4. Sends back calculation responses
    
    Error handling is implemented to gracefully handle:
    - Invalid JSON
    - Invalid request format
    - Calculation errors (e.g., division by zero)
    - Network disconnections
    """
    await websocket.accept()
    logger.info("Client connected")
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            logger.info(f"Received: {data}")
            
            try:
                # Parse JSON request
                request_dict = json.loads(data)
                request = CalculationRequest(**request_dict)
                
                # Generate request ID for tracking
                request_id = str(uuid.uuid4())
                
                try:
                    # Perform calculation
                    result = calculate(
                        request.number1,
                        request.number2,
                        request.operation
                    )
                    
                    # Send success response
                    response = CalculationResponse(
                        status=True,
                        request_id=request_id,
                        result=result,
                        error_message=None
                    )
                    logger.info(f"Calculation successful: {request.number1} {request.operation} {request.number2} = {result}")
                    
                except ValueError as e:
                    # Handle calculation errors (e.g., division by zero, invalid operation)
                    response = CalculationResponse(
                        status=False,
                        request_id=request_id,
                        result=0.0,
                        error_message=str(e)
                    )
                    logger.warning(f"Calculation error: {e}")
                
                # Send response back to client
                await websocket.send_json(response.model_dump())
                
            except json.JSONDecodeError:
                # Handle invalid JSON
                error_response = CalculationResponse(
                    status=False,
                    request_id="",
                    result=0.0,
                    error_message="Invalid JSON format"
                )
                await websocket.send_json(error_response.model_dump())
                logger.error("Invalid JSON received")
                
            except Exception as e:
                # Handle other errors (e.g., validation errors)
                error_response = CalculationResponse(
                    status=False,
                    request_id="",
                    result=0.0,
                    error_message=f"Request validation error: {str(e)}"
                )
                await websocket.send_json(error_response.model_dump())
                logger.error(f"Request validation error: {e}")
                
    except WebSocketDisconnect:
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        await websocket.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

