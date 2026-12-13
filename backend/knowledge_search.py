import re

from pdf_reader import load_knowledge_base


STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and",
    "or", "of", "to", "in", "for", "on", "with", "what",
    "how", "can", "could", "please", "tell", "me", "about",
    "under", "this", "that", "from", "by",
}


def extract_keywords(text):
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    ]


def search_documents(question, documents, max_results=5):
    keywords = extract_keywords(question)
    if not keywords:
        return []

    results = []

    for document in documents:
        for page in document["pages"]:
            page_text = page["text"]
            if not page_text.strip():
                continue

            searchable_text = page_text.lower()
            score = sum(searchable_text.count(keyword) for keyword in keywords)

            if score > 0:
                results.append({
                    "filename": document["filename"],
                    "source_path": document.get("source_path", document["filename"]),
                    "source_folder": document.get("source_folder", "Unclassified"),
                    "source_authority": document.get("source_authority", "Unclassified"),
                    "page_number": page["page_number"],
                    "score": score,
                    "text": page_text,
                })

    results.sort(key=lambda result: result["score"], reverse=True)
    return results[:max_results]


if __name__ == "__main__":
    print("\nNIYAM KNOWLEDGE SEARCH")
    documents = load_knowledge_base()
    print(f"Loaded {len(documents)} documents.")

    question = input("\nEnter your search question: ").strip()
    results = search_documents(question, documents)

    if not results:
        print("No matching information found.")
    else:
        for index, result in enumerate(results, start=1):
            print(f"\nResult {index}")
            print(f"Document: {result['filename']}")
            print(f"Authority: {result['source_authority']}")
            print(f"Page: {result['page_number']}")
            print(f"Relevance score: {result['score']}")
            print(result["text"][:1200])
