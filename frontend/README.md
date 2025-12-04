Paradox RAG Assistant
This project implements a Retrieval-Augmented Generation (RAG) system for answering questions based on forum-style discussion data.

Project Purpose:
The objective of this project is to:
Collect discussion data
Build a vector index
Retrieve relevant posts
Generate answers using an LLM
Show sources for every answer
Provide a simple frontend UI
Data Used (Truth clearly stated)
Real IITM Discourse API access was attempted.

However:
API returned 403 Forbidden
Cookies expired frequently
Backend scraping was blocked
No permanent API token is available
So real forum data could NOT be fetched programmatically.

What was done instead:
A custom forum dataset was created manually using a script.

File used:
backend/data/posts.json
This file contains simulated forum discussions about:
Reading club topics
Productivity
Focus
Coding
IITM BS studies
This dataset was created independently and used only to demonstrate the RAG pipeline.

How It Works:
Load forum JSON data
Create embeddings
Store vectors in index
Retrieve similar posts
Feed results to LLM
Generate answer + sources
Display in UI

How To Run:
Install packages:
pip install fastapi uvicorn openai numpy scikit-learn
Generate data:
python fetch.py
Build index:
python build_index.py
Run backend:
uvicorn main:app --reload
Open browser:
frontend/index.html

Limitations:
No real Discourse scraping
Dataset is simulated
Answers depend on dummy data
Live forum not connected

Final Note:
This project demonstrates a complete and working RAG system.
Although live forum access was blocked, the retrieval, indexing, and response logic is fully implemented and functional using self-created data.
