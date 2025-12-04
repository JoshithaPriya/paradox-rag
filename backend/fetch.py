# fetch.py
# Read an exported Discourse-style JSON file and convert it into a flat posts list.

import json
import os

EXPORT_FILE = "data/reading_club_export.json"
OUTPUT_FILE = "data/posts.json"
BASE_URL = "https://discourse.onlinedegree.iitm.ac.in"

def main():
    if not os.path.exists(EXPORT_FILE):
        raise FileNotFoundError(
            f"{EXPORT_FILE} not found. "
            "Run make_export.py or place a real exported JSON file there."
        )

    with open(EXPORT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    topics = data.get("topics", [])
    posts = []

    for topic in topics:
        topic_id = topic["id"]
        title = topic["title"]
        slug = topic.get("slug", f"topic-{topic_id}")
        url = f"{BASE_URL}/t/{slug}/{topic_id}"

        for post in topic.get("posts", []):
            posts.append({
                "id": post["id"],
                "author": post.get("username", ""),
                "text": post.get("cooked", ""),
                "created_at": post.get("created_at", ""),
                "topic": title,
                "url": url,
            })

    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, indent=2, ensure_ascii=False)

    print(f"Converted {len(topics)} topics into {len(posts)} posts.")
    print(f"Wrote cleaned posts to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
