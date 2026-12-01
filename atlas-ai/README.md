# Atlas AI
A research analyst can paste a document, ask a question, and download an extractive report. D-number citations identify original document passages. S-number citations identify aggregated rows from an embedded synthetic sales ledger.

From this directory, in a Python 3.11+ virtual environment:

    pip install -r requirements.txt
    uvicorn app:app --port 8001

Open http://localhost:8001. Try asking for booked revenue by stage, then by region. React loads from a pinned CDN release. The local workflow ranks passages by word overlap. To enable LLM tool selection and evidence selection, set OPENAI_API_KEY before starting the server and optionally set ATLAS_MODEL. This mode sends the question and selected evidence to the configured OpenAI service. The tool accepts two grouping dimensions. SQL never accepts model-authored expressions. The report validator checks every returned ID and renders its exact evidence text.
