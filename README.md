# 🧙‍♂️ CodeSage - AI-Powered Code Review Tool

<div align="center">

![CodeSage Banner](https://img.shields.io/badge/CodeSage-AI%20Code%20Review-6366f1?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEyIDJMMiA3TDEyIDEyTDIyIDdMMTIgMloiIGZpbGw9IiM2MzY2ZjEiLz4KPHBhdGggZD0iTTIgMTdMMTIgMjJMMjIgMTdNMiAxMkwxMiAxN0wyMiAxMiIgc3Ryb2tlPSIjNjM2NmYxIiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPgo8L3N2Zz4=)

**Automated AI-powered code reviews for your GitHub pull requests**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![Gemini](https://img.shields.io/badge/Gemini-1.5%20Flash-purple.svg)](https://ai.google.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## ✨ Features

- 🤖 **AI-Powered Reviews**: Leverages Google Gemini 1.5 Flash for intelligent code analysis (FREE!)
- 🔍 **Multi-Category Analysis**: Detects bugs, security issues, performance problems, style issues, and more
- 📊 **Severity Levels**: Categorizes issues from critical to informational
- 🎯 **GitHub Integration**: Seamlessly integrates with GitHub PRs via webhooks
- 🎨 **Beautiful Dashboard**: Modern, responsive UI with dark mode
- ⚡ **Fast & Lightweight**: Built with FastAPI and SQLite - no complex setup required
- 🚀 **Easy Deployment**: One-click deploy to Railway

## 🎯 Review Categories

CodeSage analyzes your code across multiple dimensions:

| Category | Description |
|----------|-------------|
| 🐛 **Bugs** | Logic errors, potential crashes, edge cases |
| 🔒 **Security** | Vulnerabilities, injection risks, data exposure |
| ⚡ **Performance** | Inefficient algorithms, memory leaks |
| 🎨 **Style** | Code formatting, naming conventions |
| 📚 **Best Practices** | Design patterns, maintainability |
| 📝 **Documentation** | Missing comments, unclear code |

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- GitHub Personal Access Token
- Google Gemini API Key (FREE at ai.google.dev)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/CodeSage.git
cd CodeSage
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```env
GITHUB_TOKEN=your_github_personal_access_token
GEMINI_API_KEY=your_gemini_api_key
WEBHOOK_SECRET=your_random_secret_string
```

4. **Run the application**
```bash
python -m app.main
```

The app will be available at `http://localhost:8000`

## 📖 Usage

### Manual Review

1. Navigate to the dashboard
2. Click "New Review"
3. Enter the repository name (e.g., `facebook/react`)
4. Enter the PR number
5. Click "Start Review"

### Automated Reviews via Webhook

1. Go to your GitHub repository settings
2. Navigate to **Webhooks** → **Add webhook**
3. Set the payload URL to: `https://your-domain.com/api/webhook/github`
4. Set content type to: `application/json`
5. Set the secret to your `WEBHOOK_SECRET`
6. Select **Pull requests** events
7. Save the webhook

Now CodeSage will automatically review all new and updated PRs!

## 🏗️ Architecture

```
┌─────────────┐
│   GitHub    │
│     PR      │
└──────┬──────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│   FastAPI   │─────▶│  Gemini AI   │
│   Backend   │      │   (Google)   │
└──────┬──────┘      └──────────────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│   SQLite    │      │   Jinja2     │
│  Database   │      │  Templates   │
└─────────────┘      └──────────────┘
```

## 📁 Project Structure

```
CodeSage/
├── app/
│   ├── main.py              # FastAPI application
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database configuration
│   ├── github_service.py    # GitHub API integration
│   ├── review_service.py    # AI review logic
│   └── templates/           # HTML templates
├── static/
│   ├── css/style.css        # Styling
│   └── js/main.js           # JavaScript
├── tests/
│   └── test_review.py       # Unit tests
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard homepage |
| `/review/{id}` | GET | View review details |
| `/api/review` | POST | Create new review |
| `/api/webhook/github` | POST | GitHub webhook handler |
| `/api/reviews` | GET | List all reviews |
| `/health` | GET | Health check |

## 🎨 Screenshots

### Dashboard
![Dashboard](https://via.placeholder.com/800x400/0f172a/6366f1?text=CodeSage+Dashboard)

### Review Details
![Review Details](https://via.placeholder.com/800x400/0f172a/6366f1?text=Review+Details)

## 🚀 Deployment

### Deploy to Railway

1. Click the button below:

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new)

2. Add environment variables:
   - `GITHUB_TOKEN`
   - `GEMINI_API_KEY`
   - `WEBHOOK_SECRET`

3. Deploy!

### Manual Deployment

```bash
# Build and run with uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 🧪 Testing

Run the test suite:

```bash
pytest tests/ -v
```

## 🛠️ Development

### Setup Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run in development mode
python -m app.main
```

### Code Style

This project follows PEP 8 guidelines. Format your code with:

```bash
black app/
```

## 📝 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GITHUB_TOKEN` | GitHub Personal Access Token | Yes |
| `GEMINI_API_KEY` | Google Gemini API Key | Yes |
| `WEBHOOK_SECRET` | Secret for GitHub webhook validation | Yes |
| `DATABASE_URL` | SQLite database path | No (default: `sqlite:///./codesage.db`) |
| `DEBUG` | Enable debug mode | No (default: `True`) |
| `HOST` | Server host | No (default: `0.0.0.0`) |
| `PORT` | Server port | No (default: `8000`) |

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [Google Gemini](https://ai.google.dev/) - AI-powered code analysis (FREE!)
- [PyGithub](https://pygithub.readthedocs.io/) - GitHub API wrapper
- [SQLAlchemy](https://www.sqlalchemy.org/) - Database ORM

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

<div align="center">

**Made with ❤️ and 🤖 AI**

[Report Bug](https://github.com/yourusername/CodeSage/issues) · [Request Feature](https://github.com/yourusername/CodeSage/issues)

</div>
