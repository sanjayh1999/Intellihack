# Personal Financial AI Assistant - Technical Deep Dive

## Complete System Architecture & Flow Documentation

---

## 📁 Project Structure Overview

```
c:\Ushodaya\projects\Intelli\
│
├── app/                          # Backend Application
│   ├── __init__.py              # Package init
│   ├── main.py                  # FastAPI entry point
│   ├── config.py                # Configuration settings
│   ├── database.py              # Database connection
│   │
│   ├── models/                  # SQLAlchemy ORM Models
│   │   ├── user.py              # User table definition
│   │   ├── transaction.py       # Transaction table
│   │   ├── budget.py            # Budget table
│   │   └── goal.py              # Goal table
│   │
│   ├── schemas/                 # Pydantic Validation Schemas
│   │   ├── user.py              # User request/response schemas
│   │   ├── transaction.py       # Transaction schemas
│   │   ├── budget.py            # Budget schemas
│   │   ├── goal.py              # Goal schemas
│   │   ├── chat.py              # Chat schemas
│   │   └── insight.py           # Insight schemas
│   │
│   ├── routers/                 # API Endpoints
│   │   ├── transactions.py      # /api/v1/transactions/*
│   │   ├── budgets.py           # /api/v1/budgets/*
│   │   ├── goals.py             # /api/v1/goals/*
│   │   ├── chat.py              # /api/v1/chat/*
│   │   ├── insights.py          # /api/v1/insights/*
│   │   └── settings.py          # /api/v1/settings/*
│   │
│   └── agents/                  # AI Agent System
│       ├── base.py              # Abstract base agent class
│       ├── llm_client.py        # OpenAI/Ollama integration
│       ├── classification.py   # Transaction categorization
│       ├── insights.py          # Financial insights generation
│       ├── conversational.py    # Chat assistant
│       └── orchestrator.py      # Agent coordination
│
├── frontend/
│   └── app.py                   # Streamlit UI (all pages)
│
├── financial_assistant.db       # SQLite database file
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables (API keys)
└── Dockerfile                   # Container configuration
```

---

## 🔄 Complete Request Flow

### Example: Adding a Transaction

Let's trace what happens when a user adds a transaction:

