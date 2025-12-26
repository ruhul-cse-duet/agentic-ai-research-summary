# Contributing to Agentic AI Research Summary

First off, thank you for considering contributing to this project! It's people like you that make this project better for everyone.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Style Guidelines](#style-guidelines)
- [Commit Messages](#commit-messages)

## Code of Conduct

This project adheres to a Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

### Our Standards

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce** the issue
- **Expected vs actual behavior**
- **Environment details** (OS, Python version, etc.)
- **Error messages and logs**

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear title and description**
- **Use case** - why this enhancement would be useful
- **Proposed implementation** (if you have one)
- **Alternative solutions** you've considered

### Pull Requests

1. Fork the repository
2. Create your feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Development Setup

### 1. Fork and Clone

```bash
git clone https://github.com/yourusername/agentic-ai-research-summary.git
cd agentic-ai-research-summary
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Production dependencies
make install

# Development dependencies
make dev-install
```

### 4. Setup Environment

```bash
make setup
# Edit .env with your configuration
```

### 5. Install Pre-commit Hooks

```bash
make pre-commit-install
```

## Pull Request Process

### Before Submitting

1. **Update documentation** if you changed functionality
2. **Add tests** for new features
3. **Run tests** locally: `make test`
4. **Run linters**: `make lint`
5. **Format code**: `make format`
6. **Update CHANGELOG** if applicable

### Submitting PR

1. **Create descriptive title**
   - ✅ Good: "Add async processing for scraper agent"
   - ❌ Bad: "Fix stuff"

2. **Provide detailed description**
   - What changes were made
   - Why changes were needed
   - How to test the changes

3. **Link related issues**
   - "Fixes #123" or "Relates to #456"

4. **Request review**
   - Tag relevant maintainers

### After Submitting

- **Respond to feedback** promptly
- **Update PR** based on review comments
- **Keep PR focused** - one feature/fix per PR
- **Rebase if needed** to keep history clean

## Style Guidelines

### Python Code Style

We follow PEP 8 with some modifications:

```python
# Good
def process_document(text: str, max_length: int = 1000) -> str:
    """
    Process document text with length limit.
    
    Args:
        text: Input text to process
        max_length: Maximum allowed length
        
    Returns:
        Processed text string
    """
    return text[:max_length].strip()


# Bad
def processDoc(txt,maxLen=1000):
    return txt[:maxLen].strip()
```

### Code Quality Checklist

- [ ] Follows PEP 8 style guide
- [ ] Uses type hints
- [ ] Has docstrings (Google style)
- [ ] Includes error handling
- [ ] Has unit tests
- [ ] Passes all linters
- [ ] No hardcoded values
- [ ] Uses logging instead of print
- [ ] Comments explain "why" not "what"

### Documentation Style

- Use Markdown for documentation
- Include code examples
- Keep language simple and clear
- Add screenshots where helpful

## Commit Messages

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Examples

```
feat(agents): add async processing to scraper agent

Implemented async/await pattern for concurrent scraping
of multiple URLs, reducing total processing time by 60%.

Closes #123
```

```
fix(llm): handle timeout errors gracefully

Added retry logic with exponential backoff for Ollama
connection timeouts.

Fixes #456
```

## Testing

### Writing Tests

```python
import pytest
from agents.cleaner_agent import clean_text

def test_clean_text_removes_whitespace():
    """Test that excessive whitespace is removed."""
    input_text = "Hello    world  \n\n  test"
    expected = "Hello world test"
    assert clean_text(input_text) == expected

def test_clean_text_handles_empty_input():
    """Test handling of empty input."""
    assert clean_text("") == ""
    assert clean_text(None) == ""
```

### Running Tests

```bash
# All tests
make test

# With coverage
make test-cov

# Specific test
pytest tests/test_agents.py::test_clean_text
```

## Project Structure

```
agents/          # Agent implementations
services/        # Core services (LLM, embeddings)
routes/          # Flask routes and API
config/          # Configuration management
utils/           # Utility functions
tests/           # Test files
docs/            # Documentation
```

## Questions?

- Open an issue for questions
- Join our Discord/Slack (if applicable)
- Email maintainers

## Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing! 🎉
