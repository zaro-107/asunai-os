# Getting Started with AsunAI OS

Welcome to AsunAI OS - the AI-native Enterprise Operating System. This guide will help you get started.

## 📖 Where to Start?

### If you're a **Developer** building features:
1. Read [README.md](README.md) - Project overview
2. Follow [DEVELOPMENT.md](docs/DEVELOPMENT.md) - Setup your environment
3. Check [PACKAGES.md](docs/PACKAGES.md) - Understand the codebase
4. Start coding following existing patterns

### If you're a **DevOps/Infrastructure** engineer:
1. Read [DEPLOYMENT.md](docs/DEPLOYMENT.md) - Deployment options
2. Review [INFRASTRUCTURE_TEMPLATES.md](INFRASTRUCTURE_TEMPLATES.md) - IaC templates
3. Check `infrastructure/` folder for Terraform, K8s, Helm
4. Set up your deployment pipeline

### If you're an **Architect/Tech Lead**:
1. Read [ARCHITECTURE.md](docs/ARCHITECTURE.md) - Frozen architecture
2. Review [PHASE1_FINAL_SUMMARY.md](PHASE1_FINAL_SUMMARY.md) - Implementation summary
3. Check [PHASE1_COMPLETE_STRUCTURE.md](PHASE1_COMPLETE_STRUCTURE.md) - Project organization
4. Review design decisions and trade-offs

