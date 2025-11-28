# GitHub PR Review Agent

An AI-powered GitHub Pull Request review agent that automatically analyzes and provides constructive feedback on pull requests using Google's Generative AI.

## Features

- Automatic PR review when PRs are opened, reopened, or updated
- AI-powered code analysis using Google's Gemini model
- Detailed review comments posted directly on GitHub PRs
- Secure webhook verification with HMAC SHA256
- Asynchronous processing for better performance
- Comprehensive code diff analysis

## Architecture

```
GitCommitReviewAgent/
├── agents/
│   ├── base_agent.py          # Base agent class
│   └── pr_review_agent.py     # PR review agent implementation
├── servers/
│   └── webhook_server.py      # FastAPI webhook server
├── services/
│   └── llm_services.py        # LLM service configuration
├── tools/
│   └── pr_tools.py            # GitHub API integration tools
├── workflows/
│   └── pr_review.py           # PR review workflow orchestration
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
└── .env.example              # Environment variables template
```

## Setup

### 1. Prerequisites

- Python 3.8 or higher
- GitHub account with repository access
- Google Cloud account with Generative AI API access

### 2. Installation

```bash
# Clone the repository
git clone https://github.com/Kaushik-Shahare/GitHub_Commit_Review_Agent
cd GitCommitReviewAgent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# GitHub Personal Access Token with repo permissions
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx

# GitHub Webhook Secret (set this when creating the webhook)
GIT_SECRET_TOKEN=your_secret_here

# Google Generative AI API Key
GOOGLE_GENAI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxx

# Server settings (optional)
HOST=0.0.0.0
PORT=8000
```

## Usage

### Running the Server

```bash
# Make sure your virtual environment is activated
python main.py
```

The server will start on `http://0.0.0.0:8000` by default.

### Setting Up GitHub Webhook

1. Go to your GitHub repository
2. Navigate to Settings → Webhooks → Add webhook
3. Configure the webhook:
   - **Payload URL**: `http://your-server-url:8000/` (use ngrok for local testing)
   - **Content type**: `application/json`
   - **Secret**: Same value as `GIT_SECRET_TOKEN` in your `.env`
   - **Events**: Select "Pull requests"
4. Click "Add webhook"

### Testing Locally with ngrok

For local testing, use ngrok to create a public URL:

```bash
# Install ngrok
brew install ngrok  # macOS
# or download from https://ngrok.com/

# Start ngrok
ngrok http 8000

# Use the ngrok URL (e.g., https://xxxx.ngrok.io) as your webhook URL
```

## How It Works

1. **Webhook Reception**: GitHub sends a webhook event when a PR is opened, reopened, or synchronized
2. **Event Processing**: The webhook server validates the request and extracts PR details
3. **Data Fetching**: The workflow fetches PR metadata, changed files, and diffs from GitHub API
4. **AI Analysis**: The PR Review Agent analyzes the code changes using Google's Gemini model
5. **Review Posting**: The generated review is posted as a comment on the GitHub PR

## Customization

### Modifying Review Criteria

Edit `agents/pr_review_agent.py` to customize the review behavior:

```python
def system_prompt(self) -> str:
    return """Your custom review instructions here..."""
```

### Changing the AI Model

Edit `services/llm_services.py` to use a different model:

```python
def get_google_genai_llm():
    llm = ChatGoogleGenerativeAI(
        api_key=os.getenv("GOOGLE_GENAI_API_KEY", ""),
        model="gemini-2.0-flash"  # Change model here
    )
    return llm
```

### Adding Review Types

You can modify the workflow to use different review event types:

- `COMMENT`: General feedback (default)
- `APPROVE`: Approve the PR
- `REQUEST_CHANGES`: Request changes before merging

## Troubleshooting

### Webhook Not Triggering

- Verify webhook URL is correct and accessible
- Check webhook secret matches `.env` configuration
- Review GitHub webhook delivery logs

### Review Not Posting

- Verify `GITHUB_TOKEN` has correct permissions
- Check server logs for error messages
- Ensure the token hasn't expired

### AI Review Fails

- Verify `GOOGLE_GENAI_API_KEY` is valid
- Check API quota limits
- Review error logs for specific issues

## Security Considerations

- **Never commit `.env` file** to version control
- Use strong webhook secrets
- Rotate API keys regularly
- Consider rate limiting for production use
- Use HTTPS for webhook endpoints

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source. Please check the LICENSE file for details.

## Support

For issues and questions:

- Open an issue on GitHub
- Check existing documentation
- Review error logs for debugging

---

Built with using FastAPI, LangChain, and Google Generative AI
