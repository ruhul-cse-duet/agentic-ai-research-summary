# 🤖 Agentic AI Research Summary System

A powerful multi-agent research assistant built with Flask and Ollama that automates web research, content extraction, and intelligent summarization using local LLMs.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-2.3.3-green)
![Ollama](https://img.shields.io/badge/Ollama-Latest-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🌟 Features

- **Multi-Agent Architecture**: Coordinated agents for search, scraping, cleaning, RAG, and summarization
- **Local LLM Integration**: Uses Ollama for privacy-focused AI generation
- **Vector Store RAG**: Semantic search with FAISS and Sentence Transformers
- **Robust Error Handling**: Comprehensive exception handling and retry mechanisms
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **Health Monitoring**: Built-in health checks and service validation
- **RESTful API**: Clean API design with proper status codes

## 📋 Table of Contents

- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Docker Deployment](#docker-deployment)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🏗️ Architecture

```
┌─────────────┐
│   User      │
└──────┬──────┘
       │
       ↓
┌─────────────────────────────────────┐
│     Flask Web Application           │
└─────────────┬───────────────────────┘
              │
              ↓
┌─────────────────────────────────────┐
│      Planner Agent (Orchestrator)   │
└─────────────┬───────────────────────┘
              │
    ┌─────────┴─────────┬─────────┬──────────┐
    │         │         │         │         │
    ↓         ↓         ↓         ↓         ↓
┌────────┐ ┌──────┐ ┌────────┐ ┌─────┐ ┌─────────┐
│ Search │ │Scrape│ │ Clean  │ │ RAG │ │ Summary │
│ Agent  │ │Agent │ │ Agent  │ │Agent│ │  Agent  │
└────────┘ └──────┘ └────────┘ └─────┘ └─────────┘
     │         │         │         │         │
     │         │         │         │         ↓
     │         │         │         │     ┌─────────┐
     │         │         │         │     │ Ollama  │
     │         │         │         │     │  LLM    │
     │         │         │         │     └─────────┘
     │         │         │         │
     ↓         ↓         ↓         ↓
┌─────────────────────────────────────┐
│         Vector Store (FAISS)        │
└─────────────────────────────────────┘
```

### Agent Pipeline

1. **Search Agent**: Queries SerpAPI for relevant URLs
2. **Scraper Agent**: Extracts content using newspaper3k and BeautifulSoup
3. **Cleaner Agent**: Normalizes and cleans extracted text
4. **RAG Agent**: Embeds content and stores in FAISS vector database
5. **Summary Agent**: Generates comprehensive summaries with Ollama

## 🔧 Prerequisites

- **Python**: 3.11 or higher
- **Ollama**: Latest version installed and running
- **SerpAPI Key**: For web searches (free tier available)
- **Docker** (optional): For containerized deployment
- **8GB RAM** minimum (16GB recommended for better performance)

## 📥 Installation

### Option 1: Local Installation

1. **Clone the repository**
```bash
git clone https://github.com/ruhul-cse-duet/agentic-ai-research-summary.git
cd agentic-ai-research-summary
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install and start Ollama**
```bash
# Download from https://ollama.ai
# Or use package manager

# Pull the model
ollama pull llama2:7b
# Or for better results (requires more resources)
ollama pull llama3:8b
```

5. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

6. **Run the application**
```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

### Option 2: Docker Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/agentic-ai-research-summary.git
cd agentic-ai-research-summary

# Copy and configure .env
cp .env.example .env
# Edit .env with your SERPAPI_KEY

# Start with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

## ⚙️ Configuration

Create a `.env` file in the project root:

```env
# Ollama Configuration
OLLAMA_MODEL=llama2:7b              # LLM model to use
OLLAMA_HOST=http://localhost:11434  # Ollama server URL
OLLAMA_TIMEOUT=120                  # Request timeout in seconds

# Search Configuration
MAX_ARTICLES=5                      # Maximum URLs to scrape
SERPAPI_KEY=your_key_here          # Get free key at serpapi.com

# Scraping Configuration
SCRAPING_TIMEOUT=10                 # Timeout per URL
MAX_RETRIES=3                       # Retry attempts

# Embedding Configuration
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# Flask Configuration
FLASK_DEBUG=False
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# Logging Configuration
LOG_LEVEL=INFO                      # DEBUG, INFO, WARNING, ERROR
```

### Get SerpAPI Key

1. Visit [SerpAPI](https://serpapi.com/)
2. Sign up for free account (100 searches/month)
3. Get your API key from dashboard
4. Add to `.env` file

## 🚀 Usage

### Web Interface

1. Start the application
2. Open browser to `http://localhost:5000`
3. Enter research topic (e.g., "machine learning in healthcare")
4. Click "Generate Summary"
5. Wait for multi-agent pipeline to complete
6. View structured research summary with citations

### API Usage

#### Health Check
```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "message": "All systems operational"
}
```

#### Research Request
```bash
curl -X POST http://localhost:5000/research \
  -d "topic=artificial intelligence ethics" \
  -H "Content-Type: application/x-www-form-urlencoded"
```

Response:
```json
{
  "summary": "...",
  "urls_found": 5,
  "docs_scraped": 4,
  "docs_processed": 4
}
```

### Python Usage

```python
from agents.planner_agent import PlannerAgent

# Initialize planner
planner = PlannerAgent(model="llama2:7b")

# Run research pipeline
results = planner.run("quantum computing applications")

# Access results
print(results["step_5_summary"])
print(f"Found {len(results['step_1_urls'])} URLs")
print(f"Scraped {len(results['step_2_scraped'])} articles")
```

## 🐳 Docker Deployment

### Architecture

The Docker setup includes two services:
- **Ollama Server**: Runs LLM inference
- **Flask App**: Web application and API

### Quick Start

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f research-app
docker-compose logs -f ollama

# Check service status
docker-compose ps

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

### Pull Additional Models

```bash
# Access Ollama container
docker exec -it ollama-server ollama pull llama3:8b

# Or from host (if Ollama CLI installed)
ollama pull llama3:8b
```

### Production Deployment

For production, modify `docker-compose.yml`:

```yaml
environment:
  - FLASK_DEBUG=False
  - LOG_LEVEL=WARNING
  - SECRET_KEY=generate-strong-secret-key  # Generate with: python -c "import secrets; print(secrets.token_hex(32))"
```

Add reverse proxy (nginx) and SSL certificates for HTTPS.

## 📁 Project Structure

```
agentic-ai-research-summary/
│
├── agents/                  # Multi-agent system
│   ├── __init__.py
│   ├── planner_agent.py    # Pipeline orchestrator
│   ├── search_agent.py     # SerpAPI integration
│   ├── scraper_agent.py    # Web scraping
│   ├── cleaner_agent.py    # Text preprocessing
│   ├── rag_agent.py        # Vector store operations
│   └── summary_agent.py    # LLM summarization
│
├── services/               # Core services
│   ├── llm_service.py     # Ollama LLM client
│   └── embedding_service.py # Vector embeddings
│
├── routes/                 # Flask routes
│   ├── research_routes.py # API endpoints
│   └── pipeline.py        # Pipeline utilities
│
├── config/                 # Configuration
│   └── settings.py        # Environment config
│
├── utils/                  # Utilities
│   ├── __init__.py
│   └── logger.py          # Logging setup
│
├── static/                 # Frontend assets
│   └── style.css
│
├── templates/              # HTML templates
│   └── index.html
│
├── app.py                  # Flask application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Container image
├── docker-compose.yml     # Multi-container setup
├── .env.example          # Environment template
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## 🔍 API Documentation

### Endpoints

#### `GET /`
Home page with web interface.

#### `POST /research`
Generate research summary.

**Request:**
- Method: POST
- Content-Type: application/x-www-form-urlencoded
- Body: `topic=your research topic`

**Response (200 OK):**
```json
{
  "summary": "Generated research summary with citations...",
  "urls_found": 5,
  "docs_scraped": 4,
  "docs_processed": 4
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "No topic provided. Please enter a research topic."
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "error": "An unexpected error occurred: ...",
  "summary": "Failed to generate research summary."
}
```

#### `GET /health`
Health check endpoint.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "message": "All systems operational"
}
```

**Response (503 Service Unavailable):**
```json
{
  "status": "unhealthy",
  "message": "Cannot connect to Ollama"
}
```

## 🐛 Troubleshooting

### Ollama Connection Issues

**Problem:** "Cannot connect to Ollama"

**Solutions:**
1. Check if Ollama is running:
```bash
# Check service status
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve
```

2. Verify model is downloaded:
```bash
ollama list
ollama pull llama2:7b
```

3. Check firewall settings (port 11434)

### SerpAPI Errors

**Problem:** "No URLs found"

**Solutions:**
1. Verify API key in `.env`
2. Check API quota: https://serpapi.com/dashboard
3. Try different search topic
4. Check internet connection

### Scraping Failures

**Problem:** "No content could be scraped"

**Solutions:**
1. URLs might require authentication
2. Websites blocking bots (403/429 errors)
3. Increase `SCRAPING_TIMEOUT` in `.env`
4. Check network connectivity

### Memory Issues

**Problem:** Application crashes or slow performance

**Solutions:**
1. Use smaller LLM model (llama2:7b instead of llama3:70b)
2. Reduce `MAX_ARTICLES` in `.env`
3. Increase system RAM or swap space
4. Close unnecessary applications

### Docker Issues

**Problem:** Container won't start

**Solutions:**
```bash
# Check logs
docker-compose logs

# Restart containers
docker-compose restart

# Rebuild from scratch
docker-compose down -v
docker-compose up -d --build

# Check disk space
docker system df
docker system prune -a
```

### Port Conflicts

**Problem:** "Port already in use"

**Solutions:**
1. Change port in `.env`:
```env
FLASK_PORT=5001  # Use different port
```

2. Kill process using port:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :5000
kill -9 <PID>
```

## 🔒 Security Best Practices

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Change default SECRET_KEY** in production
3. **Use environment variables** for sensitive data
4. **Keep dependencies updated**: `pip install --upgrade -r requirements.txt`
5. **Enable HTTPS** in production with SSL certificates
6. **Implement rate limiting** for API endpoints
7. **Validate and sanitize** all user inputs
8. **Regular security audits**: `pip audit`

## 🚀 Performance Optimization

### Model Selection

| Model | Size | Speed | Quality | RAM Required |
|-------|------|-------|---------|--------------|
| llama2:7b | 3.8GB | Fast | Good | 8GB |
| llama3:8b | 4.7GB | Medium | Better | 16GB |
| mixtral:8x7b | 26GB | Slow | Excellent | 32GB |

### Optimization Tips

1. **Use smaller embedding models** for faster processing
2. **Reduce MAX_ARTICLES** for quicker results
3. **Enable GPU acceleration** if available (CUDA)
4. **Use caching** for repeated queries
5. **Implement async processing** for large batches

### Scaling for Production

```python
# Use Gunicorn for production
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Or with more workers
gunicorn -w 8 --threads 2 -b 0.0.0.0:5000 app:app
```

## 📊 Monitoring

### Logging

Logs are written to console with configurable levels:

```env
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

View logs:
```bash
# Docker
docker-compose logs -f research-app

# Local
python app.py
```

### Health Checks

```bash
# Application health
curl http://localhost:5000/health

# Ollama health
curl http://localhost:11434/api/tags
```

## 🧪 Testing

### Unit Tests

```bash
# Run all tests
python -m pytest

# Run specific test
python -m pytest tests/test_agents.py

# With coverage
python -m pytest --cov=agents --cov-report=html
```

### Manual Testing

```bash
# Test individual agents
python agents/test_scraper.py
python agents/test_rag.py
python services/test_llm.py

# Test full pipeline
python routes/test_pipeline.py
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open Pull Request**

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run linting
flake8 .
black .
isort .

# Run tests
pytest
```

### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings
- Add tests for new features
- Update documentation

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) - Local LLM inference
- [SerpAPI](https://serpapi.com/) - Search API
- [FAISS](https://github.com/facebookresearch/faiss) - Vector similarity search
- [Sentence Transformers](https://www.sbert.net/) - Embeddings
- [Flask](https://flask.palletsprojects.com/) - Web framework

## 📧 Contact

For questions or support:
- Create an [issue](https://github.com/ruhul-cse-duet/agentic-ai-research-summary/issues)
- Email: ruhul.cse.duet@gmail.com


## 🗺️ Roadmap

- [ ] Add support for more LLM providers (OpenAI, Anthropic)
- [ ] Implement caching layer for faster repeated queries
- [ ] Add user authentication and session management
- [ ] Create CLI tool for command-line usage
- [ ] Support for multiple languages
- [ ] Export summaries to PDF/Word
- [ ] Real-time streaming responses
- [ ] Advanced analytics dashboard
- [ ] Integration with Slack/Discord

---

**Made with ❤️ using Flask and Ollama**
