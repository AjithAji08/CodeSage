"""GitHub API integration service"""

from github import Github, GithubException
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class GitHubService:
    """Service for interacting with GitHub API"""
    
    def __init__(self, token: Optional[str] = None):
        """Initialize GitHub client with token"""
        self.token = token or os.getenv("GITHUB_TOKEN")
        if not self.token:
            raise ValueError("GitHub token is required")
        self.client = Github(self.token)
    
    def get_pull_request(self, repo_full_name: str, pr_number: int):
        """
        Get pull request details
        
        Args:
            repo_full_name: Repository name in format 'owner/repo'
            pr_number: Pull request number
            
        Returns:
            Pull request object
        """
        try:
            repo = self.client.get_repo(repo_full_name)
            pr = repo.get_pull(pr_number)
            return pr
        except GithubException as e:
            raise Exception(f"Failed to fetch PR: {str(e)}")
    
    def get_pr_files(self, repo_full_name: str, pr_number: int) -> List[Dict]:
        """
        Get all files changed in a pull request
        
        Args:
            repo_full_name: Repository name in format 'owner/repo'
            pr_number: Pull request number
            
        Returns:
            List of file details with changes
        """
        try:
            pr = self.get_pull_request(repo_full_name, pr_number)
            files = []
            
            for file in pr.get_files():
                files.append({
                    "filename": file.filename,
                    "status": file.status,  # added, removed, modified
                    "additions": file.additions,
                    "deletions": file.deletions,
                    "changes": file.changes,
                    "patch": file.patch if hasattr(file, 'patch') else None,
                    "raw_url": file.raw_url,
                    "blob_url": file.blob_url
                })
            
            return files
        except GithubException as e:
            raise Exception(f"Failed to fetch PR files: {str(e)}")
    
    def get_pr_diff(self, repo_full_name: str, pr_number: int) -> str:
        """
        Get the full diff for a pull request
        
        Args:
            repo_full_name: Repository name in format 'owner/repo'
            pr_number: Pull request number
            
        Returns:
            Diff string
        """
        try:
            pr = self.get_pull_request(repo_full_name, pr_number)
            files = self.get_pr_files(repo_full_name, pr_number)
            
            diff_text = f"# Pull Request #{pr_number}: {pr.title}\n\n"
            diff_text += f"Author: {pr.user.login}\n"
            diff_text += f"Files changed: {len(files)}\n\n"
            
            for file in files:
                diff_text += f"\n## File: {file['filename']}\n"
                diff_text += f"Status: {file['status']}\n"
                diff_text += f"Changes: +{file['additions']} -{file['deletions']}\n\n"
                
                if file['patch']:
                    diff_text += "```diff\n"
                    diff_text += file['patch']
                    diff_text += "\n```\n\n"
            
            return diff_text
        except GithubException as e:
            raise Exception(f"Failed to fetch PR diff: {str(e)}")
    
    def get_pr_info(self, repo_full_name: str, pr_number: int) -> Dict:
        """
        Get pull request metadata
        
        Args:
            repo_full_name: Repository name in format 'owner/repo'
            pr_number: Pull request number
            
        Returns:
            Dictionary with PR information
        """
        try:
            pr = self.get_pull_request(repo_full_name, pr_number)
            
            return {
                "number": pr.number,
                "title": pr.title,
                "description": pr.body or "",
                "author": pr.user.login,
                "state": pr.state,
                "url": pr.html_url,
                "created_at": pr.created_at.isoformat(),
                "updated_at": pr.updated_at.isoformat(),
                "base_branch": pr.base.ref,
                "head_branch": pr.head.ref,
                "commits": pr.commits,
                "additions": pr.additions,
                "deletions": pr.deletions,
                "changed_files": pr.changed_files
            }
        except GithubException as e:
            raise Exception(f"Failed to fetch PR info: {str(e)}")
