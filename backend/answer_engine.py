
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pdf_reader import BASE_DIR, load_knowledge_base
from semantic_search import load_or_build_index, search_knowledge


load_dotenv(BASE_DIR / ".env")

MODEL = "gemini-3.8-flash"

_client = None


def get_client():
    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY was not found. "
                "Check the .env file in the backend folder."
            )

        _client = genai.Client(api_key=api_key)

    return _client


def normalise(text):
    """Normalise text to improve quotation matching."""

    text = (text or "").lower()

    # Join words split across lines by PDF extraction/OCR.
    text = re.sub(r"-\s*\n\s*", "", text)

    # Remove punctuation and whitespace differences.
    text = re.sub(r"[^a-z0-9]+", "", text)

    return text


def verify_evidence(evidence, search_results):
    """
    Verify each generated quotation against the exact
    retrieved PDF page.
    """

    verified = []

    if not evidence:
        return verified

    if "NO_SUPPORTING_EVIDENCE" in evidence.upper():
        return verified

    fact_blocks = re.split(
        r"(?im)^\s*FACT\s+\d+\s*:\s*",
        evidence
    )

    for block in fact_blocks:

        if not block.strip():
            continue

        source_match = re.search(
            r"(?im)^\s*Source:\s*(.+?)\s*$",
            block
        )

        page_match = re.search(
            r"(?im)^\s*PDF Page:\s*(\d+)\s*$",
            block
        )

        # Extract Statement from its own line.
        statement_match = re.search(
            r"(?im)^\s*Statement:\s*(.+?)\s*$",
            block
        )

        # Extract the quotation from its own line.
        quote_match = re.search(
            r"(?im)^\s*Evidence from document:\s*(.+?)\s*$",
            block
        )

        if not source_match or not page_match or not quote_match:
            continue

        source = source_match.group(1).strip()
        page_number = int(page_match.group(1))
        quotation = quote_match.group(1).strip()

        # Remove wrapping quotation marks.
        if (
            len(quotation) >= 2
            and quotation[0] == quotation[-1]
            and quotation[0] in {'"', "'"}
        ):
            quotation = quotation[1:-1].strip()

        # Find the exact source page.
        matching_page = next(
            (
                result for result in search_results
                if result.get("filename") == source
                and result.get("page_number") == page_number
            ),
            None
        )

        if matching_page is None:
            continue

        normalised_quote = normalise(quotation)
        normalised_page = normalise(
            matching_page.get("text", "")
        )

        # Verify the quotation against the original page.
        if (
            normalised_quote
            and len(normalised_quote) >= 20
            and normalised_quote in normalised_page
        ):

            statement = (
                statement_match.group(1).strip()
                if statement_match else ""
            )

            if not statement:
                continue

            verified.append({
                "statement": statement,
                "source": source,
                "page_number": page_number,
                "source_authority": matching_page.get(
                    "source_authority", "Unclassified"
                ),
                "quotation": quotation
            })

    return verified


