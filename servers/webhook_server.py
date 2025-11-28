from fastapi import FastAPI, Request, HTTPException, Header, BackgroundTasks
import hmac
import hashlib
import os
from dotenv import load_dotenv
from workflows.pr_review import PRReviewWorkflow

load_dotenv()

app = FastAPI()

# Initialize PR Review Workflow
github_token = os.environ.get("GITHUB_TOKEN", "")
pr_workflow = None
if not github_token:
    print("Warning: GITHUB_TOKEN not set. PR review functionality will not work.")
else:
    pr_workflow = PRReviewWorkflow(github_token)


# Function to verify the signature (recommended for security)
def verify_signature(payload_body: bytes, secret_token: str, signature_header: str):
    """Verify that the payload was sent from GitHub by validating SHA256."""
    if not signature_header:
        raise HTTPException(status_code=403, detail="x-hub-signature-256 header is missing!")
    
    hash_object = hmac.new(secret_token.encode('utf-8'), msg=payload_body, digestmod=hashlib.sha256)
    expected_signature = "sha256=" + hash_object.hexdigest()
    
    if not hmac.compare_digest(expected_signature, signature_header):
        raise HTTPException(status_code=403, detail="Request signatures didn't match!")


def process_pr_review(repo_name: str, pr_number: int):
    """Background task to process PR review."""
    if pr_workflow:
        try:
            pr_workflow.process_pr(repo_name, pr_number)
        except Exception as e:
            print(f"Error processing PR review: {e}")
    else:
        print("PR workflow not initialized. Skipping review.")


@app.post("/")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(None),
    x_hub_signature_256: str = Header(None)
):
    payload_body = await request.body()

    webhook_secret = os.environ.get("GIT_SECRET_TOKEN", "")

    if webhook_secret:
        verify_signature(payload_body, webhook_secret, x_hub_signature_256)
    else:
        print("Warning: No webhook secret set; skipping signature verification.")

    payload = await request.json()

    if x_github_event == "pull_request":
        action = payload.get("action")
        pr_number = payload.get("number")
        repo_name = payload.get("repository", {}).get("full_name")

        print(f"Received pull request event: Action={action}, PR Number={pr_number}, Repository={repo_name}")

        if action in ["opened", "reopened", "synchronize"]:
            print(f"Pull request #{pr_number} in {repo_name} was {action}.")
            
            # Trigger PR review in background
            background_tasks.add_task(process_pr_review, repo_name, pr_number)
            
            return {
                "status": "success",
                "message": f"PR review initiated for #{pr_number}",
                "pr_number": pr_number,
                "repository": repo_name
            }

    elif x_github_event == "push":
        ref = payload.get("ref")
        commits = payload.get("commits", [])
        repo_name = payload.get("repository", {}).get("full_name")

        print(f"Received push event: Ref={ref}, Commits={len(commits)}, Repository={repo_name}")

    elif x_github_event == "ping":
        print("Received ping event from GitHub.")
        return {"status": "success", "message": "Webhook is configured correctly"}
    
    return {"status": "received"}
