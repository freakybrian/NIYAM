import hashlib
import os
import pickle
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors

from pdf_reader import KNOWLEDGE_BASE, load_knowledge_base


BASE_DIR = Path(__file__).resolve().parent
CACHE_FILE = BASE_DIR / "semantic_index.pkl"
PROGRESS_FILE = BASE_DIR / "semantic_progress.pkl"

MODEL = "gemini-embedding-2"
MAX_RESULTS = 12
MIN_SIMILARITY = 0.0
MAX_RETRIES = 2
SHOW_DIAGNOSTICS = False

load_dotenv(BASE_DIR / ".env")
_client = None


def get_client():
    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY was not found. Check the .env file in the backend folder."
            )
        _client = genai.Client(api_key=api_key)

    return _client


def generate_embedding(text):
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = get_client().models.embed_content(
                model=MODEL,
                contents=text,
            )
            return response.embeddings[0].values

        except errors.APIError as error:
            if error.code != 429 or attempt >= MAX_RETRIES:
                raise

            # Short retry for temporary rate limiting. Daily quota exhaustion
            # will still fail quickly rather than making the user wait minutes.
            wait_time = 5 * (attempt + 1)
            print(f"Embedding rate limit. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    raise RuntimeError("Unable to generate the query embedding.")


def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))
    magnitude_a = sum(a * a for a in vector_a) ** 0.5
    magnitude_b = sum(b * b for b in vector_b) ** 0.5

    if not magnitude_a or not magnitude_b:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def _document_identity(document):
    relative_path = document.get("source_path")
    if not relative_path:
        try:
            relative_path = Path(document["path"]).relative_to(KNOWLEDGE_BASE).as_posix()
        except (KeyError, ValueError):
            relative_path = document["filename"]
    return relative_path


def create_document_fingerprint(documents):
    fingerprint = hashlib.sha256()

    for document in sorted(documents, key=_document_identity):
        metadata = (
            _document_identity(document),
            document.get("filename", ""),
            document.get("source_folder", ""),
            document.get("source_authority", ""),
            str(document.get("total_pages", 0)),
        )

        for value in metadata:
            fingerprint.update(str(value).encode("utf-8"))
            fingerprint.update(b"\0")

        for page in document["pages"]:
            fingerprint.update(str(page["page_number"]).encode("utf-8"))
            fingerprint.update(b"\0")
            fingerprint.update(page["text"].encode("utf-8"))
            fingerprint.update(b"\0")

    return fingerprint.hexdigest()


def create_legacy_fingerprint(documents):
    """Reproduce the previous fingerprint to migrate an existing cache."""
    fingerprint = hashlib.sha256()

    for document in sorted(documents, key=lambda item: item["filename"]):
        fingerprint.update(document["filename"].encode("utf-8"))
        fingerprint.update(str(document["total_pages"]).encode("utf-8"))

        for page in document["pages"]:
            fingerprint.update(str(page["page_number"]).encode("utf-8"))
            fingerprint.update(page["text"].encode("utf-8"))

    return fingerprint.hexdigest()


def save_pickle_safely(path, data):
    temporary_file = path.with_name(path.name + ".tmp")
    with open(temporary_file, "wb") as file:
        pickle.dump(data, file, protocol=pickle.HIGHEST_PROTOCOL)
    temporary_file.replace(path)


def _metadata_lookup(documents):
    lookup = {}
    for document in documents:
        for page in document["pages"]:
            key = (
                document["filename"],
                page["page_number"],
                page["text"].strip(),
            )
            lookup[key] = {
                "source_path": _document_identity(document),
                "source_folder": document.get("source_folder", "Unclassified"),
                "source_authority": document.get("source_authority", "Unclassified"),
                "method": page.get("method", "Unknown"),
            }
    return lookup


def migrate_cached_index(knowledge_index, documents):
    """Attach source metadata to old cached embeddings without re-embedding."""
    lookup = _metadata_lookup(documents)
    migrated = []

    for item in knowledge_index:
        key = (
            item.get("filename"),
            item.get("page_number"),
            item.get("text", "").strip(),
        )
        metadata = lookup.get(key)

        if metadata is None:
            return None

        migrated_item = dict(item)
        migrated_item.update(metadata)
        migrated.append(migrated_item)

    return migrated


def save_progress(fingerprint, knowledge_index):
    save_pickle_safely(PROGRESS_FILE, {
        "fingerprint": fingerprint,
        "knowledge_index": knowledge_index,
    })


