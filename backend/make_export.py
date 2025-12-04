# make_export.py
# This script SIMULATES an exported Discourse JSON file.
# It creates topics with posts, similar to IITM reading club.

import json
from datetime import datetime, timedelta
import os

N_TOPICS = 50
POSTS_PER_TOPIC = 10

topics = []
start_date = datetime(2024, 1, 1)

for t in range(N_TOPICS):
    topic_id = t + 1
    topic_title = f"Reading Club: Topic {topic_id}"
    topic = {
        "id": topic_id,
        "title": topic_title,
        "slug": f"reading-club-topic-{topic_id}",
        "posts": []
    }

    for p in range(POSTS_PER_TOPIC):
        post_id = topic_id * 1000 + p
        created_at = (start_date + timedelta(days=t)).isoformat()
        topic["posts"].append({
            "id": post_id,
            "username": f"user{p % 15}",
            "cooked": (
                f"This is post {p+1} in {topic_title}. "
                f"We discuss ideas like habits, focus, productivity, coding practice, "
                f"and how to apply these concepts in IITM BS."
            ),
            "created_at": created_at,
        })

    topics.append(topic)

os.makedirs("data", exist_ok=True)
with open("data/reading_club_export.json", "w", encoding="utf-8") as f:
    json.dump({"topics": topics}, f, indent=2, ensure_ascii=False)

print("Saved synthetic export to data/reading_club_export.json")
print("Topics:", len(topics), "Posts:", N_TOPICS * POSTS_PER_TOPIC)
