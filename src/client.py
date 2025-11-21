"""
WebSocket Client for calling server calculation functions.

This client connects to the WebSocket server and provides an async
interface for performing calculations remotely.
"""
import asyncio
import json
import logging
from typing import Optional

import websockets
from websockets.exceptions import ConnectionClosed, InvalidURI

from src.models.calculation_request import CalculationRequest
from src.models.calculation_response import CalculationResponse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def call_add_numbers(a: float, b: float, server_url: str = "ws://localhost:8000/ws") -> float:
    """
    Async function to call the server's add operation.
    
    This function connects to the WebSocket server, sends an addition
    request, and returns the result when awaited.
    
    Args:
        a: First number to add
        b: Second number to add
        server_url: WebSocket server URL (default: ws://localhost:8000/ws)
    
    Returns:
        The sum of a and b
    
    Raises:
        ConnectionError: If unable to connect to server
        ValueError: If server returns an error response
    """
    return await call_calculation(a, b, "add", server_url)


async def call_calculation(
    number1: float,
    number2: float,
    operation: str,
    server_url: str = "ws://localhost:8000/ws"
) -> float:
    """
    Generic async function to call server calculation operations.
    
    This function connects to the WebSocket server, sends a calculation
    request, and returns the result when awaited. It handles connection
    errors and server-side errors gracefully.
    
    Args:
        number1: First number
        number2: Second number
        operation: Operation to perform ('add', 'subtract', 'multiply', 'divide')
        server_url: WebSocket server URL (default: ws://localhost:8000/ws)
    
    Returns:
        The result of the calculation
    
    Raises:
        ConnectionError: If unable to connect to server
        ValueError: If server returns an error response
    """
    try:
        async with websockets.connect(server_url) as websocket:
            # Create request
            request = CalculationRequest(
                number1=number1,
                number2=number2,
                operation=operation
            )
            
            # Send request
            await websocket.send(request.model_dump_json())
            logger.info(f"Sent request: {number1} {operation} {number2}")
            
            # Receive response
            response_data = await websocket.recv()
            response = CalculationResponse(**json.loads(response_data))
            
            # Check for errors
            if not response.status:
                raise ValueError(f"Server error: {response.error_message}")
            
            logger.info(f"Received result: {response.result}")
            return response.result
            
    except ConnectionRefusedError:
        error_msg = f"Could not connect to server at {server_url}. Is the server running?"
        logger.error(error_msg)
        raise ConnectionError(error_msg)
    except InvalidURI:
        error_msg = f"Invalid server URL: {server_url}"
        logger.error(error_msg)
        raise ConnectionError(error_msg)
    except ConnectionClosed:
        error_msg = "Connection closed unexpectedly"
        logger.error(error_msg)
        raise ConnectionError(error_msg)
    except ValueError as exc:
        raise exc
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        raise ConnectionError(error_msg)


async def demonstrate_client():
    """
    Demonstration function that calls the server multiple times with different values.
    
    This function showcases the client's ability to make multiple async calls
    and demonstrates various calculation operations.
    """
    logger.info("=" * 60)
    logger.info("WebSocket Client Demonstration")
    logger.info("=" * 60)
    
    server_url = "ws://localhost:8000/ws"
    
    # Test cases: (number1, number2, operation, expected_description)
    test_cases = [
        (10, 5, "add", "Addition"),
        (20, 8, "subtract", "Subtraction"),
        (7, 6, "multiply", "Multiplication"),
        (15, 3, "divide", "Division"),
        (100, 25, "add", "Large numbers addition"),
        (3.14, 2.86, "add", "Decimal addition"),
        (10, 0, "multiply", "Multiplication by zero"),
    ]
    
    results = []
    
    for number1, number2, operation, description in test_cases:
        try:
            logger.info(f"\n{description}: {number1} {operation} {number2}")
            result = await call_calculation(number1, number2, operation, server_url)
            logger.info(f"✓ Result: {result}")
            results.append((description, number1, number2, operation, result, None))
        except ValueError as e:
            logger.error(f"✗ Error: {e}")
            results.append((description, number1, number2, operation, None, str(e)))
        except ConnectionError as e:
            logger.error(f"✗ Connection Error: {e}")
            results.append((description, number1, number2, operation, None, str(e)))
            break
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("Summary")
    logger.info("=" * 60)
    for description, n1, n2, op, result, error in results:
        if error:
            logger.info(f"{description}: {n1} {op} {n2} = ERROR: {error}")
        else:
            logger.info(f"{description}: {n1} {op} {n2} = {result}")
    
    return results


if __name__ == "__main__":
    asyncio.run(demonstrate_client())

