"""
End-to-end tests for client-server workflow.
"""
import asyncio
import pytest
import uvicorn
from multiprocessing import Process
import time

from src.client import call_calculation, call_add_numbers
from src.models.calculation_request import CalculationRequest
from src.models.calculation_response import CalculationResponse


# Test server configuration
TEST_SERVER_HOST = "127.0.0.1"
TEST_SERVER_PORT = 8001
TEST_SERVER_URL = f"ws://{TEST_SERVER_HOST}:{TEST_SERVER_PORT}/ws"


def run_test_server():
    """Run the test server in a separate process."""
    from src.server import app
    uvicorn.run(app, host=TEST_SERVER_HOST, port=TEST_SERVER_PORT, log_level="error")


@pytest.fixture(scope="module")
def test_server():
    """Fixture to start and stop the test server."""
    # Start server in a separate process
    server_process = Process(target=run_test_server, daemon=True)
    server_process.start()
    
    # Wait for server to start
    time.sleep(2)
    
    yield
    
    # Stop server
    server_process.terminate()
    server_process.join(timeout=5)
    if server_process.is_alive():
        server_process.kill()


@pytest.mark.asyncio
class TestClientServerWorkflow:
    """Test suite for end-to-end client-server communication."""
    
    async def test_add_numbers_call(self, test_server):
        """Test the call_add_numbers function."""
        result = await call_add_numbers(10, 5, TEST_SERVER_URL)
        assert result == 15.0
    
    async def test_addition_operation(self, test_server):
        """Test addition operation via WebSocket."""
        result = await call_calculation(20, 10, "add", TEST_SERVER_URL)
        assert result == 30.0
    
    async def test_subtraction_operation(self, test_server):
        """Test subtraction operation via WebSocket."""
        result = await call_calculation(20, 10, "subtract", TEST_SERVER_URL)
        assert result == 10.0
    
    async def test_multiplication_operation(self, test_server):
        """Test multiplication operation via WebSocket."""
        result = await call_calculation(5, 6, "multiply", TEST_SERVER_URL)
        assert result == 30.0
    
    async def test_division_operation(self, test_server):
        """Test division operation via WebSocket."""
        result = await call_calculation(15, 3, "divide", TEST_SERVER_URL)
        assert result == 5.0
    
    async def test_division_by_zero_error(self, test_server):
        """Test that division by zero returns an error."""
        with pytest.raises(ValueError, match="Division by zero"):
            await call_calculation(10, 0, "divide", TEST_SERVER_URL)
    
    async def test_invalid_operation_error(self, test_server):
        """Test that invalid operation returns an error."""
        with pytest.raises(ValueError, match="Unsupported operation"):
            await call_calculation(10, 5, "invalid_op", TEST_SERVER_URL)
    
    async def test_decimal_numbers(self, test_server):
        """Test calculations with decimal numbers."""
        result = await call_calculation(3.14, 2.86, "add", TEST_SERVER_URL)
        assert abs(result - 6.0) < 0.001  # Allow for floating point precision
    
    async def test_negative_numbers(self, test_server):
        """Test calculations with negative numbers."""
        result = await call_calculation(-10, 5, "add", TEST_SERVER_URL)
        assert result == -5.0
        
        result = await call_calculation(-10, -5, "multiply", TEST_SERVER_URL)
        assert result == 50.0
    
    async def test_multiple_sequential_calls(self, test_server):
        """Test making multiple sequential calls."""
        results = []
        for i in range(5):
            result = await call_calculation(i, i + 1, "add", TEST_SERVER_URL)
            results.append(result)
        
        assert results == [1.0, 3.0, 5.0, 7.0, 9.0]
    
    async def test_connection_error_handling(self):
        """Test that connection errors are handled gracefully."""
        with pytest.raises(ConnectionError):
            await call_calculation(10, 5, "add", "ws://localhost:9999/ws")


@pytest.mark.asyncio
async def test_request_response_format(test_server):
    """Test that request and response formats are correct."""
    # This test verifies the data contract between client and server
    result = await call_add_numbers(7, 3, TEST_SERVER_URL)
    
    # Verify the result is a number
    assert isinstance(result, (int, float))
    assert result == 10.0

