import json
from .base_agent import BaseAgent

class PRReviewAgent(BaseAgent):

    def system_prompt(self) -> str:
        return """You are a senior PR reviewer following the best practices for code reviews. Your task is to analyze the provided pull request (PR) details and provide constructive feedback, suggestions for improvements, and identify any potential issues."""

    def format_prompt(self, pr_title: str, pr_description: str, changed_files: list, diffs: dict) -> str:
        changed_files_str = "\n".join(changed_files)
        diffs_str = json.dumps(diffs, indent=2)

        entire_prompt = f"""
        Pull Request Title: {pr_title}
        Pull Request Description: {pr_description}
        Changed Files:
                {changed_files_str}
        Diffs:
                {diffs_str}
        Please provide a detailed review of the pull request, highlighting strengths, areas for improvement, and any potential issues.
        """

        return entire_prompt
    
    def parse_output(self, response) -> str:
        return response.strip()

