# NEXORA AI

### Omnichannel AI Customer Service & Support Platform

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![Node](https://img.shields.io/badge/node-22.x-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-15-black.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal.svg)

Enterprise-grade omnichannel AI customer service platform that allows businesses to handle customer conversations from multiple channels using AI-powered agents with RAG (Retrieval-Augmented Generation), while keeping humans in control.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running with Docker](#running-with-docker)
- [Development Setup](#development-setup)
- [AI Provider Configuration](#ai-provider-configuration)
- [Channel Integrations](#channel-integrations)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Security](#security)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### Core Features
- **Omnichannel Support**: Website chat widget, WhatsApp, Telegram, and REST API
- **AI-Powered Responses**: Uses advanced LLMs (OpenAI, Anthropic, Google) with RAG
- **Knowledge Base Management**: Upload PDFs, DOCX, and text documents with vector search
- **Human Handoff**: Seamless escalation to human agents when AI confidence is low
- **Multi-Language Support**: Automatic language detection and response
- **Real-time Messaging**: WebSocket-based conversation updates

### Business Tools
- **Customer Management**: Unified customer profiles across channels
- **Order Tracking**: Check order status through natural conversation
- **Ticket System**: Create and manage support tickets
- **Booking System**: Schedule appointments and services
- **Product Catalog**: Product search and information retrieval

### Enterprise Features
- **Multi-Tenant Architecture**: Complete organization isolation
- **Role-Based Access Control**: Owner, Admin, Supervisor, Agent, Viewer roles
- **Analytics Dashboard**: Track AI resolution rates, CSAT, and performance metrics
- **API Keys & Webhooks**: Extensible integration capabilities
- **Audit Logs**: Complete activity tracking for security and compliance

## 🏗️ Architecture

\`\`\`mermaid
flowchart TD
    A[Customers] --> B{Channel Gateway}
    B -->|Website| C[Website Widget]
    B -->|WhatsApp| D[WhatsApp API]
    B -->|Telegram| E[Telegram Bot]
    
    C --> F[Conversation API]
    D --> F
    E --> F
    
    F --> G[AI Orchestrator]
    
    G --> H[RAG Engine]
    G --> I[LLM Provider]
    G --> J[Business Tools]
    
    H --> K[(pgvector)]
    I --> L[OpenAI/Anthropic/Gemini]
    J --> M[(PostgreSQL)]
    
    G --> N{Confidence Check}
    N -->|High| O[Auto Response]
    N -->|Low| P[Human Handoff]
    
    P --> Q[Agent Dashboard]
\`\`\`

### System Components

1. **Frontend (Next.js)**
   - Modern React-based admin dashboard
   - Real-time conversation inbox
   - Knowledge base management
   - Analytics and reporting

2. **Backend (FastAPI)**
   - RESTful API with OpenAPI documentation
   - WebSocket support for real-time updates
   - Multi-provider LLM abstraction
   - Background job processing

3. **AI Engine**
   - RAG with pgvector similarity search
   - Multi-provider LLM support (OpenAI, Anthropic, Google)
   - Configurable confidence thresholds
   - Tool calling for business operations

4. **Database (PostgreSQL + pgvector)**
   - Multi-tenant data isolation
   - Vector embeddings for semantic search
   - Full-text search capabilities

5. **Cache/Queue (Redis)**
   - Rate limiting
   - Session management
   - Background job queue

## 🛠️ Tech Stack

### Frontend
- **Framework**: Next.js 15 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui (Radix UI)
- **State Management**: TanStack Query
- **Forms**: React Hook Form + Zod
- **Icons**: Lucide React
- **Charts**: Recharts

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.12
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Validation**: Pydantic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: Passlib with bcrypt

### AI & ML
- **LLM Integration**: OpenAI, Anthropic, Google Gemini
- **Orchestration**: LangChain, LangGraph
- **Vector Database**: pgvector (PostgreSQL extension)
- **Embeddings**: OpenAI text-embedding-3-small
- **Document Processing**: pypdf, python-docx

### Infrastructure
- **Database**: PostgreSQL 16 with pgvector
- **Cache**: Redis 7
- **Containerization**: Docker & Docker Compose
- **Process Management**: Uvicorn (ASGI server)

## 🚀 Getting Started

### Prerequisites

- Node.js 18+ and npm 9+
- Python 3.12+
- PostgreSQL 16 with pgvector extension
- Redis 7+
- Docker & Docker Compose (optional but recommended)

### Quick Start with Docker

\`\`\`bash
# Clone the repository
git clone https://github.com/yourusername/nexora-ai.git
cd nexora-ai

# Copy environment variables
cp .env.example .env

# Edit .env and add your API keys
# At minimum, set:
# - OPENAI_API_KEY (or ANTHROPIC_API_KEY or GOOGLE_AI_API_KEY)
# - JWT_SECRET (generate a secure random string)
# - AUTH_SECRET (generate a secure random string)

# Start all services
docker compose up --build

# In another terminal, run migrations
docker compose exec api alembic upgrade head

# (Optional) Seed demo data
docker compose exec api python scripts/seed.py
\`\`\`

The application will be available at:
- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Manual Setup

#### Backend Setup

\`\`\`bash
cd apps/api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp ../../.env.example .env
# Edit .env with your configuration

# Run migrations
alembic upgrade head

# Start the API server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
\`\`\`

#### Frontend Setup

\`\`\`bash
cd apps/web

# Install dependencies
npm install

# Set up environment variables
cat <<'EOF' > .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
EOF

# Start the development server
npm run dev
\`\`\`

## 🔧 Environment Variables

### Core Configuration

\`\`\`env
# Database
DATABASE_URL=postgresql://nexora:nexora@localhost:5432/nexora
REDIS_URL=redis://localhost:6379/0

# Authentication (MUST CHANGE IN PRODUCTION)
AUTH_SECRET=your-secret-key-change-this-in-production-min-32-chars
JWT_SECRET=your-jwt-secret-change-this-in-production-min-32-chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI Provider (choose one or all)
LLM_PROVIDER=openai  # openai | anthropic | gemini
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_AI_API_KEY=...

# Embedding Provider
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
\`\`\`

### Optional Integrations

\`\`\`env
# WhatsApp Cloud API
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_VERIFY_TOKEN=
WHATSAPP_APP_SECRET=

# Telegram Bot
TELEGRAM_BOT_TOKEN=

# Email (optional)
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=noreply@nexora.ai
\`\`\`

## 🐳 Running with Docker

### Start Services

\`\`\`bash
# Start all services in detached mode
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down
\`\`\`

### Run Commands in Containers

\`\`\`bash
# Run database migrations
docker compose exec api alembic upgrade head

# Create a new migration
docker compose exec api alembic revision --autogenerate -m "description"

# Seed demo data
docker compose exec api python scripts/seed.py

# Run backend tests
docker compose exec api pytest

# Access PostgreSQL
docker compose exec postgres psql -U nexora -d nexora

# Access Redis CLI
docker compose exec redis redis-cli
\`\`\`

## 🤖 AI Provider Configuration

### OpenAI (Recommended)

1. Get API key from https://platform.openai.com/api-keys
2. Set in `.env`:
   \`\`\`env
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-...
   \`\`\`
3. Recommended models:
   - `gpt-4-turbo-preview` - Best quality
   - `gpt-4` - High quality
   - `gpt-3.5-turbo` - Fast and cost-effective

### Anthropic Claude

1. Get API key from https://console.anthropic.com/
2. Set in `.env`:
   \`\`\`env
   LLM_PROVIDER=anthropic
   ANTHROPIC_API_KEY=sk-ant-...
   \`\`\`
3. Recommended models:
   - `claude-3-opus-20240229` - Most capable
   - `claude-3-sonnet-20240229` - Balanced
   - `claude-3-haiku-20240307` - Fast

### Google Gemini

1. Get API key from https://makersuite.google.com/app/apikey
2. Set in `.env`:
   \`\`\`env
   LLM_PROVIDER=gemini
   GOOGLE_AI_API_KEY=...
   \`\`\`

## 📱 Channel Integrations

### Website Chat Widget

Embed on any website:

\`\`\`html
<script
  src="https://yourapp.com/widget.js"
  data-agent-id="YOUR_AGENT_ID"
  data-api-url="https://api.yourapp.com"
  data-color="#4f46e5"
></script>
\`\`\`

Configure:
1. Create an AI agent in the dashboard (**AI Agents** page)
2. Go to **Settings → Website Widget**, pick the agent, and copy the generated snippet (it fills in the right agent id and API URL for you)
3. Paste it before the closing `</body>` tag of any website
4. `data-color` is optional and customizes the bubble color

The widget talks to the public, token-less `/api/v1/widget/*` endpoints and receives AI/agent replies in real time over `/api/v1/ws/conversation/{id}`. Conversations started this way show up instantly in the dashboard **Inbox**, and can be escalated to a human the same way any other channel is.

### WhatsApp

1. Set up a Meta Business account
2. Create a WhatsApp Business App
3. Get credentials from Meta Business Suite
4. Configure webhook URL: `https://yourapp.com/api/v1/channels/whatsapp/webhook`
5. Add credentials to `.env`
6. Verify webhook with Meta

### Telegram

1. Create a bot via [@BotFather](https://t.me/botfather)
2. Get bot token
3. Add to `.env`:
   \`\`\`env
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
   \`\`\`
4. Set webhook: `https://yourapp.com/api/v1/channels/telegram/webhook`

## 📁 Project Structure

\`\`\`
nexora-ai/
├── apps/
│   ├── api/                    # FastAPI backend
│   │   ├── app/
│   │   │   ├── api/           # API endpoints
│   │   │   ├── core/          # Core utilities
│   │   │   ├── models/        # SQLAlchemy models
│   │   │   ├── schemas/       # Pydantic schemas
│   │   │   └── services/      # Business logic
│   │   ├── alembic/           # Database migrations
│   │   ├── main.py            # Application entry
│   │   └── requirements.txt   # Python dependencies
│   │
│   └── web/                   # Next.js frontend
│       ├── src/
│       │   ├── app/           # App router pages
│       │   ├── components/    # React components
│       │   └── lib/           # Utilities
│       └── package.json       # Node dependencies
│
├── infrastructure/
│   └── docker/                # Dockerfiles
│
├── docs/                      # Documentation
├── scripts/                   # Utility scripts
├── docker-compose.yml         # Docker orchestration
├── .env.example              # Environment template
└── README.md                 # This file
\`\`\`

## 📚 API Documentation

### Interactive API Docs

Once the API is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Create account
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user

#### Conversations
- `GET /api/v1/conversations` - List conversations
- `POST /api/v1/conversations` - Create conversation
- `GET /api/v1/conversations/{id}/messages` - Get messages
- `POST /api/v1/conversations/{id}/messages` - Send message

#### Knowledge Base
- `GET /api/v1/knowledge/bases` - List knowledge bases
- `POST /api/v1/knowledge/bases` - Create knowledge base
- `POST /api/v1/knowledge/bases/{id}/documents` - Upload document

#### AI Agents
- `GET /api/v1/ai-agents` - List AI agents
- `POST /api/v1/ai-agents` - Create AI agent
- `GET /api/v1/ai-agents/{id}` - Get AI agent details

#### Analytics
- `GET /api/v1/analytics/overview` - Get analytics overview

## 🧪 Testing

### Backend Tests

Backend tests run against a real Postgres + pgvector database (the same one `docker compose up` gives you), since several models use pgvector columns that SQLite can't represent. Each test runs inside a rolled-back transaction, so it's safe to point at your dev database.

\`\`\`bash
cd apps/api

# Run all tests (requires DATABASE_URL to point at a running Postgres+pgvector instance)
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run a specific file
pytest tests/test_widget.py
\`\`\`

Or via Docker, without installing anything locally:

\`\`\`bash
docker compose exec api pytest
\`\`\`

### Frontend Unit Tests

\`\`\`bash
cd apps/web

npm test              # run once
npm run test:watch    # watch mode
\`\`\`

### Frontend End-to-End Tests

\`\`\`bash
cd apps/web
npx playwright install chromium   # first time only
npm run test:e2e
\`\`\`

Playwright starts the Next.js dev server itself. Tests that only exercise static pages (landing, nav) run standalone; the registration/login flow tests auto-skip if the API isn't reachable, so they only run when the backend (`docker compose up` or `npm run dev:api`) is also up.

## 🔒 Security

### Security Features

- **Authentication**: JWT-based with secure password hashing (bcrypt)
- **Authorization**: Role-based access control (RBAC)
- **Multi-Tenancy**: Complete data isolation between organizations
- **Input Validation**: Pydantic schemas and Zod validation
- **Rate Limiting**: Redis-based request throttling
- **CORS**: Configurable cross-origin resource sharing
- **API Keys**: Hashed storage with prefix identification
- **Webhook Signatures**: HMAC-SHA256 signature verification
- **Audit Logs**: Complete activity tracking

### Security Best Practices

1. **Change default secrets** in production
2. **Use HTTPS** in production environments
3. **Implement proper firewall rules**
4. **Regularly update dependencies**
5. **Monitor audit logs** for suspicious activity
6. **Backup database** regularly
7. **Use environment variables** for secrets (never commit secrets)

### Reporting Security Issues

If you discover a security vulnerability, please email security@nexora.ai (replace with your contact). Do not open a public issue.

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `npm test` and `pytest`
5. Commit using conventional commits: `git commit -m 'feat: add amazing feature'`
6. Push to your fork: `git push origin feature/amazing-feature`
7. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [Next.js](https://nextjs.org/)
- [LangChain](https://www.langchain.com/)
- [pgvector](https://github.com/pgvector/pgvector)
- [shadcn/ui](https://ui.shadcn.com/)
- [Radix UI](https://www.radix-ui.com/)

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/yourusername/nexora-ai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/nexora-ai/discussions)

---

**Built with ❤️ for modern customer service**