def build_knowledge_index(documents, fingerprint):
    knowledge_index = []
    total_pages = sum(len(doc["pages"]) for doc in documents)

    if PROGRESS_FILE.exists():
        try:
            with open(PROGRESS_FILE, "rb") as file:
                saved_data = pickle.load(file)

            if saved_data.get("fingerprint") == fingerprint:
                knowledge_index = saved_data.get("knowledge_index", [])
                print(
                    f"Resuming indexing: {len(knowledge_index)} pages already embedded."
                )
        except (OSError, EOFError, pickle.UnpicklingError, AttributeError, KeyError, TypeError):
            print("Previous progress cache is unreadable. Starting a fresh index.")

    completed_pages = {
        (item.get("source_path"), item["page_number"])
        for item in knowledge_index
    }

    processed = len(completed_pages)
    print(f"Pages to index: {max(total_pages - processed, 0)}")

    for document in documents:
        source_path = _document_identity(document)

        for page in document["pages"]:
            page_key = (source_path, page["page_number"])
            if page_key in completed_pages:
                continue

            text = page["text"].strip()
            if not text:
                continue

            print(
                f"Embedding {processed + 1}: "
                f"{document['filename']} | Page {page['page_number']}"
            )

            embedding = generate_embedding(text)

            knowledge_index.append({
                "filename": document["filename"],
                "page_number": page["page_number"],
                "text": text,
                "embedding": embedding,
                "source_path": source_path,
                "source_folder": document.get("source_folder", "Unclassified"),
                "source_authority": document.get("source_authority", "Unclassified"),
                "method": page.get("method", "Unknown"),
            })

            completed_pages.add(page_key)
            processed += 1
            save_progress(fingerprint, knowledge_index)

    return knowledge_index


def load_or_build_index(documents):
    fingerprint = create_document_fingerprint(documents)
    legacy_fingerprint = create_legacy_fingerprint(documents)

    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "rb") as file:
                cached_data = pickle.load(file)

            cached_index = cached_data.get("knowledge_index", [])

            if cached_data.get("fingerprint") == fingerprint:
                print("Saved semantic index is up to date.")
                return cached_index

            # Important: preserve the existing embeddings when only metadata
            # changed. This avoids spending API quota embedding all PDF pages again.
            if cached_data.get("fingerprint") == legacy_fingerprint:
                migrated_index = migrate_cached_index(cached_index, documents)

                if migrated_index is not None:
                    print("Updating source metadata in the existing index (no re-embedding).")
                    save_pickle_safely(CACHE_FILE, {
                        "fingerprint": fingerprint,
                        "knowledge_index": migrated_index,
                    })
                    return migrated_index

        except (OSError, EOFError, pickle.UnpicklingError, AttributeError, KeyError, TypeError):
            print("Existing semantic cache could not be read.")

    print("Building or resuming semantic index...")
    knowledge_index = build_knowledge_index(documents, fingerprint)

    save_pickle_safely(CACHE_FILE, {
        "fingerprint": fingerprint,
        "knowledge_index": knowledge_index,
    })

    if PROGRESS_FILE.exists():
        PROGRESS_FILE.unlink()

    print("Semantic index saved.")
    return knowledge_index



import re


