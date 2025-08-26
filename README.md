# Financial Document Analyzer

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

This project is an AI-powered system that analyzes financial documents (such as quarterly earnings reports) to provide a comprehensive summary, investment advice, and a risk assessment. It uses **CrewAI** to orchestrate a team of specialized AI agents, a **Celery/Redis** queue to handle asynchronous processing, and a **SQLite** database to store results.

This repository represents the final, debugged, and enhanced version of an initial buggy codebase, showcasing a journey of code refinement and prompt engineering.

---

## Table of Contents

1. [Key Features](#key-features)
2. [Project Journey: From Buggy to Robust](#project-journey-from-buggy-to-robust)
3. [Technology Stack](#technology-stack)
4. [Setup and Installation](#setup-and-installation)
5. [Usage](#usage)
6. [API Reference](#api-reference)

---

## Key Features

* **AI Agent Orchestration**: Leverages CrewAI to manage a team of specialized agents for analysis, investment advice, and risk assessment.
* **Asynchronous Processing**: Uses Celery and Redis to handle long-running document analysis tasks in the background without blocking the API.
* **Robust PDF Parsing**: Includes a custom CrewAI tool for reliably reading and processing text from PDF documents.
* **RESTful API**: Provides a clean FastAPI interface to submit documents and retrieve analysis results.
* **Persistent Storage**: Stores job statuses and results in a SQLite database for easy tracking and retrieval.

---

## Project Journey: From Buggy to Robust

The initial codebase contained two primary categories of issues: **Deterministic Bugs (code errors)** and **Inefficient Prompts (logical/AI errors)**. This section details the problems found and the solutions implemented.

### 1. Deterministic Bugs

#### Dependency Conflicts in `requirements.txt`

* **Problem**: The original file pinned specific versions of sub-dependencies like `onnxruntime` and `openai` that were incompatible with the required `crewai` version, causing `pip` installation to fail.
* **Fix**: The `requirements.txt` file was simplified to only specify the main libraries (`crewai`, `fastapi`, `celery`, etc.). This allows `pip` to correctly resolve and install compatible versions of all sub-dependencies, eliminating conflicts.

#### Incorrect Custom Tool Implementation in `tools.py`

* **Problem**: The custom `FinancialDocumentTool` was not a valid CrewAI tool. It had an `ImportError` because `BaseTool` was imported from the wrong library (`crewai_tools` instead of `crewai.tools`) and was not structured correctly.
* **Fix**: The tool was rewritten as a proper class `FileReadTool` that inherits from `crewai.tools.BaseTool`. It now correctly implements the `_run` method and uses the `pypdf` library for robust PDF parsing.

#### Failed LLM and Tool Initialization in `agents.py`

* **Problem**: The LLM was not instantiated (`llm = llm`), which would cause a `NameError`. Furthermore, tools were passed incorrectly to the agent as class methods instead of class instances.
* **Fix**: The LLM is now properly initialized using `ChatOpenAI` and configured via environment variables. The `FileReadTool` is correctly instantiated (`file_read_tool = FileReadTool()`) before being passed to the agent's `tools` list.

### 2. Inefficient Prompts & Workflow

#### Unprofessional Agent Prompts

* **Problem**: The agents' `role`, `goal`, and `backstory` were written as jokes, leading the AI to generate sarcastic and unhelpful content.
* **Fix**: All agent prompts were rewritten to be professional, specific, and clear. Each agent now has a well-defined expert persona that guides the LLM to produce high-quality, relevant output.

#### Illogical Task Structure

* **Problem**: The tasks were poorly defined, assigned to the wrong agents, and did not form a coherent workflow. There was no mechanism to pass information from one step to the next.
* **Fix**: A logical, sequential workflow was established. The first task (`analyze_document`) generates a factual report. Subsequent tasks (`recommend_investment`, `assess_risk`) use the output of the first task as their `context`, ensuring all agents work from the same source of truth.

#### Redundant Agent

* **Problem**: The original code included a "Verifier" agent whose role was unclear and overlapped with the Financial Analyst.
* **Fix**: The Verifier agent was removed to simplify the crew and make the workflow more efficient. The Financial Analyst's role naturally includes verifying the document's content.

---

## Technology Stack

* **AI Framework**: [CrewAI](https://www.crewai.com/)
* **LLM**: OpenAI GPT-4o (or any compatible model)
* **Web Framework**: [FastAPI](https://fastapi.tiangolo.com/)
* **Task Queue**: [Celery](https://docs.celeryq.dev/)
* **Message Broker**: [Redis](https://redis.io/)
* **Database**: [SQLite](https://www.sqlite.org/)
* **PDF Parsing**: [PyPDF2](https://pypdf2.readthedocs.io/)

---

## Setup and Installation

Follow these steps to set up and run the project locally.

### Prerequisites

* Python 3.9+
* Git
* Homebrew (for macOS users) or another method to install Redis
* [HTTPie](https://httpie.io/docs/cli/installation) (Optional, for easy API testing)

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd financial-document-analyzer
```

### Step 2: Set Up Environment and Dependencies

This command creates a virtual environment, activates it, and installs all required packages.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

The application requires an OpenAI API key. Copy the example file and add your key.

```bash
cp .env.example .env
```

Now, open the newly created `.env` file and add your OpenAI API Key and desired model:

```env
OPENAI_API_KEY="sk-..."
OPENAI_MODEL_NAME="gpt-4o"
```

### Step 4: Run Services (in 3 separate terminals)

You will need three separate terminal windows running simultaneously.

**Terminal 1: Start Redis**

```bash
# Install Redis if you haven't already (macOS example)
brew install redis

# Start the Redis server in the foreground
redis-server
```

**Terminal 2: Run the Celery Worker**

```bash
source venv/bin/activate
celery -A celery_worker.celery_app worker --loglevel=info
```

**Terminal 3: Run the FastAPI Server**

```bash
source venv/bin/activate
uvicorn main:app --reload
```

The API is now running at [http://127.0.0.1:8000](http://127.0.0.1:8000). You can view the interactive documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

---

## Usage

Here is how you can submit a document and check its status from the command line using **HTTPie**.

### 1. Submit a document for analysis

(Replace `data/quarterly_report.pdf` with the path to your PDF file)

```bash
http POST http://localhost:8000/analyze/ file@data/quarterly_report.pdf query="Provide a detailed analysis, recommendation, and risk assessment."
```

The server will respond with a `job_id`. Copy this ID.

### 2. Check the job status

(Replace `<job_id>` with the ID you received from the previous step)

```bash
http GET http://localhost:8000/status/<job_id>
```

Keep running this command until the status changes from `PROCESSING` to `SUCCESS`.

---

## API Reference

### `POST /analyze/`

Uploads a financial document and queues it for analysis.

**Request Body**: `form-data`

* `file` (file): Required. The PDF document.
* `query` (string): Optional. A specific question for the analysis.

**Success Response (200 OK):**

```json
{
  "status": "success",
  "message": "Analysis job has been submitted.",
  "job_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef"
}
```

### `GET /status/{job_id}`

Retrieves the status and result of an analysis job.

**Path Parameter:**

* `job_id` (string): The unique ID returned by the `/analyze/` endpoint.

**Response while processing (200 OK):**

```json
{
  "job_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "status": "PROCESSING",
  "result": null
}
```

**Response when complete (200 OK):**

```json
{
  "job_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "status": "SUCCESS",
  "result": "Here is the comprehensive financial analysis..."
}
```

**Response if not found (404 Not Found):**

```json
{
  "detail": "Job not found"
}
```
