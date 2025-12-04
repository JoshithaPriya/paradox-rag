import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

 #Load posts that fetch.py saved
with open("data/posts.json", "r", encoding="utf-8") as f:
    data = json.load(f)

texts = [d["text"] for d in data]
#Turn all texts into embeddings (vectors)
embeddings = model.encode(texts, show_progress_bar=True)


dim = embeddings.shape[1]   # usually 384
index = faiss.IndexFlatL2(dim)

index.add(np.array(embeddings).astype("float32"))

faiss.write_index(index, "index.faiss")

with open("meta.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Indexed", len(data), "posts")