### If you're **New to the project**:
1. Start with [README.md](README.md) - Get oriented
2. Complete [Quick Start](#quick-start) below
3. Read [DEVELOPMENT.md](docs/DEVELOPMENT.md) step-by-step
4. Join team Slack for questions

### If you want to **Understand the Phase 1 foundation**:
1. Read [PHASE1_FINAL_SUMMARY.md](PHASE1_FINAL_SUMMARY.md) - Executive summary
2. Check [PHASE1_COMPLETE_STRUCTURE.md](PHASE1_COMPLETE_STRUCTURE.md) - Complete structure
3. Review [PACKAGE_TEMPLATES.md](PACKAGE_TEMPLATES.md) - Package templates
4. Review [INFRASTRUCTURE_TEMPLATES.md](INFRASTRUCTURE_TEMPLATES.md) - Infrastructure

---

## 🚀 Quick Start (5 minutes)

### Prerequisites
```bash
# Check versions
python3 --version    # Should be 3.13+
node --version       # Should be 20+
docker --version     # Docker installed
```

### Clone & Setup
```bash
# Clone repository
git clone https://github.com/asunai/asunai-os.git
cd asunai-os

# Run setup (this handles everything)
bash ./SETUP_SCRIPT.sh

# Update configuration
cp .env.example .env
# Edit .env with your settings if needed

# Start services
make docker-up       # PostgreSQL, Redis start in Docker
make migrate         # Database setup
make dev             # All servers start
```

### Access Services
```
API:           http://localhost:8000
API Docs:      http://localhost:8000/docs
Frontend:      http://localhost:3000
Admin Portal:  http://localhost:3001
PgAdmin:       http://localhost:5050
```

Done! You're ready to develop.

---

## 📚 Documentation Guide

### Core Documentation (Read in This Order)

```
1. README.md
   └─ Project overview and quick links
   
2. ARCHITECTURE.md (docs/)
   └─ System design (FROZEN - never changes)
   
3. PACKAGES.md (docs/)
   └─ Understanding each package and how they work together
   
4. DEVELOPMENT.md (docs/)
   └─ Setting up local environment and development workflow
   
5. API.md (docs/)
   └─ REST API documentation and patterns
   
6. DEPLOYMENT.md (docs/)
   └─ How to deploy to staging, production, self-hosted
```

### Phase 1 Documentation (Technical Details)

```
PHASE1_FINAL_SUMMARY.md
└─ What was built in Phase 1 and why

PHASE1_COMPLETE_STRUCTURE.md
└─ Complete project structure with all files and purposes

PACKAGE_TEMPLATES.md
└─ Templates for all packages (how to create new ones)

INFRASTRUCTURE_TEMPLATES.md
└─ Infrastructure, CI/CD, and deployment templates

PHASE1_VERIFICATION.md
└─ Verification checklist confirming Phase 1 completion
```

### How-To Guides

```
CONTRIBUTING.md
└─ How to contribute to the project

CODE_OF_CONDUCT.md
└─ Community standards
```

---

## 🛠️ Common Tasks

### Running Code
```bash
make dev              # Start all services
make dev-api          # Just the API
make dev-web          # Just the frontend
```

### Testing
```bash
make test             # Run all tests
make test-api         # Backend tests only
make test-web         # Frontend tests only
```

### Code Quality
```bash
make lint             # Check code quality
make format           # Auto-format code
make type-check       # TypeScript/Python type checking
```

### Database
```bash
make migrate          # Run migrations
make seed             # Seed with sample data
```

### Docker
```bash
make docker-up        # Start Docker services
make docker-down      # Stop Docker services
```

See [Makefile](Makefile) for all available commands.

---

## 📂 Understanding the Project Structure

```
asunai-os/
├── apps/                    # 6 applications (API, Web, Admin, etc.)
├── packages/                # 10 shared packages (auth, database, etc.)
├── services/                # 5 microservices (RAG, forecasting, etc.)
├── platform/                # SDK, CLI, templates, generators
├── infrastructure/          # Terraform, Kubernetes, Docker configs
├── scripts/                 # Helper scripts
├── .github/workflows/       # CI/CD pipelines
├── docs/                    # Core documentation
├── README.md                # Project overview
└── Makefile                 # Development commands
```

**For details**: See [PHASE1_COMPLETE_STRUCTURE.md](PHASE1_COMPLETE_STRUCTURE.md)

---

## 🏗️ Key Architecture Concepts

### Multi-Tenancy
Everything is organized by organization:
- `organization_id` is required in most API calls
- Data is isolated per organization
- Users belong to organizations with roles

### Interfaces & Adapters
No implementation is tightly coupled:
```
Interface (abstract)
    ↓
Adapter (concrete implementation)
    ↓
Provider (specific service: OpenAI, Anthropic, etc.)
```

This means we can swap providers without changing code.

### Async-First
All backend code is async:
- FastAPI + uvicorn
- AsyncIO for concurrency
- Async database drivers
- Non-blocking I/O everywhere

### Type Safety
End-to-end type safety:
- Backend: Python type hints + Pydantic
- Frontend: TypeScript strict mode
- Shared types: `packages/ui/types/`

### Dependency Injection
Every service is injected, not hard-coded:
- Enables testing
- Enables swapping implementations
- Makes dependencies explicit

---

## 🎓 Learning Paths

### Path 1: New Developer (3 days)
1. Day 1: Setup environment, understand project structure
2. Day 2: Read documentation, understand architecture
3. Day 3: Run application, examine code patterns

### Path 2: Full-Stack Feature (1 week)
1. Day 1-2: API endpoint implementation
2. Day 3-4: Frontend integration
3. Day 5: Testing and documentation
4. Day 6-7: Code review and refinement

### Path 3: DevOps Setup (2-3 days)
1. Day 1: Docker and Docker Compose
2. Day 2: Kubernetes manifests
3. Day 3: CI/CD pipelines and deployment

### Path 4: Module Implementation (2-4 weeks)
1. Week 1: Package structure and interfaces
2. Week 2: Core service implementation
3. Week 3: API endpoints and tests
4. Week 4: Frontend and documentation

---

## 🔍 Finding Information

### "How do I..."

| Question | Answer |
|----------|--------|
| Set up development environment? | [DEVELOPMENT.md](docs/DEVELOPMENT.md) |
| Understand the architecture? | [ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Add a new API endpoint? | [API.md](docs/API.md) |
| Deploy to production? | [DEPLOYMENT.md](docs/DEPLOYMENT.md) |
| Understand a specific package? | [PACKAGES.md](docs/PACKAGES.md) |
| Contribute code? | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Find a file in the project? | [PHASE1_COMPLETE_STRUCTURE.md](PHASE1_COMPLETE_STRUCTURE.md) |

---

## 🚨 Common Issues

### Port Already in Use
```bash
# Find and kill process using port 8000
lsof -i :8000
kill -9 <PID>
```

### Database Connection Failed
```bash
# Check Docker services
docker-compose ps

# View logs
docker-compose logs postgres

# Restart services
make docker-down
make docker-up
```

### Python Dependency Issues
```bash
# Clear and reinstall
pip cache purge
pip install -e .
```

See [DEVELOPMENT.md](docs/DEVELOPMENT.md) for more troubleshooting.

---

## 📞 Getting Help

### Documentation First
1. Search documentation files
2. Check related package README
3. Look at existing code examples

### Ask on Slack
- `#backend-team` - Backend questions
- `#frontend-team` - Frontend questions
- `#devops-team` - Infrastructure questions
- `#general` - General questions

### Open an Issue
- Bug reports: GitHub Issues
- Feature requests: GitHub Discussions
- Questions: GitHub Discussions

### Contact Team
- **Email**: team@asunai.com
- **Team Lead**: [Name] - [Slack]

---

## ✅ Checklist: Before You Start

- [ ] Git cloned: `git clone ...`
- [ ] Python 3.13+ installed: `python3 --version`
- [ ] Node.js 20+ installed: `node --version`
- [ ] Docker installed: `docker --version`
- [ ] Setup completed: `bash ./SETUP_SCRIPT.sh`
- [ ] Environment configured: `cp .env.example .env`
- [ ] Docker services running: `make docker-up`
- [ ] Database migrated: `make migrate`
- [ ] Servers started: `make dev`
- [ ] All services accessible at localhost

---

## 🎯 Your First Task

### For Developers
```bash
# 1. Look at an existing package
cat packages/shared/README.md

# 2. Run the tests
make test

# 3. Check code quality
make lint

# 4. Pick a small task from GitHub Issues
# and create a feature branch
git checkout -b feature/your-task-name

# 5. Make changes and submit PR
```

### For DevOps
```bash
# 1. Review current infrastructure
ls infrastructure/

# 2. Check Docker setup
docker-compose ps

# 3. Review CI/CD workflows
ls .github/workflows/

# 4. Set up staging deployment
# (See INFRASTRUCTURE_TEMPLATES.md)
```

### For Architects
```bash
# 1. Review architecture
cat docs/ARCHITECTURE.md

# 2. Examine package structure
cat docs/PACKAGES.md

# 3. Review Phase 1 summary
cat PHASE1_FINAL_SUMMARY.md

# 4. Plan Phase 2 implementation
# (Based on frozen architecture)
```

---

## 🎉 You're Ready!

You now have:
- ✅ Project set up locally
- ✅ Services running
- ✅ Documentation available
- ✅ Understanding of structure
- ✅ Clear next steps

**What's next?**
1. Pick a task from the backlog
2. Create a feature branch
3. Start coding following existing patterns
4. Submit a pull request
5. Get feedback and iterate

---

## 📖 Additional Resources

### Official Documentation
- Architecture: [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- API: [API.md](docs/API.md)
- Development: [DEVELOPMENT.md](docs/DEVELOPMENT.md)
- Deployment: [DEPLOYMENT.md](docs/DEPLOYMENT.md)
- Packages: [PACKAGES.md](docs/PACKAGES.md)

### Tech Stack Documentation
- FastAPI: https://fastapi.tiangolo.com/
- Next.js: https://nextjs.org/docs
- SQLAlchemy: https://docs.sqlalchemy.org/
- PostgreSQL: https://www.postgresql.org/docs/
- Kubernetes: https://kubernetes.io/docs/

### Learning Resources
- Python async: https://docs.python.org/3/library/asyncio.html
- TypeScript: https://www.typescriptlang.org/docs/
- Docker: https://docs.docker.com/
- Git: https://git-scm.com/doc

---

## 🚀 You're Ready to Build!

Questions? Check documentation → Ask on Slack → Open an issue

Happy coding! 🎉

---

**Last Updated**: Phase 1 Complete
**Version**: 1.0.0
**Status**: Ready for Development ✅