def generate_answer(question, search_results):

    if not search_results:
        return (
            "I could not find relevant information "
            "in the available knowledge base."
        )

    # Prepare retrieved pages for Gemini.
    context_parts = []

    for result in search_results[:6]:
        context_parts.append(
            f"""
Source: {result.get("filename", "Unknown")}
PDF Page: {result.get("page_number", "Unknown")}
Authority: {result.get("source_authority", "Not specified")}

Document Content:
{result.get("text", "")}

----------------------------------------
"""
        )

    context = "\n".join(context_parts)

    prompt = f"""
You are NIYAM, an internal banking knowledge assistant.

Extract accurate and relevant facts from the supplied
official documents to answer the employee's question.

QUESTION:
{question}

DOCUMENTS:
{context}

STRICT INSTRUCTIONS:

1. Use only information explicitly supported by the documents.
2. Do not use outside knowledge or make assumptions.
3. Extract only facts relevant to the question.
4. Each fact must contain:
   - A concise factual statement.
   - The exact source filename.
   - The exact PDF page number.
   - An exact, continuous quotation copied from that page.
5. Do not modify, correct, translate or paraphrase quotations.
6. Do not combine evidence from different pages into one fact.
7. Do not invent source names or page numbers.
8. Return a maximum of 6 relevant facts.
9. If no relevant fact is available, return exactly:
   NO_SUPPORTING_EVIDENCE

Use this exact format:

FACT 1:
Source: exact_filename.pdf
PDF Page: 1
Statement: Concise factual statement.
Evidence from document: "Exact continuous quotation from the document."

FACT 2:
Source: exact_filename.pdf
PDF Page: 2
Statement: Another factual statement.
Evidence from document: "Exact continuous quotation from the document."

Return only the FACT blocks or NO_SUPPORTING_EVIDENCE.
"""

    # Stage 1: Single Gemini generation call.
    print(f"NIYAM timing | Retrieved pages: {len(search_results)}")
    print(f"NIYAM timing | Prompt characters: {len(prompt):,}")
    print(f"NIYAM timing | Document context characters: {len(context):,}")

    generation_start = time.perf_counter()

    response = get_client().models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.LOW
            )
        )
    )

    generation_time = time.perf_counter() - generation_start

    evidence = response.text.strip() if response.text else ""

    print(
        f"NIYAM timing | Gemini generation: "
        f"{generation_time:.2f} seconds"
    )

    print("NIYAM timing | Gemini usage:", response.usage_metadata)

    if not evidence or "NO_SUPPORTING_EVIDENCE" in evidence.upper():
        return (
            "The available knowledge base does not contain "
            "sufficient supporting information to answer this question."
        )

    # Stage 2: Verify quotations locally.
    verification_start = time.perf_counter()

    verified_evidence = verify_evidence(
        evidence,
        search_results
    )

    verification_time = time.perf_counter() - verification_start

    print(
        f"NIYAM timing | Evidence verification: "
        f"{verification_time:.2f} seconds"
    )

    if not verified_evidence:
        return (
            "I could not verify the extracted evidence against "
            "the original document pages. Please try rephrasing "
            "your question."
        )


    # Stage 3: Format verified facts locally.
    # No second Gemini generation call.

    answer = "Based on the available Bank of Baroda documents:\n\n"

    references = []
    fact_number = 0

    for fact in verified_evidence:

        statement = fact.get("statement", "").strip()
        source = fact.get("source", "").strip()
        page = str(fact.get("page_number", "")).strip()

        if not statement or not source or not page:
            continue

        fact_number += 1

        # Show only the answer, not source or quotation.
        answer += f"{fact_number}. {statement}\n\n"

        # Keep references separately.
        reference = f"{source}, Page {page}"

        if reference not in references:
            references.append(reference)

    if fact_number == 0:
        return (
            "I could not format the verified evidence into an answer."
        )

    answer += "References:\n"

    for reference in references:
        answer += f"- {reference}\n"

    return answer.strip()



def main():

    print("\n======================================")
    print("             NIYAM")
    print("     Banking Knowledge Assistant")
    print("======================================")

    print("\nLoading knowledge base...")

    documents = load_knowledge_base()

    print(f"Documents loaded: {len(documents)}")

    if not documents:
        print("No PDF documents found in the knowledge base.")
        return

    total_pages = sum(
        len(document["pages"])
        for document in documents
    )

    print(f"Total PDF pages: {total_pages}")

    print("\nLoading semantic knowledge index...")

    knowledge_index = load_or_build_index(documents)

    print(f"Indexed pages: {len(knowledge_index)}")

    print("\n======================================")
    print("NIYAM IS READY")
    print("======================================")

    print("\nType 'exit' to close NIYAM.")

    while True:

        question = input("\nEmployee: ").strip()

        if question.lower() in {"exit", "quit", "stop"}:
            print("\nNIYAM session ended.")
            break

        if not question:
            continue

        try:

            retrieval_start = time.perf_counter()

            search_results = search_knowledge(
                question,
                knowledge_index
            )

            retrieval_time = time.perf_counter() - retrieval_start

            print(
                f"NIYAM timing | Retrieval: "
                f"{retrieval_time:.2f} seconds"
            )

            if not search_results:
                print(
                    "\nNIYAM: No relevant information was found."
                )
                continue

            print("\nNIYAM is checking the source documents...")

            answer = generate_answer(
                question,
                search_results
            )

            print("\n======================================")
            print("NIYAM:")
            print("======================================")
            print(answer)
            print("\n======================================")

        except Exception as error:

            print("\nUnable to generate an answer.")
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
