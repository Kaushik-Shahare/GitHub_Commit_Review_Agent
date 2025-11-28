import os
import requests
from typing import Dict, List, Optional

def get_file_content(path):
    """
    Read and return the content of a file given its path.
    """
    with open(path, 'r') as f:
        return f.read()


class GitHubPRTools:
    """Tools for interacting with GitHub Pull Requests API."""
    
    def __init__(self, token: str):
        """
        Initialize GitHub PR tools with authentication token.
        
        Args:
            token: GitHub personal access token
        """
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"
    
    def get_pr_details(self, repo_full_name: str, pr_number: int) -> Optional[Dict]:
        """
        Fetch pull request details from GitHub.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            
        Returns:
            Dictionary containing PR details or None if request fails
        """
        url = f"{self.base_url}/repos/{repo_full_name}/pulls/{pr_number}"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching PR details: {e}")
            return None
    
    def get_pr_files(self, repo_full_name: str, pr_number: int) -> List[Dict]:
        """
        Fetch the list of files changed in a pull request.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            
        Returns:
            List of dictionaries containing file change information
        """
        url = f"{self.base_url}/repos/{repo_full_name}/pulls/{pr_number}/files"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching PR files: {e}")
            return []
    
    def get_pr_diff(self, repo_full_name: str, pr_number: int) -> Optional[str]:
        """
        Fetch the unified diff for a pull request.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            
        Returns:
            Unified diff as a string or None if request fails
        """
        url = f"{self.base_url}/repos/{repo_full_name}/pulls/{pr_number}"
        headers = {
            **self.headers,
            "Accept": "application/vnd.github.v3.diff"
        }
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching PR diff: {e}")
            return None
    
    def post_review_comment(self, repo_full_name: str, pr_number: int, body: str) -> bool:
        """
        Post a review comment on a pull request.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            body: Comment body text
            
        Returns:
            True if comment was posted successfully, False otherwise
        """
        url = f"{self.base_url}/repos/{repo_full_name}/issues/{pr_number}/comments"
        
        payload = {
            "body": body
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            print(f"Successfully posted review comment on PR #{pr_number}")
            return True
        except requests.RequestException as e:
            print(f"Error posting review comment: {e}")
            return False
    
    def create_review(self, repo_full_name: str, pr_number: int, body: str, 
                     event: str = "COMMENT", comments: List[Dict] = None) -> bool:
        """
        Create a review on a pull request with optional inline comments.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            body: Review summary comment
            event: Review event type (APPROVE, REQUEST_CHANGES, COMMENT)
            comments: List of inline comments with path, position, and body
            
        Returns:
            True if review was created successfully, False otherwise
        """
        url = f"{self.base_url}/repos/{repo_full_name}/pulls/{pr_number}/reviews"
        
        payload = {
            "body": body,
            "event": event
        }
        
        if comments:
            payload["comments"] = comments
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            print(f"Successfully created review on PR #{pr_number}")
            return True
        except requests.RequestException as e:
            print(f"Error creating review: {e}")
            return False
