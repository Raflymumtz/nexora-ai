# Contributing to Nexora AI

Thank you for your interest in contributing to Nexora AI! This document provides guidelines and instructions for contributing.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for all contributors.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, versions, etc.)
- Screenshots if applicable

### Suggesting Features

Feature requests are welcome! Please provide:
- Clear use case
- Expected behavior
- Why this would be useful
- Any implementation ideas

### Pull Requests

1. **Fork the repository**
   \`\`\`bash
   git clone https://github.com/yourusername/nexora-ai.git
   cd nexora-ai
   \`\`\`

2. **Create a feature branch**
   \`\`\`bash
   git checkout -b feature/your-feature-name
   \`\`\`

3. **Make your changes**
   - Write clear, documented code
   - Follow existing code style
   - Add tests for new features
   - Update documentation

4. **Run tests**
   \`\`\`bash
   # Backend
   cd apps/api && pytest
   
   # Frontend
   cd apps/web && npm test
   \`\`\`

5. **Commit your changes**
   
   We use [Conventional Commits](https://www.conventionalcommits.org/):
   
   \`\`\`bash
   git commit -m "feat: add amazing feature"
   git commit -m "fix: resolve issue with authentication"
   git commit -m "docs: update API documentation"
   \`\`\`
   
   Types:
   - `feat`: New feature
   - `fix`: Bug fix
   - `docs`: Documentation changes
   - `style`: Code style changes (formatting)
   - `refactor`: Code refactoring
   - `test`: Test additions/changes
   - `chore`: Build/tooling changes

6. **Push to your fork**
   \`\`\`bash
   git push origin feature/your-feature-name
   \`\`\`

7. **Open a Pull Request**
   - Provide a clear description
   - Reference any related issues
   - Include screenshots for UI changes

## Development Setup

See [README.md](README.md) for detailed setup instructions.

## Code Style

### Python (Backend)
- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use docstrings for functions and classes
- Run `ruff check .` before committing

### TypeScript (Frontend)
- Follow the existing ESLint configuration
- Use TypeScript strict mode
- Prefer functional components
- Use meaningful variable names
- Run `npm run lint` before committing

## Testing Guidelines

- Write tests for new features
- Maintain or improve code coverage
- Test edge cases
- Mock external services

### Backend Tests
\`\`\`bash
cd apps/api
pytest
pytest --cov=app
\`\`\`

### Frontend Tests
\`\`\`bash
cd apps/web
npm test
npm test -- --coverage
\`\`\`

## Documentation

- Update README.md for user-facing changes
- Add inline comments for complex logic
- Update API documentation
- Include examples where helpful

## Database Changes

When modifying database models:

1. Create a migration:
   \`\`\`bash
   cd apps/api
   alembic revision --autogenerate -m "description"
   \`\`\`

2. Review the generated migration
3. Test upgrade and downgrade
4. Include migration in your PR

## Questions?

Feel free to:
- Open an issue for discussion
- Join our community discussions
- Reach out to maintainers

Thank you for contributing to Nexora AI! 🎉
