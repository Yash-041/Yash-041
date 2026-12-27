"""The words on the text cards. **Double stars** mark a phrase that gets highlighted.

Edit here, then run scripts/theme.py. Stick to plain keyboard characters: the embedded
fonts only contain those. If you change a card, update its alt text in README.md too.
"""

FACTS = [("Studying", "B.Tech CSE, 2023-2027"), ("Certified", "OCI 2025 AI Foundations"),
         ("Based in", "Ghaziabad, India"), ("Open to", "Software and AI roles")]

CARDS = {
    "about-me": {
        "lead": "I build AI software that can show where its answers come from: a tutor that cites the page, and a code explorer that points to the source line.",
        "rows": [
            ("What I do", "Design models, generative AI systems and predictive pipelines, and **take them through to deployment**. Mostly Python, FastAPI, LangGraph and vector search."),
            ("Recently", "Six months as an **AI/ML engineer intern** at Tridevum Technology, building async AI services and document retrieval."),
            ("Right now", "Developing **CODEREVEAL**, evaluating **PrepMind** for a research paper, and writing Volume 2 of my book."),
        ],
    },
    "experience": {
        "title": "AI/ML Engineer Intern",
        "note": "Tridevum Technology, Delhi-NCR. February to August 2026",
        "rows": [
            ("Async AI services", "Built asynchronous Python services with **FastAPI** for the OpenAI and Gemini APIs, with **rate limiting, retries and structured logging**."),
            ("Enterprise RAG", "Engineered retrieval over company knowledge bases using **ChromaDB** and **semantic chunking**, so searches return the right context."),
            ("Structured outputs", "Enforced **JSON Schema** on model answers to curb hallucinations, and shipped evaluation dashboards in **Streamlit**."),
        ],
        "tags": ["FastAPI", "OpenAI", "Gemini", "ChromaDB", "Streamlit"],
    },
    "books": {
        "title": "Code in Python, Think in AI",
        "note": "Co-authored with Kripa Shankar Sharma",
        "rows": [
            ("Volume 1", "Python fundamentals meet AI engineering: **OOP, AsyncIO, algorithmic problem-solving** and clean workflows. On **Amazon, Flipkart and NotionPress**."),
            ("Volume 2", "The full path to production: **enterprise RAG, agentic workflows**, FastAPI model serving, Docker and evaluation pipelines. Being written now."),
        ],
    },
}
