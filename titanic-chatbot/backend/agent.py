from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Optional, Tuple

import matplotlib

# Use a non-interactive backend suitable for servers
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402
from langchain_community.chat_models import (  # type: ignore  # noqa: E402
    ChatOllama,
)
from langchain_experimental.agents.agent_toolkits.pandas.base import (  # type: ignore  # noqa: E402
    create_pandas_dataframe_agent,
)

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "titanic.csv"
DATA_URL = (
    "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
)

_df: Optional[pd.DataFrame] = None
_agent = None


def _ensure_datafile() -> Path:
    """
    Ensure that the Titanic CSV exists locally.
    If it is missing, download it from a public source.
    """
    if DATA_PATH.exists():
        return DATA_PATH

    response = requests.get(DATA_URL, timeout=30)
    response.raise_for_status()
    DATA_PATH.write_bytes(response.content)
    return DATA_PATH


def _load_dataframe() -> pd.DataFrame:
    global _df
    if _df is None:
        csv_path = _ensure_datafile()
        _df = pd.read_csv(csv_path)
    return _df


def _create_agent():
    """
    Create (and cache) the LangChain pandas dataframe agent.
    """
    global _agent
    if _agent is not None:
        return _agent

    df = _load_dataframe()

    # Use a local Ollama chat model.
    # Make sure you have Ollama installed and have pulled the model, e.g.:
    #   ollama pull llama3.1
    llm = ChatOllama(
        model="llama3.1",
        temperature=0,
    )

    # Create the pandas dataframe agent. We explicitly opt in to allowing
    # code execution so the agent can run pandas/matplotlib operations.
    _agent = create_pandas_dataframe_agent(
        llm,
        df,
        verbose=False,
        allow_dangerous_code=True,
    )
    # Be forgiving when the LLM output doesn't exactly match the expected format.
    # This prevents "OUTPUT_PARSING_FAILURE" errors from surfacing to the UI.
    try:
        _agent.handle_parsing_errors = True  # type: ignore[attr-defined]
    except Exception:
        # If this attribute isn't available in this LangChain version,
        # we simply skip it and let the default behavior apply.
        pass
    return _agent


def ask_question(question: str) -> Tuple[str, Optional[bytes]]:
    """
    Run a natural language question through the dataframe agent.

    Returns:
        answer: Textual answer from the agent.
        chart_bytes: PNG bytes of the last matplotlib figure, if one was created.
    """
    agent = _create_agent()

    # Clear any previous figures so we only capture charts from this question.
    plt.close("all")

    answer: str = agent.run(question)

    chart_bytes: Optional[bytes] = None
    fig_nums = plt.get_fignums()
    if fig_nums:
        # Get the current figure and serialize it to PNG bytes
        fig = plt.gcf()
        buffer = BytesIO()
        fig.savefig(buffer, format="png", bbox_inches="tight")
        buffer.seek(0)
        chart_bytes = buffer.read()
        plt.close("all")

    return answer, chart_bytes

