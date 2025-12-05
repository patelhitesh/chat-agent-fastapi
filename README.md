# 🤖 Gemini-Powered Conversational Chatbot API

A resilient FastAPI service providing a conversational interface powered by the Google Gemini API via LangChain. This project incorporates essential production-readiness features, including configurable logging and a basic content safety guardrail.

## 🧬 Overview

This serves as the **Minimum Viable Product (MVP)** for integrating a stateful, AI-powered chat experience into a larger application.

### Key Features

* **FastAPI Backend:** Provides a high-performance, asynchronous REST API endpoint for chat.
* **LangChain Integration:** Utilizes the `ConversationChain` and `ConversationBufferMemory` to maintain conversation history (**Technical Runway**).
* **Configurable Logging:** Logs are managed by Python's standard `logging` module, with the level set via the `LOG_LEVEL` environment variable.
* **Content Guardrail:** Implements a simple input/output filter to check for prohibited content and ensure compliance (**Risk Assessor**).

---

## 🛠️ Prerequisites

Before running the service, ensure you have the following installed:

1.  **Python 3.9+**
2.  **Poetry** (Recommended for dependency management) or **pip**

### 1. API Key Setup

This application requires a Gemini API key.

1.  Obtain your key from Google AI Studio.
2.  Create a file named `.env` in the root directory of the project.
3.  Add your key to the `.env` file:

```ini
# .env file
GEMINI_API_KEY="YOUR_API_KEY_HERE"
# Optional: Set the logging verbosity (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL="INFO"
```

Systemic Cost Analysis: If the `GEMINI_API_KEY` is missing, the application will issue a WARNING log and the chat endpoint will fail with a 500 `Internal Server Error`.

---

## 🚀 Getting Started
Follow these steps to set up and run the service locally.

### 2. Dependency Installation (pip)

First, create a virtual environment and activate it:


```
# Create environment
python -m venv venv

# Activate environment (Linux/macOS)
source venv/bin/activate

# Activate environment (Windows)
# venv\Scripts\activate
```
Next, install the required dependencies using the provided requirements.txt file:
```
pip install -r requirements.txt
```

### 3. Running the Service
The API is served using `uvicorn`, the standard ASGI server for FastAPI.

Bash

```
python main.py
```

The server will start on `http://0.0.0.0:8000`.
Customizing the Log Level
To change the verbosity, set the `LOG_LEVEL` environment variable when running the script. The default is `INFO`.

| Log Level | Command Example (Bash) | Use Case |
| --------- | ---------------------- | -------- |
| DEBUG | `LOG_LEVEL=DEBUG python main.py` | Local development, detailed tracing of all operations. |
| INFO | `LOG_LEVEL=INFO python main.py` | Staging, standard operational context. |
| ERROR | `LOG_LEVEL=ERROR python main.py` | Production, critical failures only (minimal overhead). |

---

### 💻 API Endpoints
The service exposes a single core endpoint. You can access the Swagger UI for testing at `http://localhost:8000/docs`.
POST /api/chat
Send a message to the AI chatbot. The conversation state is maintained per-session (though currently simulated globally).

| Parameter | Type | Required | Description |
| --------- | ---- | -------- | ----------- |
| message | string | Yes | The user's input to the chatbot. |

Example Request


```
POST http://localhost:8000/api/chat
Content-Type: application/json

{
  "message": "Hello, can you explain the concept of API contracts?"
}
```

Example Success Response (200 OK)

```
{
  "response": "An API contract defines the agreement between the client and the server, specifying data formats, endpoints, and behaviors."
}
```

Guardrail Error Responses
The system employs a Collaborative Challenger approach by enforcing content safety:
| Status Code | Detail Message | Cause |
| ----------- | -------------- | ----- |
| 400 Bad Request | `Request rejected. The content violates our usage policy.` | The user's input failed the `SimpleContentGuardrail.check_input()` method. |
| 500 Internal Server Error | `Model response violated internal safety guidelines.` | The LLM's output failed the `SimpleContentGuardrail.check_output()` method. |

🏗️ Architecture and Design Notes
1. Architectural Constraint (State Management)
Technical Vision Alignment: The current implementation uses a global variable (`conversation_chain`) to manage the single conversation state.

2. Guardrail Extension
The `SimpleContentGuardrail` uses hardcoded `PROHIBITED_KEYWORDS`.
Technical Advocacy: For a production deployment, this should be replaced with:
A dedicated Safety Filter API (e.g., the built-in Gemini safety features, if not bypassed by LangChain).
A configurable system allowing keywords and rules to be loaded from a configuration service or database without code changes.
