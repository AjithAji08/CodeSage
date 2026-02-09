"""FastAPI main application"""

from fastapi import FastAPI, Request, Depends, HTTPException, Header
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
import hmac
import hashlib
import os

from app.database import get_db, init_db
from app.models import Review, ReviewComment, SeverityLevel, ReviewCategory
from app.github_service import GitHubService
from app.review_service import ReviewService

# Initialize FastAPI app
app = FastAPI(
    title="CodeSage",
    description="AI-Powered Code Review Tool",
    version="0.1.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="app/templates")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    init_db()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    """Home page showing recent reviews"""
    reviews = db.query(Review).order_by(Review.created_at.desc()).limit(20).all()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "reviews": reviews}
    )


@app.get("/review/{review_id}", response_class=HTMLResponse)
async def view_review(review_id: int, request: Request, db: Session = Depends(get_db)):
    """View detailed review page"""
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Group comments by severity
    comments_by_severity = {
        "critical": [],
        "high": [],
        "medium": [],
        "low": [],
        "info": []
    }
    
    for comment in review.comments:
        comments_by_severity[comment.severity.value].append(comment)
    
    # Count by category
    category_counts = {}
    for comment in review.comments:
        cat = comment.category.value
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    return templates.TemplateResponse(
        "review.html",
        {
            "request": request,
            "review": review,
            "comments_by_severity": comments_by_severity,
            "category_counts": category_counts,
            "total_comments": len(review.comments)
        }
    )


@app.post("/api/review")
async def create_review(
    repo_full_name: str,
    pr_number: int,
    db: Session = Depends(get_db)
):
    """
    Create a new code review for a pull request
    
    Args:
        repo_full_name: Repository name (e.g., 'owner/repo')
        pr_number: Pull request number
    """
    try:
        # Initialize services
        github_service = GitHubService()
        review_service = ReviewService()
        
        # Get PR information
        pr_info = github_service.get_pr_info(repo_full_name, pr_number)
        
        # Create review record
        review = Review(
            repo_full_name=repo_full_name,
            pr_number=pr_number,
            pr_title=pr_info['title'],
            pr_author=pr_info['author'],
            pr_url=pr_info['url'],
            status="pending"
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        
        # Get PR diff
        diff = github_service.get_pr_diff(repo_full_name, pr_number)
        
        # Perform AI review
        comments_data = review_service.review_pull_request(pr_info, diff)
        
        # Save review comments
        for comment_data in comments_data:
            comment = ReviewComment(
                review_id=review.id,
                file_path=comment_data['file_path'],
                line_number=comment_data.get('line_number'),
                category=ReviewCategory(comment_data['category']),
                severity=SeverityLevel(comment_data['severity']),
                title=comment_data['title'],
                description=comment_data['description'],
                suggestion=comment_data.get('suggestion', ''),
                code_snippet=comment_data.get('code_snippet', '')
            )
            db.add(comment)
        
        # Update review status
        review.status = "completed"
        review.completed_at = datetime.utcnow()
        db.commit()
        
        return {
            "success": True,
            "review_id": review.id,
            "message": f"Review completed with {len(comments_data)} comments",
            "url": f"/review/{review.id}"
        }
    
    except Exception as e:
        # Mark review as failed if it exists
        if 'review' in locals():
            review.status = "failed"
            db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/webhook/github")
async def github_webhook(
    request: Request,
    x_hub_signature_256: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    GitHub webhook endpoint for automatic PR reviews
    
    Triggers on pull_request events (opened, synchronize)
    """
    try:
        # Get request body
        body = await request.body()
        
        # Verify webhook signature
        webhook_secret = os.getenv("WEBHOOK_SECRET")
        if webhook_secret and x_hub_signature_256:
            expected_signature = "sha256=" + hmac.new(
                webhook_secret.encode(),
                body,
                hashlib.sha256
            ).hexdigest()
            
            if not hmac.compare_digest(expected_signature, x_hub_signature_256):
                raise HTTPException(status_code=403, detail="Invalid signature")
        
        # Parse payload
        import json
        payload = json.loads(body)
        
        # Check if it's a pull request event
        if "pull_request" not in payload:
            return {"message": "Not a pull request event"}
        
        action = payload.get("action")
        
        # Only trigger on opened or synchronized PRs
        if action not in ["opened", "synchronize"]:
            return {"message": f"Ignoring action: {action}"}
        
        # Extract PR details
        pr = payload["pull_request"]
        repo_full_name = payload["repository"]["full_name"]
        pr_number = pr["number"]
        
        # Trigger review asynchronously (in a real app, use background tasks)
        # For now, we'll just create the review record
        github_service = GitHubService()
        review_service = ReviewService()
        
        pr_info = github_service.get_pr_info(repo_full_name, pr_number)
        
        # Create review record
        review = Review(
            repo_full_name=repo_full_name,
            pr_number=pr_number,
            pr_title=pr_info['title'],
            pr_author=pr_info['author'],
            pr_url=pr_info['url'],
            status="pending"
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        
        # Get diff and perform review
        diff = github_service.get_pr_diff(repo_full_name, pr_number)
        comments_data = review_service.review_pull_request(pr_info, diff)
        
        # Save comments
        for comment_data in comments_data:
            comment = ReviewComment(
                review_id=review.id,
                file_path=comment_data['file_path'],
                line_number=comment_data.get('line_number'),
                category=ReviewCategory(comment_data['category']),
                severity=SeverityLevel(comment_data['severity']),
                title=comment_data['title'],
                description=comment_data['description'],
                suggestion=comment_data.get('suggestion', ''),
                code_snippet=comment_data.get('code_snippet', '')
            )
            db.add(comment)
        
        review.status = "completed"
        review.completed_at = datetime.utcnow()
        db.commit()
        
        return {
            "success": True,
            "review_id": review.id,
            "message": "Review completed"
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@app.get("/api/reviews")
async def list_reviews(db: Session = Depends(get_db)):
    """List all reviews"""
    reviews = db.query(Review).order_by(Review.created_at.desc()).all()
    
    return {
        "reviews": [
            {
                "id": r.id,
                "repo": r.repo_full_name,
                "pr_number": r.pr_number,
                "pr_title": r.pr_title,
                "author": r.pr_author,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
                "comments_count": len(r.comments)
            }
            for r in reviews
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "CodeSage"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "True") == "True"
    )
