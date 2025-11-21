"""
Unit tests for individual functions.
"""
import pytest
from pydantic import ValidationError

from src.models.calculation_request import CalculationRequest
from src.models.calculation_response import CalculationResponse
from src.server import calculate


class TestCalculateFunction:
    """Test suite for the calculate function."""
    
    def test_add_numbers(self):
        """Test addition operation."""
        assert calculate(5, 3, "add") == 8
        assert calculate(10, -5, "add") == 5
        assert calculate(0, 0, "add") == 0
    
    def test_subtract_numbers(self):
        """Test subtraction operation."""
        assert calculate(10, 3, "subtract") == 7
        assert calculate(5, 10, "subtract") == -5
        assert calculate(0, 0, "subtract") == 0
    
    def test_multiply_numbers(self):
        """Test multiplication operation."""
        assert calculate(5, 3, "multiply") == 15
        assert calculate(10, 0, "multiply") == 0
        assert calculate(-5, 3, "multiply") == -15
    
    def test_divide_numbers(self):
        """Test division operation."""
        assert calculate(10, 2, "divide") == 5.0
        assert calculate(15, 3, "divide") == 5.0
        assert calculate(7, 2, "divide") == 3.5
    
    def test_divide_by_zero(self):
        """Test that division by zero raises ValueError."""
        with pytest.raises(ValueError, match="Division by zero"):
            calculate(10, 0, "divide")
    
    def test_invalid_operation(self):
        """Test that invalid operation raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported operation"):
            calculate(10, 5, "invalid_op")
    
    def test_case_insensitive_operation(self):
        """Test that operations are case-insensitive (handled by model)."""
        assert calculate(10, 5, "ADD") == 15
        assert calculate(10, 5, "Add") == 15
        assert calculate(10, 5, "add") == 15


class TestCalculationRequest:
    """Test suite for CalculationRequest model."""
    
    def test_valid_request(self):
        """Test creating a valid request."""
        request = CalculationRequest(number1=10, number2=5, operation="add")
        assert request.number1 == 10
        assert request.number2 == 5
        assert request.operation == "add"
    
    def test_operation_lowercase_conversion(self):
        """Test that operation is converted to lowercase."""
        request = CalculationRequest(number1=10, number2=5, operation="ADD")
        assert request.operation == "add"
        
        request = CalculationRequest(number1=10, number2=5, operation="Subtract")
        assert request.operation == "subtract"
    
    def test_numeric_string_conversion(self):
        """Test that numeric strings are converted to floats."""
        request = CalculationRequest(number1="10", number2="5.5", operation="add")
        assert request.number1 == 10.0
        assert request.number2 == 5.5
    
    def test_invalid_number(self):
        """Test that invalid numbers raise ValidationError."""
        with pytest.raises(ValidationError):
            CalculationRequest(number1="not_a_number", number2=5, operation="add")
    
    def test_infinite_number(self):
        """Test that infinite numbers are rejected."""
        import math
        with pytest.raises(ValidationError):
            CalculationRequest(number1=math.inf, number2=5, operation="add")


class TestCalculationResponse:
    """Test suite for CalculationResponse model."""
    
    def test_success_response(self):
        """Test creating a success response."""
        response = CalculationResponse(
            status=True,
            request_id="test-id",
            result=15.0,
            error_message=None
        )
        assert response.status is True
        assert response.result == 15.0
        assert response.error_message is None
    
    def test_error_response(self):
        """Test creating an error response."""
        response = CalculationResponse(
            status=False,
            request_id="test-id",
            result=0.0,
            error_message="Division by zero"
        )
        assert response.status is False
        assert response.error_message == "Division by zero"
    
    def test_response_serialization(self):
        """Test that response can be serialized to dict."""
        response = CalculationResponse(
            status=True,
            request_id="test-id",
            result=15.0
        )
        data = response.model_dump()
        assert data["status"] is True
        assert data["result"] == 15.0
        assert "request_id" in data

