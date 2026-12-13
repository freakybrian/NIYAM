
import os
import re

from dotenv import load_dotenv
from google import genai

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
    """
    Normalise text to improve quotation matching,
    particularly for OCR-extracted PDF content.
    """

    text = (text or "").lower()

    # Join words split across lines by PDF extraction/OCR.
    text = re.sub(r"-\s*\n\s*", "", text)

    # Remove punctuation and whitespace differences.
    text = re.sub(r"[^a-z0-9]+", "", text)

    return text


def verify_evidence(evidence, search_results):
    """
    Verify that each generated quotation can be found
    on the exact retrieved PDF page.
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

        statement_match = re.search(
            r"(?ims)^\s*Statement:\s*(.+?)\s*(?=^\s*Source:)",
            block
        )

        quote_match = re.search(
            r"(?ims)^\s*Evidence from document:\s*(.+?)\s*$",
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

        matching_page = next(
            (
                result for result in search_results
                if result["filename"] == source
                and result["page_number"] == page_number
            ),
            None
        )

        if matching_page is None:
            continue

        normalised_quote = normalise(quotation)
        normalised_page = normalise(matching_page["text"])

        if (
            normalised_quote
            and len(normalised_quote) >= 20
            and normalised_quote in normalised_page
        ):

            statement = (
                statement_match.group(1).strip()
                if statement_match else ""
            )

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

    context_parts = []

    for result in search_results:

        context_parts.append(
            f"""
Document: {result['filename']}
Authority: {result.get('source_authority', 'Unclassified')}
PDF Page: {result['page_number']}

Document Content:
{result['text']}
"""
        )

    context = "\n-----------------------------\n".join(
        context_parts
    )

    # STAGE 1: Extract document-supported facts.

    evidence_prompt = f"""
You are NIYAM's strict document evidence extraction engine.

EMPLOYEE QUESTION:
{question}

RETRIEVED DOCUMENT PAGES:
{context}

YOUR TASK:
Extract facts from the retrieved pages that directly answer
the employee's question.

STRICT RULES:

1. Use only the supplied document pages.
2. Do not use outside knowledge.
3. Each statement must be supported by its quotation.
4. Copy quotations exactly from the supplied document.
5. A quotation must be continuous and from one PDF page.
6. Preserve amounts, percentages, dates and conditions exactly.
7. Do not assume that a general scheme rule is a Bank of Baroda rule.
8. Clearly distinguish Bank of Baroda information from
   Central Government or State Government information.
9. Do not invent missing interest rates, eligibility,
   loan limits, tenure or documents.
10. Do not combine separate conditions into a new rule.
11. Do not treat an indicative rate as a guaranteed rate.
12. If no useful evidence is available, return exactly:
NO_SUPPORTING_EVIDENCE

ADDITIONAL ACCURACY RULES:

1. Extract only facts explicitly supported by the supplied document text.
2. Every fact must have an exact supporting quotation from the cited PDF page.
3. Never infer eligibility, citizenship, property ownership, or other conditions.
4. Clearly distinguish Central Government benefits, State Government benefits, and Bank of Baroda products.
5. Never assume a state subsidy is additional to the central subsidy unless the document explicitly confirms this.
6. Do not invent subsidy amounts, eligibility conditions, interest rates, loan limits, or document requirements.
7. If a document mentions a scheme but does not establish its amount or conditions, report that the details are not established by the available evidence.
8. Do not describe an interest rate as current unless the document explicitly establishes its effective date or current status.
9. Do not combine details from standalone and composite loan products.
10. If evidence is insufficient, do not generate a FACT for that claim.

OUTPUT FORMAT:

FACT 1:
Statement: [one factual statement]
Source: [exact filename]
PDF Page: [page number]
Evidence from document: [exact continuous quotation]

FACT 2:
Statement: [one factual statement]
Source: [exact filename]
PDF Page: [page number]
Evidence from document: [exact continuous quotation]

