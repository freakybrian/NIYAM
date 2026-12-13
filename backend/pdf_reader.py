import pickle
from pathlib import Path

import pytesseract
import pypdfium2 as pdfium
from pypdf import PdfReader

# Keep paths independent of the PowerShell working directory.
BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_BASE = BASE_DIR / "knowledge_base"
PDF_CACHE_FILE = BASE_DIR / "pdf_text_cache.pkl"

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

OCR_LANGUAGES = "eng+hin+guj+mar"
MIN_TEXT_LENGTH = 40

AUTHORITY_MAPPING = {
    "BOB": "Bank of Baroda",
    "RBI": "Reserve Bank of India",
    "Government": "Central Government",
    "State Govt": "State Government",
}


def read_pdf(pdf_path):
    print(f"\nProcessing: {pdf_path.name}")
    rendered_pdf = None

    try:
        reader = PdfReader(str(pdf_path))

        relative_path = pdf_path.relative_to(KNOWLEDGE_BASE)
        source_folder = relative_path.parts[0] if relative_path.parts else "Unclassified"
        source_authority = AUTHORITY_MAPPING.get(source_folder, "Unclassified")

        document = {
            "filename": pdf_path.name,
            "path": str(pdf_path),
            "source_path": relative_path.as_posix(),
            "source_folder": source_folder,
            "source_authority": source_authority,
            "total_pages": len(reader.pages),
            "pages": [],
        }

        for page_index, page in enumerate(reader.pages):
            page_number = page_index + 1
            extracted_text = page.extract_text() or ""
            method = "TEXT EXTRACTION"

            # Only initialise PDFium when OCR is actually needed.
            if len(extracted_text.strip()) < MIN_TEXT_LENGTH:
                method = "OCR"

                if rendered_pdf is None:
                    rendered_pdf = pdfium.PdfDocument(str(pdf_path))

                pdf_page = rendered_pdf[page_index]
                image = None

                try:
                    image = pdf_page.render(scale=2).to_pil()
                    extracted_text = pytesseract.image_to_string(
                        image,
                        lang=OCR_LANGUAGES,
                    )
                finally:
                    if image is not None:
                        image.close()
                    pdf_page.close()

            document["pages"].append({
                "page_number": page_number,
                "text": extracted_text.strip(),
                "method": method,
            })
            print(f"Page {page_number}: {method}")

        return document

    except Exception as error:
        print(f"Could not read {pdf_path.name}: {error}")
        return None

    finally:
        if rendered_pdf is not None:
            rendered_pdf.close()


def _save_cache(cache_data):
    temporary_file = PDF_CACHE_FILE.with_name(PDF_CACHE_FILE.name + ".tmp")
    with open(temporary_file, "wb") as file:
        pickle.dump(cache_data, file, protocol=pickle.HIGHEST_PROTOCOL)
    temporary_file.replace(PDF_CACHE_FILE)


def load_knowledge_base(force_refresh=False):
    """Load extracted PDF text from cache; OCR only new or changed PDFs."""
    documents = []

    if not KNOWLEDGE_BASE.exists():
        print(f"Knowledge base folder not found: {KNOWLEDGE_BASE}")
        return documents

    pdf_files = sorted(KNOWLEDGE_BASE.rglob("*.pdf"))
    print(f"\nPDF files found: {len(pdf_files)}")

    cached_documents = {}
    if not force_refresh and PDF_CACHE_FILE.exists():
        try:
            with open(PDF_CACHE_FILE, "rb") as file:
                cached_data = pickle.load(file)
            cached_documents = cached_data.get("documents", {})
        except (OSError, EOFError, pickle.UnpicklingError, AttributeError, TypeError):
            print("PDF text cache could not be read. Reprocessing PDFs.")

    updated_cache = {}

    for pdf_path in pdf_files:
        relative_path = pdf_path.relative_to(KNOWLEDGE_BASE).as_posix()
        stat = pdf_path.stat()
        signature = (stat.st_size, stat.st_mtime_ns)

        cached_entry = cached_documents.get(relative_path)

        if (
            not force_refresh
            and cached_entry
            and cached_entry.get("signature") == signature
        ):
            document = cached_entry.get("document")
            if document:
                print(f"Using extracted-text cache: {pdf_path.name}")
                updated_cache[relative_path] = cached_entry
                documents.append(document)
                continue

        document = read_pdf(pdf_path)
        if document:
            updated_cache[relative_path] = {
                "signature": signature,
                "document": document,
            }
            documents.append(document)

    # Removed PDFs are automatically dropped from the refreshed cache.
    _save_cache({"documents": updated_cache})
    return documents


if __name__ == "__main__":
    print("\nNIYAM PDF READER WITH OCR")
    print("=========================")

    documents = load_knowledge_base()
    total_pages = sum(len(doc["pages"]) for doc in documents)
    ocr_pages = sum(
        page["method"] == "OCR"
        for doc in documents
        for page in doc["pages"]
    )
    text_pages = total_pages - ocr_pages
    pages_with_text = sum(
        bool(page["text"])
        for doc in documents
        for page in doc["pages"]
    )

    print("\n=========================")
    print("READING SUMMARY")
    print("=========================")
    print(f"Documents read: {len(documents)}")
    print(f"Total pages: {total_pages}")
    print(f"Pages using OCR: {ocr_pages}")
    print(f"Pages using text extraction: {text_pages}")
    print(f"Pages with extracted text: {pages_with_text}")

    for document in documents:
        for page in document["pages"]:
            if page["text"]:
                print("\nSAMPLE EXTRACTED TEXT")
                print("--------------------")
                print(f"Document: {document['filename']}")
                print(f"Authority: {document['source_authority']}")
                print(f"Page: {page['page_number']}")
                print(page["text"][:1500])
                raise SystemExit(0)
