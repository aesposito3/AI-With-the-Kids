from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import os


def parse_chunks(content, filename):
    """Split a markdown file on ## headings into titled chunks."""
    sections = content.split("## ")
    parsed = []
    for section in sections[1:]:
        lines = section.split("\n", 1)
        title = lines[0].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        parsed.append({"title": title, "content": body, "source": filename})
    return parsed


def load_chunks(knowledge_dir):
    """Load all .md files from knowledge_dir and return a flat list of chunks."""
    chunks = []
    for filename in os.listdir(knowledge_dir):
        if filename.endswith(".md"):
            file_path = os.path.join(knowledge_dir, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                chunks.extend(parse_chunks(content, filename))
    return chunks


def build_index(chunks):
    """Fit a TF-IDF vectorizer over all chunks and return (vectorizer, matrix)."""
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(
        [c["title"] + " " + c["content"] for c in chunks]
    )
    return vectorizer, matrix


def retrieve(query, chunks, vectorizer, matrix, top_n=2):
    """Return the top_n most relevant chunks for a given query."""
    query_vec = vectorizer.transform([query])
    scores = cosine_similarity(query_vec, matrix)[0]
    top_indices = np.argsort(scores)[::-1][:top_n]
    return [chunks[i] for i in top_indices]
