# main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
import os
import json
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np

# ---------- Setup ----------

load_dotenv()

AIPIPE_KEY = os.getenv("AIPIPE_KEY")
AIPIPE_URL = os.getenv("AIPIPE_URL", "https://aipipe.org/openai/v1")
MODEL_NAME = os.getenv("MODEL", "google/gemini-1.5-flash")

if not AIPIPE_KEY:
    raise RuntimeError("AIPIPE_KEY is missing in .env")

print("USING AIPIPE_URL =", AIPIPE_URL)

client = OpenAI(
    api_key=AIPIPE_KEY,
    base_url=AIPIPE_URL,
)

# Load posts and index
with open("data/posts.json", "r", encoding="utf-8") as f:
    POSTS = json.load(f)

index = faiss.read_index("index.faiss")

embedder = SentenceTransformer("all-MiniLM-L6-v2")

app = FastAPI()

# Allow requests from your frontend
origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,     # or ["*"] during development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Helpers ----------

def search_posts(question: str, k: int = 5):
    """Return top-k contexts with FAISS scores."""
    q_vec = embedder.encode([question]).astype("float32")
    D, I = index.search(q_vec, k)
    contexts = []

    for dist, idx in zip(D[0], I[0]):
        if idx == -1:
            continue
        post = POSTS[idx]
        contexts.append({
            "post_id": post["id"],
            "topic_title": post["topic"],
            "excerpt": post["text"][:300],
            "url": post["url"],
            "score": float(dist),
        })
    return contexts

class AskRequest(BaseModel):
    question: str

class AskResponse(BaseModel):
    answer: str
    contexts: list

# ---------- Endpoints ----------

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest):
    question = body.question.strip()
    if not question:
        return {
            "answer": "Please enter a question.",
            "contexts": [],
        }

    # 1) Retrieve relevant posts
    contexts = search_posts(question, k=5)

    # 2) If nothing retrieved, use hard fallback
    if not contexts:
        return {
            "answer": (
                "I couldn't find relevant posts in the forum. "
                "You may want to ask this as a new question."
            ),
            "contexts": [],
        }

    # 3) Build context string for the LLM
    context_text = ""
    for i, c in enumerate(contexts, start=1):
        context_text += (
            f"[{i}] Title: {c['topic_title']}\n"
            f"Excerpt: {c['excerpt']}\n\n"
        )

    system_prompt = (
    "You are a Q&A assistant for the IITM BS reading club forum.\n"
    "- You are given some forum posts as context.\n"
    "- Your job is to answer the user's question using ONLY those posts.\n"
    "- If you can reasonably infer an answer from the posts, then GIVE THE ANSWER.\n"
    "- Do NOT be over-cautious: if the posts mention related ideas (habits, focus, "
    "productivity, coding practice, applying concepts in IITM BS), you should use them "
    "to write a short helpful answer.\n"
    "- ONLY if the posts are completely unrelated to the question and you truly cannot "
    "answer, then reply exactly with:\n"
    "  'Not discussed in the forum posts. You may want to ask this as a new question.'\n\n"
    "When you do answer, you may refer to the snippets as [1], [2], etc. "
    "Do not mention the word 'context' in your final answer."
)


    user_prompt = (
        f"Question:\n{question}\n\n"
        f"Forum posts:\n{context_text}"
    )

    # 4) Call LLM via AIPipe/OpenRouter
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    answer = resp.choices[0].message.content.strip()

    return {
        "answer": answer,
        "contexts": contexts,
    }
