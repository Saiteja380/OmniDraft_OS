# Fluid AI - Autonomous Document Generation Agent

A lightweight, high-speed FastAPI backend powered by CrewAI and Groq, designed to autonomously interpret ambiguous business requests, plan content, and generate formatted Microsoft Word (`.docx`) documents.

## 🚀 Architecture & Tech Stack
* **API Layer:** FastAPI (Synchronous REST architecture)
* **Agent Orchestration:** CrewAI (Task planning and tool execution)
* **LLM Engine:** Groq (`llama-3.3-70b-versatile`) for ultra-fast, high-capacity reasoning.
* **Database:** SQLite & SQLAlchemy (Local execution logging and audit trails)
* **Document Generation:** `python-docx` (Custom Tool calling)

## 🛠️ The Mandatory Engineering Improvement: Tool Calling
The system implements a custom `Document Writer Tool`. Instead of relying on the LLM to output raw markdown that a UI has to format, the CrewAI agent is given physical access to the local file system via the `python-docx` library. It autonomously passes its generated title and content into the tool to construct and save a structured Word document.

## 🧠 Engineering Tradeoffs & Debugging
* **Speed vs. Local Execution:** While a local model (Ollama) offers maximum privacy, this architecture utilizes Groq's cloud-hosted Llama-3.3. This tradeoff sacrifices local air-gapping in exchange for extreme inference speed (crucial for a responsive enterprise API) and the higher deterministic reasoning capabilities of a 70B parameter model.
* **Handling Framework Instability (Debugging):** During development, a caching bug within CrewAI's `litellm` dependency caused it to send unsupported Anthropic-specific cache tags (`cache_breakpoint`) to the Groq API, causing 500 Internal Server Errors. Rather than abandoning the framework, this was resolved by implementing a dynamic lambda monkey patch in `agent.py` to strip the unsupported tags before execution. 

## ⚙️ How to Run Locally
1. Clone the repository and initialize a virtual environment (`python 3.10+`).
2. Install dependencies: `pip install -r requirements.txt`
3. Create a `.env` file and add your Groq API key: `GROQ_API_KEY=your_key`
4. Start the server: `uvicorn main:app --reload`
5. Navigate to `http://127.0.0.1:8000/docs` to test via the interactive Swagger UI.