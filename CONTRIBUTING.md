# Contributing to NeuralCore

Thank you for your interest in contributing! NeuralCore is built to solve real problems for AI Agent developers, and community contributions are essential.

## Getting Started

1. **Fork** the repository
2. **Clone** your fork: `git clone https://github.com/yourusername/neural-core.git`
3. **Install** in development mode: `pip install -e .`
4. **Run tests**: `python -m pytest tests/ -v`

## Pull Request Process

### Before You Submit

- [ ] Code passes all existing tests
- [ ] New tests are included for your changes
- [ ] Docstrings follow Google style
- [ ] README is updated if you changed public APIs

### Commit Message Format

We use a simple convention:
```
type: short description

Longer explanation if needed.
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`

Examples:
```
feat: add vector store backend option
fix: handle empty search results in recall
docs: update CLI usage examples
test: add edge cases for commitment expiry
```

### What We're Looking For

- **Bug fixes**: Priority #1
- **Performance improvements**: SQLite query optimization, indexing
- **New backends**: Redis, PostgreSQL, vector stores
- **Better dream logic**: LLM-based memory consolidation
- **CLI enhancements**: Better UX, colors, filters
- **Documentation**: Examples, tutorials, API docs

## Development Guidelines

### Code Style

- Follow PEP 8
- Use type hints for all public APIs
- Maximum line length: 100 characters
- Use `sqlite3` parameterized queries (no string concatenation)

### Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=neural_core --cov-report=term-missing
```

### Memory Management

- Always close database connections in tests
- Use `tmp_path` fixtures for isolated test databases
- Never hardcode file paths

## Reporting Issues

When filing a bug, include:
- Python version
- Operating system
- Minimal reproducible example
- Expected vs actual behavior

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