```
User clicks "Add Transaction" in Streamlit
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: FRONTEND (frontend/app.py)                         │
│                                                              │
│  User fills form:                                            │
│  - Amount: ₹450                                              │
│  - Description: "Swiggy order"                               │
│  - Type: debit                                               │
│  - Category: (empty - let AI decide)                         │
│                                                              │
│  Code executed (lines 291-311):                              │
│  ```python                                                   │
│  data = {                                                    │
│      "amount": 450,                                          │
│      "description": "Swiggy order",                          │
│      "transaction_type": "debit",                            │
│      "category": None,  # Empty = AI will classify           │
│      "transaction_date": "2024-02-09T16:00:00"               │
│  }                                                           │
│  result = api_post("/transactions/", data)                   │
│  ```                                                         │
└─────────────────────────────────────────────────────────────┘
         │
         │ HTTP POST http://localhost:8000/api/v1/transactions/
         │ Body: JSON data
         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: API ROUTER (app/routers/transactions.py)            │
│                                                              │
│  FastAPI receives request at `create_transaction()`:         │
│                                                              │
│  ```python                                                   │
│  @router.post("/", response_model=TransactionResponse)       │
│  async def create_transaction(                               │
│      transaction: TransactionCreate,  # Pydantic validates   │
│      db: Session = Depends(get_db)    # DB session injected  │
│  ):                                                          │
│  ```                                                         │
│                                                              │
│  What happens:                                               │
│  1. Pydantic validates incoming JSON against TransactionCreate│
│  2. Database session is created via dependency injection     │
│  3. Default user is ensured to exist                         │
│  4. Since category=None, AI classification is triggered      │
└─────────────────────────────────────────────────────────────┘
         │
         │ category is None, so we need AI
         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: ORCHESTRATOR (app/agents/orchestrator.py)           │
│                                                              │
│  The router calls the orchestrator:                          │
│                                                              │
│  ```python                                                   │
│  orchestrator = get_orchestrator()  # Singleton instance     │
│  classification = await orchestrator.process({               │
│      "task_type": TaskType.CLASSIFY_TRANSACTION,             │
│      "payload": {                                            │
│          "description": "Swiggy order",                      │
│          "amount": 450,                                      │
│          "transaction_type": "debit"                         │
│      }                                                       │
│  })                                                          │
│  ```                                                         │
│                                                              │
│  Orchestrator routes to ClassificationAgent based on task_type│
└─────────────────────────────────────────────────────────────┘
         │
         │ Routes to classification agent
         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: CLASSIFICATION AGENT (app/agents/classification.py) │
│                                                              │
│  HYBRID APPROACH: Rules first, then LLM                      │
│                                                              │
│  Step 4a: Rule-based matching                                │
│  ```python                                                   │
│  MERCHANT_RULES = {                                          │
│      "swiggy": "Food & Dining",                              │
│      "zomato": "Food & Dining",                              │
│      "uber": "Transport",                                    │
│      "amazon": "Shopping",                                   │
│      ...                                                     │
│  }                                                           │
│                                                              │
│  # Check if "swiggy" is in description                       │
│  for merchant, category in MERCHANT_RULES.items():           │
│      if merchant in description.lower():                     │
│          return {"category": category, "confidence": 0.95}   │
│  ```                                                         │
│                                                              │
│  ✅ MATCH FOUND: "swiggy" → "Food & Dining"                  │
│  Returns without calling LLM (faster, saves API cost)        │
│                                                              │
│  If NO rule match, Step 4b would call LLM:                   │
│  ```python                                                   │
│  prompt = f"Classify this transaction: {description}"        │
│  response = await self.llm_client.chat_completion(           │
│      messages=[{"role": "user", "content": prompt}],         │
│      json_mode=True                                          │
│  )                                                           │
│  ```                                                         │
└─────────────────────────────────────────────────────────────┘
         │
         │ Returns: {"category": "Food & Dining", "confidence": 0.95}
         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 5: BACK TO ROUTER (app/routers/transactions.py)        │
│                                                              │
│  Classification result applied to transaction:               │
│                                                              │
│  ```python                                                   │
│  db_transaction.category = classification["category"]        │
│  db_transaction.classification_confidence = 0.95             │
│  db_transaction.merchant_name = "Swiggy"                     │
│                                                              │
│  # Save to SQLite database                                   │
│  db.add(db_transaction)                                      │
│  db.commit()                                                 │
│  db.refresh(db_transaction)                                  │
│  ```                                                         │
│                                                              │
│  Transaction now saved with AI-assigned category!            │
└─────────────────────────────────────────────────────────────┘
         │
         │ HTTP 200 Response with transaction data
         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 6: BACK TO FRONTEND (frontend/app.py)                  │
│                                                              │
│  Response received and displayed:                            │
│                                                              │
│  ```python                                                   │
│  result = api_post("/transactions/", data)                   │
│  if result:                                                  │
│      st.success(f"Transaction added! Category: {result['category']}")│
│      st.rerun()  # Refresh the page                          │
│  ```                                                         │
│                                                              │
│  User sees: "Transaction added! Category: Food & Dining      │
│              (Confidence: 95%)"                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧠 AI Agent System Deep Dive

### Agent Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    BaseAgent (base.py)                       │
│  - Abstract class all agents inherit from                    │
│  - Provides: LLM client, memory, system prompt               │
│  - Methods: process(), _call_llm(), add_to_memory()          │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ Classification  │  │    Insight      │  │ Conversational  │
│     Agent       │  │     Agent       │  │     Agent       │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

### LLM Client (llm_client.py)

```python
class LLMClient:
    """Unified interface for OpenAI and Ollama"""
    
    def __init__(self, provider: str = "openai"):
        if provider == "openai":
            self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        else:
            # Ollama for local/private LLM
            self.base_url = settings.ollama_base_url
    
    async def chat_completion(self, messages, json_mode=False):
        """
        Send messages to LLM and get response.
        
        messages = [
            {"role": "system", "content": "You are a financial assistant"},
            {"role": "user", "content": "Classify: Uber ride"}
        ]
        """
        response = await self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            response_format={"type": "json_object"} if json_mode else None
        )
        return response.choices[0].message.content
