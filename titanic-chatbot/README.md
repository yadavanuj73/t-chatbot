## Titanic Dataset Chatbot

Chat with the Titanic dataset using natural language. The backend is built with **FastAPI**, **LangChain**, **pandas**, and **matplotlib**, and the frontend uses **Streamlit** for a simple chat-style interface.

The agent uses a **LangChain pandas dataframe agent** to answer questions and can generate charts (using matplotlib) when appropriate.

---

### Project structure

```text
titanic-chatbot/
│
├── backend/
│   ├── main.py          # FastAPI app with /chat endpoint
│   ├── agent.py         # LangChain pandas dataframe agent
│   ├── titanic.csv      # Titanic dataset (auto-downloaded if missing)
│   └── requirements.txt # Backend + common deps
│
├── frontend/
│   └── app.py           # Streamlit chat UI
│
└── README.md
```

---

### Prerequisites

- Python **3.9+** (3.10 recommended)
- An OpenAI API key

---

### 1. Install dependencies

From the project root:

```bash
cd backend
pip install -r requirements.txt
```

The requirements include:

- **Backend**: fastapi, uvicorn, langchain, langchain-experimental, openai, pandas, matplotlib, python-dotenv
- **Frontend**: streamlit, requests

---

### 2. Configure your OpenAI API key

In the `backend` folder, create a `.env` file:

```bash
cd backend
echo OPENAI_API_KEY=your_openai_api_key_here > .env
```

Or create it manually with this content:

```text
OPENAI_API_KEY=your_openai_api_key_here
```

`agent.py` will read this environment variable using `python-dotenv`.

---

### 3. Titanic dataset (`titanic.csv`)

- The backend expects `backend/titanic.csv`.
- If the file is **not present**, the first request will automatically download the CSV from a public GitHub dataset:
  - `https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv`
- You can also place your own `titanic.csv` file in the `backend` folder before starting the app.

---

### 4. Run the backend (FastAPI)

From the `backend` folder:

```bash
cd backend
uvicorn main:app --reload
```

This will start the API at `http://127.0.0.1:8000`.

- Test it in a browser or with curl:

```bash
curl -X POST http://127.0.0.1:8000/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"question\": \"How many passengers survived?\"}"
```

You should get a JSON response with `answer` and (optionally) `chart_base64`.

---

### 5. Run the frontend (Streamlit)

In a **new terminal**, from the project root:

```bash
cd frontend
streamlit run app.py
```

This starts the Streamlit app (typically at `http://localhost:8501`).

The Streamlit app:

- Provides a chat-style interface.
- Sends your question to the FastAPI backend `/chat` endpoint.
- Displays the text answer.
- If the backend returns a chart (as base64 PNG), it displays the chart under the answer.

---

### 6. How it works (high level)

- `backend/agent.py`
  - Loads `titanic.csv` into a pandas `DataFrame`.
  - Creates a LangChain **pandas dataframe agent** with `ChatOpenAI`.
  - Allows the agent to execute Python/matplotlib code to explore and plot the data.
  - After each question, it checks if a matplotlib figure was created and, if so, serializes it to PNG bytes.

- `backend/main.py`
  - Defines a FastAPI app with a `POST /chat` endpoint.
  - Accepts `{"question": "<your question>"}`.
  - Calls the agent and returns:
    - `answer`: text from the agent.
    - `chart_base64`: base64 PNG of the chart (or `null` if none).

- `frontend/app.py`
  - Simple Streamlit chat UI using `st.chat_message` and `st.chat_input`.
  - Sends questions to `http://127.0.0.1:8000/chat`.
  - Renders text and, when present, decodes `chart_base64` and displays the chart.

---

### 7. Example questions to try

- "How many passengers are in the dataset?"
- "What percentage of passengers survived?"
- "Show a bar chart of survival rate by passenger class."
- "Plot the age distribution of passengers."
- "Compare survival rates between men and women."

These kinds of questions should produce both textual answers and, when appropriate, charts rendered in the Streamlit UI.