def calculate_keyword_score(question, page_text):
    """
    Score a PDF page using topic phrases and keyword overlap.
    Designed for residential rooftop solar and solar financing.
    """

    stop_words = {
        "what", "are", "is", "the", "of", "and", "for",
        "in", "to", "a", "an", "on", "with", "under",
        "explain", "tell", "me", "about", "please",
        "how", "can", "will", "would", "does", "do",
        "my", "i", "we", "you", "any", "there",
        "need", "required", "requirements", "details"
    }

    question_lower = question.lower()
    text = page_text.lower()

    question_words = {
        word for word in re.findall(r"\w+", question_lower)
        if len(word) > 2 and word not in stop_words
    }

    page_words = set(re.findall(r"\w+", text))

    if not question_words:
        return 0.0

    matched_words = question_words.intersection(page_words)
    word_score = len(matched_words) / len(question_words)

    # Related terminology helps when the question and PDF
    # use different words for the same subject.
    topic_groups = {
        "subsidy": [
            "subsidy", "subsidies", "central financial assistance",
            "cfa", "financial assistance", "incentive"
        ],
        "loan": [
            "loan", "financing", "finance", "credit facility",
            "bank loan", "financial assistance"
        ],
        "interest": [
            "interest rate", "rate of interest", "roi",
            "repo rate", "floating rate", "fixed rate"
        ],
        "tenure": [
            "tenure", "repayment period", "repayment",
            "loan period", "months"
        ],
        "documents": [
            "documents", "documentation", "kyc",
            "electricity bill", "bank statement",
            "salary slip", "income tax return", "quotation"
        ],
        "eligibility": [
            "eligibility", "eligible", "residential consumer",
            "residential household", "individual applicant",
            "conditions"
        ],
        "solar": [
            "rooftop solar", "solar photovoltaic",
            "grid connected", "solar installation",
            "solar system", "renewable energy"
        ],
        "vendor": [
            "vendor", "empanelled vendor", "registered vendor",
            "discom", "installer"
        ],
        "capacity": [
            "kw", "kilowatt", "capacity", "system size"
        ],
        "margin": [
            "margin", "own contribution", "loan amount",
            "project cost"
        ]
    }

    # Identify relevant topics in the question.
    relevant_groups = []

    for group, phrases in topic_groups.items():
        if group in question_lower or any(
            phrase in question_lower for phrase in phrases
        ):
            relevant_groups.append((group, phrases))

    topic_score = 0.0

    if relevant_groups:
        matched_groups = 0

        for group, phrases in relevant_groups:
            if any(phrase in text for phrase in phrases):
                matched_groups += 1

        topic_score = matched_groups / len(relevant_groups)

    # Exact phrase matches receive an additional boost.
    important_phrases = [
        "pm surya ghar",
        "muft bijli yojana",
        "rooftop solar",
        "central financial assistance",
        "bank of baroda",
        "solar loan",
        "standalone solar",
        "composite solar",
        "rate of interest",
        "maximum tenure",
        "maximum loan amount",
        "margin",
        "processing fee",
        "electricity bill",
        "empanelled vendor"
    ]

    phrase_score = 0.0

    for phrase in important_phrases:
        if phrase in question_lower and phrase in text:
            phrase_score = max(phrase_score, 1.0)

    return min(
        1.0,
        word_score * 0.45
        + topic_score * 0.35
        + phrase_score * 0.20
    )


def search_knowledge(question, knowledge_index):

    if not question.strip():
        return []

    print("\nSearching the knowledge base...")

    question_embedding = generate_embedding(question)

    results = []

    for item in knowledge_index:

        semantic_score = cosine_similarity(
            question_embedding,
            item["embedding"]
        )

        keyword_score = calculate_keyword_score(
            question,
            item["text"]
        )

        combined_score = (
            semantic_score * 0.65
            + keyword_score * 0.35
        )

        results.append({
            "filename": item["filename"],
            "page_number": item["page_number"],
            "score": combined_score,
            "semantic_score": semantic_score,
            "keyword_score": keyword_score,
            "text": item["text"],
            "source_path": item.get("source_path", item["filename"]),
            "source_folder": item.get("source_folder", "Unclassified"),
            "source_authority": item.get(
                "source_authority", "Unclassified"
            ),
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    if SHOW_DIAGNOSTICS:
        print("\nTop retrieval matches:")

        for number, item in enumerate(results[:MAX_RESULTS], start=1):
            print(
                f"\n{number}. {item['filename']}"
                f"\n   Authority: {item['source_authority']}"
                f"\n   Page: {item['page_number']}"
                f"\n   Combined: {item['score']:.4f}"
                f"\n   Semantic: {item['semantic_score']:.4f}"
                f"\n   Keyword: {item['keyword_score']:.4f}"
            )

    return results[:MAX_RESULTS]




def main():
    print("\nNIYAM SEMANTIC SEARCH")
    documents = load_knowledge_base()
    print(f"Documents loaded: {len(documents)}")
    print(f"Pages loaded: {sum(len(doc['pages']) for doc in documents)}")

    knowledge_index = load_or_build_index(documents)
    print(f"Indexed pages: {len(knowledge_index)}")

    while True:
        question = input("\nEnter your question (or type 'exit'): ").strip()

        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        try:
            results = search_knowledge(question, knowledge_index)
            if not results:
                print("No sufficiently relevant pages found.")
                continue

            for number, result in enumerate(results, start=1):
                print(f"\nResult {number}")
                print(f"Document: {result['filename']}")
                print(f"Authority: {result['source_authority']}")
                print(f"Page: {result['page_number']}")
                print(f"Similarity: {result['score']:.4f}")
                print(result["text"][:1200])

        except Exception as error:
            print(f"Search failed: {error}")


if __name__ == "__main__":
    main()
