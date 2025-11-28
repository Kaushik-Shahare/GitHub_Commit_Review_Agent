from fastapi import FastAPI, Request, HTTPException, Header
import hmac
import hashlib
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Function to verify the signature (recommended for security)
def verify_signature(payload_body: bytes, secret_token: str, signature_header: str):
    """Verify that the payload was sent from GitHub by validating SHA256."""
    if not signature_header:
        raise HTTPException(status_code=403, detail="x-hub-signature-256 header is missing!")
    
    hash_object = hmac.new(secret_token.encode('utf-8'), msg=payload_body, digestmod=hashlib.sha256)
    expected_signature = "sha256=" + hash_object.hexdigest()
    
    if not hmac.compare_digest(expected_signature, signature_header):
        raise HTTPException(status_code=403, detail="Request signatures didn't match!")

@app.post("/")
async def github_webhook(request: Request, x_github_event: str = Header(None), x_hub_signature_256: str = Header(None)):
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

        if action == "opened" or action == "reopened":
            print(f"Pull request #{pr_number} in {repo_name} was {action}.")

    elif x_github_event == "push":
        ref = payload.get("ref")
        commits = payload.get("commits", [])
        repo_name = payload.get("repository", {}).get("full_name")

        print(f"Received push event: Ref={ref}, Commits={len(commits)}, Repository={repo_name}")

    elif x_github_event == "ping":
        print("Received ping event from GitHub.")
