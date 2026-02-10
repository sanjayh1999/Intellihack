# Personal Financial AI Assistant - Hackathon MVP

A multi-agent AI system for personal finance tracking and management.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- OpenAI API key (or Ollama for local LLM)

### Installation

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
copy .env.example .env
# Edit .env with your OpenAI API key

# Run the application
python -m uvicorn app.main:app --reload

# In another terminal, run Streamlit dashboard
streamlit run frontend/app.py
```

## 📁 Project Structure

```
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── agents/              # AI Agents
│   │   ├── base.py          # Base agent class
│   │   ├── orchestrator.py  # Central router
│   │   ├── classification.py # Expense classifier
│   │   ├── insights.py      # Insight generator
│   │   └── conversational.py # Chat agent
│   ├── routers/             # API routes
│   └── services/            # Business logic
├── frontend/
│   └── app.py               # Streamlit dashboard
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## 🤖 Agent Architecture

- **Orchestrator Agent**: Routes requests to appropriate agents
- **Classification Agent**: Categorizes transactions using LLM
- **Insight Agent**: Generates financial insights
- **Conversational Agent**: Natural language financial queries

## 🔒 Privacy First

- All data stored locally in SQLite
- Transaction data never leaves your machine
- LLM queries are anonymized (no PII sent)

## 📝 License

MIT License