Extract only genuinely useful facts.
Do not create empty facts.
"""

    evidence_response = get_client().models.generate_content(
        model=MODEL,
        contents=evidence_prompt
    )

    evidence = evidence_response.text or ""

    if "NO_SUPPORTING_EVIDENCE" in evidence.upper():
        return (
            "The available knowledge base does not contain "
            "sufficient supporting information to answer this question."
        )

    verified_facts = verify_evidence(
        evidence,
        search_results
    )

    if not verified_facts:
        return (
            "I found potentially relevant documents, but could not "
            "verify their supporting quotations. Please check the "
            "original source documents."
        )

    verified_context = []

    for fact in verified_facts:

        verified_context.append(
            f"""
Statement: {fact['statement']}
Source Authority: {fact['source_authority']}
Source Document: {fact['source']}
PDF Page: {fact['page_number']}
Verified Quotation: {fact['quotation']}
"""
        )

    # STAGE 2: Generate a clear answer using verified facts only.

    answer_prompt = f"""
You are NIYAM, a multilingual banking knowledge assistant.

EMPLOYEE QUESTION:
{question}

VERIFIED DOCUMENT FACTS:
{chr(10).join(verified_context)}

INSTRUCTIONS:

1. Respond in the same language as the employee.
2. Use simple, professional language.
3. Use only the verified facts above.
4. Do not add external knowledge or assumptions.
5. Preserve all figures, percentages, dates and conditions.
6. Clearly distinguish Bank of Baroda rules from government scheme rules.
7. If the question has multiple parts, answer each part separately.
8. If a requested detail is missing, explicitly say:
   "This information was not found in the retrieved documents."
9. Do not invent an interest rate, subsidy, loan amount or tenure.
10. Do not present old or indicative information as a confirmed
    current rate.
11. Do not claim that all relevant policies have been reviewed.
12. Include the exact source filename and PDF page for factual claims.
13. Do not invent references.

ADDITIONAL RESPONSE ACCURACY RULES:

1. Use only the verified facts supplied to you. Do not introduce outside knowledge.
2. Do not describe an interest rate as today's confirmed rate merely because it appears in a PDF.
3. If the source does not establish the effective date of a rate, say:
   "The available Bank of Baroda document mentions this rate. Please confirm the applicable rate with the bank before proceeding."
4. Do not claim that Gujarat or another state provides an additional subsidy unless the verified evidence explicitly establishes the amount, conditions, and whether it is additional to central assistance.
5. Clearly distinguish confirmed benefits from details that could not be verified.
6. Never infer citizenship, ownership, eligibility, or other applicant conditions.
7. Keep standalone and composite loan details separate.
8. Mention the source PDF filename and page number for important scheme, subsidy, eligibility, and loan details.
9. If the knowledge base does not contain an answer, clearly say so instead of guessing.
10. Use simple language suitable for a bank employee explaining the information to a customer.
11. Never say "All requested information was found" unless every part of the employee's question has been answered with verified evidence. If any detail is missing, explicitly identify that detail under "Information Not Available".
12. For state subsidies, explain the applicable capacity limit, consumer contribution and eligibility conditions. Do not present a contribution percentage as a fixed subsidy amount.
13. Do not imply that a benefit is automatic for every customer. State the conditions that apply.

PREFERRED ANSWER STRUCTURE:

**Answer**

A concise direct response.

**Important Details**

Use relevant headings such as:
- Scheme and subsidy
- Eligibility
- Bank of Baroda loan details
- Interest rate and repayment tenure
- Required documents
- Application process

Include only headings relevant to the question.

**Information Not Available**

Mention any requested information that could not be verified.

**References**

List the exact source document names and PDF page numbers.

Keep the response concise, practical and easy for a bank employee
to explain to a customer.
"""

    answer_response = get_client().models.generate_content(
        model=MODEL,
        contents=answer_prompt
    )

    return answer_response.text or (
        "I could not generate a response from the verified evidence."
    )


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

    print("\nYou can ask questions about:")
    print("- PM Surya Ghar Yojana")
    print("- Residential rooftop solar subsidy")
    print("- Bank of Baroda solar loans")
    print("- Interest rates and loan tenure")
    print("- Eligibility and required documents")

    print("\nType 'exit' to close NIYAM.")

    while True:

        question = input("\nEmployee: ").strip()

        if question.lower() in {"exit", "quit", "stop"}:
            print("\nNIYAM session ended.")
            break

        if not question:
            continue

        try:

            search_results = search_knowledge(
                question,
                knowledge_index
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
