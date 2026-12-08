# Salesforce Agentic Assistant

An AI-powered Salesforce assistant built with **Python, Google Gemini, Google ADK, and FastAPI**. It uses an LLM agent with tools to retrieve and manage Agency Seat records in Salesforce.

The project demonstrates agentic AI, function/tool calling, REST API integration, OAuth 2.0 authentication, and backend API development.

## Features

- **AI-powered assistant:** Uses Google Gemini through Google Agent Development Kit (ADK).
- **Salesforce integration:** Connects to Salesforce using its REST API.
- **Agency Seat search:** Retrieves Agency Seat records using SOQL.
- **Record creation:** Supports creating Agency Seat records.
- **Status management:** Supports updating Agency Seat statuses.
- **Mock Salesforce mode:** Allows development and testing without a live Salesforce connection.
- **Write-operation safeguards:** Requires explicit confirmation and an additional configuration flag before allowing write operations.
- **REST API:** Exposes the agent through FastAPI.
- **Interactive API documentation:** Provides Swagger UI through FastAPI.

## Tech Stack

| Component                  | Technology                   |
| -------------------------- | ---------------------------- |
| Language                   | Python                       |
| LLM                        | Google Gemini                |
| Agent Framework            | Google ADK                   |
| Backend                    | FastAPI                      |
| API Server                 | Uvicorn                      |
| Salesforce Integration     | Salesforce REST API          |
| Authentication             | OAuth 2.0 Client Credentials |
| Data Querying              | SOQL                         |
| Validation & Configuration | Pydantic Settings            |

## Architecture

```text
                 User
                   |
                   v
            FastAPI /chat
                   |
                   v
             Gemini Agent
             (Google ADK)
                   |
             Tool Selection
                   |
          +--------+--------+
          |        |        |
          v        v        v
        Search   Create   Update
          |        |        |
          +--------+--------+
                   |
                   v
          Salesforce Client
                   |
          +--------+--------+
          |                 |
          v                 v
     Mock Salesforce   Live Salesforce
       (Testing)         (REST API)
```

## Project Structure

```text
salesforce-agentic-assistant/
│
├── salesforce_agent/
│   ├── __init__.py
│   ├── config.py
│   ├── agent.py
│   ├── tools.py
│   ├── salesforce_client.py
│   └── api.py
│
├── tests/
│   └── test_tools.py
│
├── .env.example
├── .gitignore
├── main.py
├── pyproject.toml
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/salesforce-agentic-assistant.git

cd salesforce-agentic-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install google-adk fastapi uvicorn httpx pydantic-settings python-dotenv
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
# Google Gemini
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

# Salesforce Configuration
SALESFORCE_MOCK_MODE=true
SALESFORCE_ALLOW_WRITES=false

SALESFORCE_BASE_URL=
SALESFORCE_CLIENT_ID=
SALESFORCE_CLIENT_SECRET=

SALESFORCE_API_VERSION=v66.0

# Salesforce Object Configuration
SALESFORCE_SEAT_OBJECT=Agency_Seat__c
SALESFORCE_AGENCY_FIELD=Agency_Name__c
SALESFORCE_DSP_FIELD=DSP__c
SALESFORCE_STATUS_FIELD=Status__c
```

**Important:** Never commit your `.env` file or expose API keys and Salesforce credentials.

### 5. Run the application

```bash
python main.py
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## API Endpoints

### Health Check

```http
GET /health
```

Checks whether the application is running.

### Chat with the Agent

```http
POST /chat
Content-Type: application/json
```

Example request:

```json
{
  "message": "Show me all agency seats",
  "user_id": "demo-user"
}
```

The agent interprets the user's request and can invoke the appropriate Salesforce tools.

### Interactive API Documentation

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Salesforce Integration

The application is designed to work with a custom Salesforce object:

`Agency_Seat__c`

Configured fields include:

- `Agency_Name__c`
- `DSP__c`
- `Status__c`

The Salesforce client supports:

- Retrieving records through SOQL.
- Creating Agency Seat records.
- Updating Agency Seat statuses.
- OAuth 2.0 Client Credentials authentication for live Salesforce integration.

### Mock Mode

Mock mode allows developers to test the agent without Salesforce credentials.

```env
SALESFORCE_MOCK_MODE=true
```

Write operations have two safeguards:

```env
SALESFORCE_ALLOW_WRITES=true
```

The relevant tool operation must also receive explicit confirmation.

For live Salesforce integration, configure the Salesforce credentials and object permissions before disabling mock mode.

## Future Improvements

- Add more Salesforce objects and operations.
- Implement conversation memory and persistent sessions.
- Add role-based access control.
- Improve error handling and retry mechanisms.
- Add comprehensive unit and integration tests.
- Add Docker support and CI/CD pipelines.
- Introduce agent evaluation and observability.

## Project Status

The application has been started locally, and the Gemini-powered chat endpoint has been tested successfully. Mock-mode Salesforce tool operations and live Salesforce integration should be tested independently before considering the project production-ready.

## Author

**Om**

Software Engineer | Java | Python | Backend Development | Generative AI | Agentic AI
