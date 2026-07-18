# Contributing to AsunAI OS

Thank you for your interest in contributing to AsunAI OS! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

Please review our [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Run setup script** to initialize your development environment:
   ```bash
   make setup
   ```

## Development Workflow

### Setting Up Your Development Environment

```bash
# Install dependencies
make install

# Start Docker services (PostgreSQL, Redis, etc.)
make docker-up

# Run database migrations
make migrate
```

### Starting Development Servers

In separate terminals:

```bash
# Terminal 1: Start FastAPI server
make dev-api

# Terminal 2: Start Next.js server
make dev-web
```

Or use `make dev` to start all services.

## Code Standards

### Python

- Follow PEP 8
- Use Python 3.13+
- Type hints are required
- Run linting before committing:
  ```bash
  make lint-py
  ```

### TypeScript/JavaScript

- Use TypeScript for all `.ts` and `.tsx` files
- Follow the ESLint configuration
- Run linting before committing:
  ```bash
  make lint-ts
  ```

### General

- Format code before committing:
  ```bash
  make format
  ```
- Write clear, descriptive commit messages
- One feature/fix per pull request
- Keep commits small and focused

## Architecture Principles

The project follows these core principles (FROZEN - do not modify):

1. **Component Replaceable Through Interfaces** - No tight coupling
2. **Abstraction Layers + Adapter Pattern** - For all external services
3. **Cloud + Self-Hosted Support** - Without major refactoring
4. **Clear Package Responsibilities** - Minimal inter-package dependencies
5. **Multi-Environment Config** - Dev, Staging, Prod, Local
6. **Dependency Injection** - Throughout backend
7. **API-First REST** - With GraphQL ready
8. **Typed Client Layer** - No direct endpoint calls from frontend
9. **Centralized Types** - All shared types in one place
10. **Long-term Maintainability** - Clear, documented, extensible

## Making Changes

### Creating a Feature

1. Create a feature branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes following the architecture principles

3. Add/update tests as needed

4. Run linting and tests:
   ```bash
   make test
   make lint
   ```

5. Commit with clear messages

6. Push to your fork and create a Pull Request

### Package Structure

When adding new features:

- Keep business logic in service packages
- Use abstraction layers for external dependencies
- Add README.md to new packages explaining their purpose
- Follow the interface-based design pattern
- No tight coupling between packages

## Testing

- Write tests for new features
- Ensure all tests pass before submitting PR:
  ```bash
  make test
  ```
- Aim for reasonable test coverage

## Documentation

- Update README.md files in affected packages
- Add docstrings to functions and classes
- Document interface changes
- Update ARCHITECTURE.md only if frozen architecture needs clarification (never for changes)

## Commit Message Guidelines

Use clear, descriptive commit messages:

```
feat: add user authentication interface
fix: resolve database connection pooling issue
docs: update package READMEs
refactor: simplify dependency injection
test: add integration tests for auth
```

## Pull Request Process

1. Update relevant documentation
2. Ensure all tests pass locally
3. Ensure code passes linting
4. Create clear PR description explaining:
   - What changes were made
   - Why they were necessary
   - How to test the changes
5. Be responsive to review feedback
6. Squash commits if requested

## Reporting Issues

- Check if the issue already exists
- Provide clear description of the problem
- Include steps to reproduce
- Specify your environment (OS, Python version, Node version, etc.)
- Attach error logs or screenshots if relevant

## Questions?

- Check the [ARCHITECTURE.md](docs/ARCHITECTURE.md) for high-level overview
- Review [DEVELOPMENT.md](docs/DEVELOPMENT.md) for development setup
- Open an issue for clarification

Thank you for contributing to AsunAI OS!
