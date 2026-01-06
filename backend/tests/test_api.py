"""
Tests for API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestAnalyzeEndpoint:
    def test_analyze_endpoint_basic(self):
        response = client.post(
            "/api/analyze",
            json={"text": "Women are naturally more emotional than men."}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "bias_detected" in data
        assert "bias_types" in data
        assert "confidence_score" in data
        assert "explanation" in data
        assert "suggestions" in data
    
    def test_analyze_endpoint_no_bias(self):
        response = client.post(
            "/api/analyze",
            json={"text": "The weather is nice today."}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["bias_detected"] == False
        assert len(data["bias_types"]) == 0
    
    def test_analyze_endpoint_empty_text(self):
        response = client.post(
            "/api/analyze",
            json={"text": ""}
        )
        
        # Should handle empty text gracefully
        assert response.status_code in [200, 400]
    
    def test_analyze_endpoint_missing_text(self):
        response = client.post(
            "/api/analyze",
            json={}
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_analyze_endpoint_long_text(self):
        long_text = "This is a test sentence. " * 1000
        response = client.post(
            "/api/analyze",
            json={"text": long_text}
        )
        
        # Should handle long text
        assert response.status_code == 200

class TestHealthEndpoints:
    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"