```

---

## 📊 Database Layer

### How SQLAlchemy Works

```
┌─────────────────────────────────────────────────────────────┐
│  1. Models (app/models/*.py) define table structure          │
│                                                              │
│  class Transaction(Base):                                    │
│      __tablename__ = "transactions"                          │
│      id = Column(Integer, primary_key=True)                  │
│      amount = Column(Float, nullable=False)                  │
│      category = Column(String(100))                          │
│      ...                                                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  2. database.py creates engine and tables                    │
│                                                              │
│  engine = create_engine("sqlite:///./financial_assistant.db")│
│  Base.metadata.create_all(bind=engine)  # Creates tables     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Routers use session for CRUD operations                  │
│                                                              │
│  @router.get("/")                                            │
│  async def list_transactions(db: Session = Depends(get_db)): │
│      return db.query(Transaction).all()                      │
└─────────────────────────────────────────────────────────────┘
```

### Database Tables

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `users` | User accounts | id, email, name, monthly_income |
| `transactions` | All expenses/income | id, user_id, amount, category, description |
| `budgets` | Monthly budgets by category | id, user_id, category, allocated_amount, period |
| `goals` | Financial goals | id, user_id, name, target_amount, current_amount |

---

## 🔌 API Endpoints Reference

### Transactions API

| Method | Endpoint | Purpose | AI Used? |
|--------|----------|---------|----------|
| POST | `/api/v1/transactions/` | Create transaction | ✅ Classification Agent |
| GET | `/api/v1/transactions/` | List transactions | ❌ |
| GET | `/api/v1/transactions/summary` | Get spending summary | ❌ |
| PATCH | `/api/v1/transactions/{id}` | Update (correct category) | ❌ |
| DELETE | `/api/v1/transactions/{id}` | Delete | ❌ |

### Chat API

| Method | Endpoint | Purpose | AI Used? |
|--------|----------|---------|----------|
| POST | `/api/v1/chat/` | Send message | ✅ Conversational Agent |
| POST | `/api/v1/chat/new` | Start new conversation | ❌ |

### Insights API

| Method | Endpoint | Purpose | AI Used? |
|--------|----------|---------|----------|
| GET | `/api/v1/insights/` | Get AI insights | ✅ Insight Agent |

---

## 🎨 Frontend-Backend Integration

### How Streamlit Talks to FastAPI

```python
# frontend/app.py

# Base URL for all API calls
API_BASE_URL = "http://localhost:8000/api/v1"

def api_get(endpoint: str, params: dict = None):
    """Make GET request to FastAPI backend"""
    response = requests.get(
        f"{API_BASE_URL}{endpoint}",  # e.g., http://localhost:8000/api/v1/transactions/
        params=params,                 # Query params like ?period=month
        timeout=10
    )
    response.raise_for_status()  # Raise error if not 200
    return response.json()       # Parse JSON response

def api_post(endpoint: str, data: dict):
    """Make POST request to FastAPI backend"""
    response = requests.post(
        f"{API_BASE_URL}{endpoint}",
        json=data,      # Send as JSON body
        timeout=30      # Longer timeout for AI calls
    )
    response.raise_for_status()
    return response.json()
```

### Page Structure in Streamlit

```python
# Sidebar navigation creates page system
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "💳 Transactions", "📊 Budgets", 
     "🎯 Goals", "💬 Chat", "💡 Insights", "⚙️ Settings"]
)

# Each page is an if/elif block
if page == "🏠 Dashboard":
    # Fetch data from multiple endpoints
    summary = api_get("/transactions/summary", {"period": "month"})
    settings = api_get("/settings/")
    
    # Display metrics
    st.metric("Income", f"₹{summary['total_income']}")
    st.metric("Expenses", f"₹{summary['total_expenses']}")
    
    # Show charts with Plotly
    fig = px.pie(df, values='Amount', names='Category')
    st.plotly_chart(fig)

elif page == "💬 Chat":
    # Chat uses session state for history
    if prompt := st.chat_input("Ask about your finances..."):
        response = api_post("/chat/", {"message": prompt})
        st.markdown(response['response'])
```

---

## 🔄 Complete Data Flow Diagram

```
┌─────────┐     HTTP      ┌─────────┐    Python     ┌─────────┐
│ Browser │ ◄──────────►  │Streamlit│ ◄───────────► │ Session │
│         │   WebSocket   │  :8501  │    State      │  State  │
└─────────┘               └────┬────┘               └─────────┘
                               │
                               │ requests library (HTTP)
                               ▼
                         ┌───────────┐
                         │  FastAPI  │
                         │   :8000   │
                         └─────┬─────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
      ┌──────────┐      ┌──────────┐      ┌──────────┐
      │  Router  │      │  Router  │      │  Router  │
      │/transact │      │  /chat   │      │/insights │
      └────┬─────┘      └────┬─────┘      └────┬─────┘
           │                 │                  │
           │                 ▼                  │
           │          ┌────────────┐            │
           │          │Orchestrator│            │
           │          └─────┬──────┘            │
           │                │                   │
           ▼                ▼                   ▼
      ┌─────────┐    ┌─────────────┐    ┌─────────────┐
      │Classif. │    │Conversation │    │   Insight   │
      │ Agent   │    │   Agent     │    │   Agent     │
      └────┬────┘    └──────┬──────┘    └──────┬──────┘
           │                │                  │
           └────────────────┼──────────────────┘
                            ▼
                     ┌────────────┐
                     │ LLM Client │
                     └─────┬──────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
        ┌──────────┐              ┌──────────┐
        │  OpenAI  │     OR       │  Ollama  │
        │   API    │              │  Local   │
        └──────────┘              └──────────┘
                            
              All agents also access:
                     ┌──────────┐
              ────►  │  SQLite  │
                     │    DB    │
                     └──────────┘
```

---

## 🚀 Startup Sequence

### When you run `uvicorn app.main:app --reload`:

```
1. Python loads app/main.py
   │
   ├── Imports config (app/config.py)
   │   └── Reads .env file for API keys
   │
   ├── Imports database (app/database.py)
   │   └── Creates SQLAlchemy engine
   │
   ├── Imports all routers
   │   └── Each router imports its dependencies
   │
   └── Creates FastAPI app with lifespan handler
       │
       ├── @asynccontextmanager lifespan():
       │   ├── print("🚀 Starting...")
       │   ├── init_db()  # Creates tables if not exist
       │   └── print("✅ Database initialized")
       │
       └── Registers all routers:
           app.include_router(transactions.router, prefix="/api/v1")
           app.include_router(budgets.router, prefix="/api/v1")
           ...

2. Uvicorn starts server on http://127.0.0.1:8000
   └── Hot-reload watches for file changes
```

### When you run `streamlit run frontend/app.py`:

```
1. Streamlit loads frontend/app.py
   │
   ├── Sets page config (title, icon, layout)
   │
   ├── Injects custom CSS for styling
   │
   ├── Creates sidebar navigation
   │
   └── Renders current page based on selection
       │
       └── Makes API calls to FastAPI backend
           └── Displays data in Streamlit components

2. Streamlit starts server on http://localhost:8501
   └── Auto-reloads on file changes
```

---

## 🔐 Security & Privacy Implementation

### Data Flow Privacy

```
┌─────────────────────────────────────────────────────────────┐
│ What stays LOCAL:                                            │
│ - All transaction amounts                                    │
│ - User identity                                              │
│ - Account balances                                           │
│ - Complete financial history                                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ What goes to LLM (anonymized):                               │
│ - Transaction descriptions only                              │
│ - Category names                                             │
│ - Spending patterns (no amounts)                             │
│ - User questions (no PII)                                    │
└─────────────────────────────────────────────────────────────┘
```

### Example: Anonymized LLM Query

```python
# WHAT WE SEND TO LLM:
prompt = """
Classify this transaction into a category:
Description: "Swiggy order"

Categories: Food & Dining, Transport, Shopping, Bills, Entertainment, Other
"""

# WHAT WE DON'T SEND:
# - Amount: ₹450
# - User: John Doe
# - Account: HDFC ***1234
# - Date: 2024-02-09
```

---

This documentation covers the complete technical implementation of the Personal Financial AI Assistant!
