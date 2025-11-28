import os
from typing import Dict, Optional
from agents.pr_review_agent import PRReviewAgent
from services.llm_services import get_google_genai_llm
from tools.pr_tools import GitHubPRTools


class PRReviewWorkflow:
    """Workflow for reviewing GitHub pull requests using AI."""
    
    def __init__(self, github_token: str):
        """
        Initialize the PR review workflow.
        
        Args:
            github_token: GitHub personal access token for API access
        """
        self.gh_tools = GitHubPRTools(github_token)
        self.llm = get_google_genai_llm()
        self.review_agent = PRReviewAgent(
            name="PR Reviewer",
            llm=self.llm
        )
    
    def process_pr(self, repo_full_name: str, pr_number: int) -> Optional[str]:
        """
        Process a pull request: fetch details, analyze with AI, and post review.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            
        Returns:
            Review text if successful, None otherwise
        """
        print(f"Starting PR review for {repo_full_name} #{pr_number}")
        
        # Fetch PR details
        pr_details = self.gh_tools.get_pr_details(repo_full_name, pr_number)
        if not pr_details:
            print("Failed to fetch PR details")
            return None
        
        pr_title = pr_details.get("title", "")
        pr_description = pr_details.get("body", "")
        
        print(f"PR Title: {pr_title}")
        
        # Fetch changed files
        pr_files = self.gh_tools.get_pr_files(repo_full_name, pr_number)
        if not pr_files:
            print("No files found in PR")
            return None
        
        changed_files = [f["filename"] for f in pr_files]
        print(f"Changed files: {len(changed_files)} files")
        
        # Build diffs dictionary with file-level information
        diffs = {}
        for file in pr_files:
            filename = file["filename"]
            diffs[filename] = {
                "status": file.get("status", ""),
                "additions": file.get("additions", 0),
                "deletions": file.get("deletions", 0),
                "changes": file.get("changes", 0),
                "patch": file.get("patch", "")
            }
        
        # Get AI review
        print("Generating AI review...")
        try:
            review_text = self.review_agent.run(
                pr_title=pr_title,
                pr_description=pr_description,
                changed_files=changed_files,
                diffs=diffs
            )
            
            print("Review generated successfully")
            
            # Post review as a comment
            success = self.gh_tools.post_review_comment(
                repo_full_name=repo_full_name,
                pr_number=pr_number,
                body=f"## 🤖 AI Code Review\n\n{review_text}"
            )
            
            if success:
                print(f"Successfully posted review on PR #{pr_number}")
                return review_text
            else:
                print("Failed to post review comment")
                return None
                
        except Exception as e:
            print(f"Error during review generation: {e}")
            return None
    
    def review_pr_with_detailed_feedback(self, repo_full_name: str, pr_number: int, 
                                        event_type: str = "COMMENT") -> bool:
        """
        Process a pull request with detailed review using GitHub's review API.
        
        Args:
            repo_full_name: Full repository name (e.g., 'owner/repo')
            pr_number: Pull request number
            event_type: Review event type (APPROVE, REQUEST_CHANGES, COMMENT)
            
        Returns:
            True if review was posted successfully, False otherwise
        """
        print(f"Starting detailed PR review for {repo_full_name} #{pr_number}")
        
        # Fetch PR details
        pr_details = self.gh_tools.get_pr_details(repo_full_name, pr_number)
        if not pr_details:
            print("Failed to fetch PR details")
            return False
        
        pr_title = pr_details.get("title", "")
        pr_description = pr_details.get("body", "")
        
        # Fetch changed files
        pr_files = self.gh_tools.get_pr_files(repo_full_name, pr_number)
        if not pr_files:
            print("No files found in PR")
            return False
        
        changed_files = [f["filename"] for f in pr_files]
        
        # Build diffs dictionary
        diffs = {}
        for file in pr_files:
            filename = file["filename"]
            diffs[filename] = {
                "status": file.get("status", ""),
                "additions": file.get("additions", 0),
                "deletions": file.get("deletions", 0),
                "changes": file.get("changes", 0),
                "patch": file.get("patch", "")
            }
        
        # Get AI review
        try:
            review_text = self.review_agent.run(
                pr_title=pr_title,
                pr_description=pr_description,
                changed_files=changed_files,
                diffs=diffs
            )
            
            # Create review
            success = self.gh_tools.create_review(
                repo_full_name=repo_full_name,
                pr_number=pr_number,
                body=f"## 🤖 AI Code Review\n\n{review_text}",
                event=event_type
            )
            
            return success
            
        except Exception as e:
            print(f"Error during detailed review: {e}")
            return False