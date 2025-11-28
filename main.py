#!/usr/bin/env python3
"""
GitHub PR Review Agent - Main Entry Point

This script starts the FastAPI webhook server that listens for GitHub webhook events
and automatically reviews pull requests using AI.
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """Start the webhook server."""
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    
    print("=" * 60)
    print("GitHub PR Review Agent")
    print("=" * 60)
    print(f"Starting webhook server on {host}:{port}")
    print("Waiting for GitHub webhook events...")
    print("=" * 60)
    
    # Run the FastAPI application
    uvicorn.run(
        "servers.webhook_server:app",
        host=host,
        port=port,
        reload=os.environ.get("RELOAD", "false").lower() == "true",
        log_level="info"
    )

if __name__ == "__main__":
    main()