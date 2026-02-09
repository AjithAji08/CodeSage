"""Tests for CodeSage review service"""

import pytest
from app.review_service import ReviewService
from app.models import ReviewCategory, SeverityLevel


def test_validate_category():
    """Test category validation"""
    service = ReviewService(api_key="test_key")
    
    assert service._validate_category("bug") == ReviewCategory.BUG.value
    assert service._validate_category("security") == ReviewCategory.SECURITY.value
    assert service._validate_category("performance") == ReviewCategory.PERFORMANCE.value
    assert service._validate_category("invalid") == ReviewCategory.BEST_PRACTICE.value


def test_validate_severity():
    """Test severity validation"""
    service = ReviewService(api_key="test_key")
    
    assert service._validate_severity("critical") == SeverityLevel.CRITICAL.value
    assert service._validate_severity("high") == SeverityLevel.HIGH.value
    assert service._validate_severity("medium") == SeverityLevel.MEDIUM.value
    assert service._validate_severity("low") == SeverityLevel.LOW.value
    assert service._validate_severity("invalid") == SeverityLevel.MEDIUM.value


def test_parse_review_response():
    """Test parsing of review response"""
    service = ReviewService(api_key="test_key")
    
    # Test valid JSON response
    response = '''[
        {
            "file_path": "test.py",
            "line_number": 10,
            "category": "bug",
            "severity": "high",
            "title": "Test Issue",
            "description": "This is a test",
            "suggestion": "Fix it",
            "code_snippet": "def test(): pass"
        }
    ]'''
    
    comments = service.parse_review_response(response)
    
    assert len(comments) == 1
    assert comments[0]["file_path"] == "test.py"
    assert comments[0]["category"] == "bug"
    assert comments[0]["severity"] == "high"


def test_parse_review_response_with_markdown():
    """Test parsing response wrapped in markdown"""
    service = ReviewService(api_key="test_key")
    
    response = '''```json
    [
        {
            "file_path": "test.py",
            "category": "style",
            "severity": "low",
            "title": "Style Issue",
            "description": "Fix formatting"
        }
    ]
    ```'''
    
    comments = service.parse_review_response(response)
    
    assert len(comments) == 1
    assert comments[0]["category"] == "style"


def test_create_review_prompt():
    """Test review prompt creation"""
    service = ReviewService(api_key="test_key")
    
    pr_info = {
        "title": "Test PR",
        "author": "testuser",
        "description": "Test description",
        "changed_files": 2,
        "additions": 10,
        "deletions": 5
    }
    
    diff = "diff content here"
    
    prompt = service.create_review_prompt(pr_info, diff)
    
    assert "Test PR" in prompt
    assert "testuser" in prompt
    assert "diff content here" in prompt
    assert "bug" in prompt.lower()
    assert "security" in prompt.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
