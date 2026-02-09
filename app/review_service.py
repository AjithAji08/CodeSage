"""AI-powered code review service using Claude"""

from anthropic import Anthropic
from typing import List, Dict
import os
import json
from dotenv import load_dotenv
from app.models import ReviewCategory, SeverityLevel

load_dotenv()


class ReviewService:
    """Service for AI-powered code review using Claude"""
    
    def __init__(self, api_key: str = None):
        """Initialize Anthropic client"""
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key is required")
        self.client = Anthropic(api_key=self.api_key)
        self.model = "claude-3-5-sonnet-20241022"
    
    def create_review_prompt(self, pr_info: Dict, diff: str) -> str:
        """
        Create a comprehensive prompt for code review
        
        Args:
            pr_info: Pull request metadata
            diff: Code diff to review
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an expert code reviewer. Analyze the following pull request and provide detailed feedback.

**Pull Request Information:**
- Title: {pr_info['title']}
- Author: {pr_info['author']}
- Description: {pr_info['description']}
- Files Changed: {pr_info['changed_files']}
- Additions: +{pr_info['additions']} | Deletions: -{pr_info['deletions']}

**Code Changes:**
{diff}

**Review Instructions:**
Analyze the code changes and identify issues in these categories:
1. **Bugs**: Logic errors, potential crashes, edge cases not handled
2. **Security**: Vulnerabilities, injection risks, authentication issues, data exposure
3. **Performance**: Inefficient algorithms, memory leaks, unnecessary computations
4. **Style**: Code formatting, naming conventions, readability issues
5. **Best Practices**: Design patterns, code organization, maintainability
6. **Documentation**: Missing comments, unclear variable names, lack of docstrings

For each issue found, provide:
- File path and line number (if applicable)
- Category (bug/security/performance/style/best_practice/documentation)
- Severity (critical/high/medium/low/info)
- Title (brief description)
- Description (detailed explanation)
- Suggestion (how to fix it)
- Code snippet (the problematic code)

**Output Format:**
Return your response as a JSON array of review comments. Each comment should have this structure:
{{
  "file_path": "path/to/file.py",
  "line_number": 42,
  "category": "bug",
  "severity": "high",
  "title": "Brief issue title",
  "description": "Detailed explanation of the issue",
  "suggestion": "How to fix this issue",
  "code_snippet": "The problematic code"
}}

If no issues are found, return an empty array: []

Focus on actionable feedback. Be constructive and specific. Prioritize critical issues.
"""
        return prompt
    
    def parse_review_response(self, response_text: str) -> List[Dict]:
        """
        Parse Claude's response into structured review comments
        
        Args:
            response_text: Raw response from Claude
            
        Returns:
            List of review comment dictionaries
        """
        try:
            # Try to extract JSON from the response
            # Claude might wrap it in markdown code blocks
            text = response_text.strip()
            
            # Remove markdown code blocks if present
            if text.startswith("```json"):
                text = text[7:]
            elif text.startswith("```"):
                text = text[3:]
            
            if text.endswith("```"):
                text = text[:-3]
            
            text = text.strip()
            
            # Parse JSON
            comments = json.loads(text)
            
            # Validate and normalize each comment
            validated_comments = []
            for comment in comments:
                validated_comment = {
                    "file_path": comment.get("file_path", "unknown"),
                    "line_number": comment.get("line_number"),
                    "category": self._validate_category(comment.get("category", "best_practice")),
                    "severity": self._validate_severity(comment.get("severity", "medium")),
                    "title": comment.get("title", "Code Review Comment"),
                    "description": comment.get("description", ""),
                    "suggestion": comment.get("suggestion", ""),
                    "code_snippet": comment.get("code_snippet", "")
                }
                validated_comments.append(validated_comment)
            
            return validated_comments
        
        except json.JSONDecodeError as e:
            # If parsing fails, return a single comment with the raw response
            return [{
                "file_path": "unknown",
                "line_number": None,
                "category": "best_practice",
                "severity": "info",
                "title": "Review Analysis",
                "description": f"Failed to parse structured review. Raw response: {response_text[:500]}",
                "suggestion": "Please review manually",
                "code_snippet": ""
            }]
    
    def _validate_category(self, category: str) -> str:
        """Validate and normalize category"""
        category_map = {
            "bug": ReviewCategory.BUG.value,
            "security": ReviewCategory.SECURITY.value,
            "performance": ReviewCategory.PERFORMANCE.value,
            "style": ReviewCategory.STYLE.value,
            "best_practice": ReviewCategory.BEST_PRACTICE.value,
            "documentation": ReviewCategory.DOCUMENTATION.value
        }
        return category_map.get(category.lower(), ReviewCategory.BEST_PRACTICE.value)
    
    def _validate_severity(self, severity: str) -> str:
        """Validate and normalize severity"""
        severity_map = {
            "critical": SeverityLevel.CRITICAL.value,
            "high": SeverityLevel.HIGH.value,
            "medium": SeverityLevel.MEDIUM.value,
            "low": SeverityLevel.LOW.value,
            "info": SeverityLevel.INFO.value
        }
        return severity_map.get(severity.lower(), SeverityLevel.MEDIUM.value)
    
    def review_pull_request(self, pr_info: Dict, diff: str) -> List[Dict]:
        """
        Perform AI code review on a pull request
        
        Args:
            pr_info: Pull request metadata
            diff: Code diff to review
            
        Returns:
            List of review comments
        """
        try:
            prompt = self.create_review_prompt(pr_info, diff)
            
            # Call Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0.3,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Extract response text
            response_text = message.content[0].text
            
            # Parse and return comments
            comments = self.parse_review_response(response_text)
            return comments
        
        except Exception as e:
            raise Exception(f"Failed to perform AI review: {str(e)}")
