NIYAM – Banking Knowledge Assistant
Natural-language Intelligence for Your Assistance & Management
NIYAM is an AI-powered banking knowledge assistant built with Google Gemini. It helps bank employees find and understand information from banking policies, regulatory circulars, government schemes and operational guidelines through natural-language queries.
Built with Google Gemini | Google Gemini Hackathon | Team NetZero
________________________________________
1. Problem Statement
Bank employees often need to refer to multiple regulatory circulars, banking policies, government notifications and operational guidelines to resolve queries and make informed decisions.
Finding relevant information across lengthy documents can be time-consuming. It can also make it difficult to quickly identify the applicable source and verify the information.

2. Proposed Solution
NIYAM uses Retrieval-Augmented Generation (RAG) to connect natural-language questions with a document knowledge base.
When an employee asks a question, NIYAM retrieves relevant document pages, uses Google Gemini to extract relevant information, verifies supporting quotations against the retrieved pages, and presents an answer with document references.
The goal is to make institutional and regulatory knowledge easier to discover, understand and verify.

3. Key Features
•	Natural-language queries: Ask questions in everyday language.
•	Document-grounded answers: Generate answers using information retrieved from the knowledge base.
•	Source references: Display document names and PDF page references.
•	Evidence verification: Check extracted quotations against the retrieved source pages before presenting the answer.
•	Centralised knowledge access: Search across the documents available in the configured knowledge base.
•	Multilingual-ready design: Intended to support multilingual banking interactions as the project evolves.

4. Technology Stack
Component	Technology
AI Model	Google Gemini
AI Integration	Gemini API
Backend	Python, FastAPI
Frontend	React, TypeScript
Styling	Tailwind CSS
Retrieval Approach	Retrieval-Augmented Generation (RAG)
Document Processing	PDF Text Extraction and OCR
Semantic Embeddings	Gemini Embedding Model
Frontend Build Tool	Vite

5. How NIYAM Works
1.	An employee submits a question through the NIYAM web interface.
2.	The backend processes the question.
3.	Semantic search retrieves relevant pages from the document knowledge base.
4.	The retrieved document content is sent to Google Gemini.
5.	Gemini extracts relevant facts and supporting quotations.
6.	NIYAM verifies the quotations against the retrieved source pages.
7.	The web interface displays the answer with document references.

6. System Architecture
flowchart TD
    A[Bank Employee] --> B[NIYAM Web Interface]
    B --> C[FastAPI Backend]
    C --> D[Semantic Search]
    D --> E[Document Knowledge Base]
    E --> F[Relevant PDF Pages]
    F --> G[Google Gemini API]
    G --> H[Fact and Evidence Extraction]
    H --> I[Evidence Verification]
    I --> J[Answer with References]
    J --> B
    
7. Project Structure
NIYAM/
├── backend/
│   ├── api.py
│   ├── answer_engine.py
│   ├── semantic_search.py
│   ├── pdf_reader.py
│   ├── requirements.txt
│   └── knowledge_base/
│
├── frontend/
│   └── web-app/
│       ├── src/
│       ├── public/
│       ├── package.json
│       └── vite.config.ts
│
├── README.md
├── .gitignore
└── .env.example
The structure above shows the main application components. Additional configuration and supporting files may be present in the repository.

8. Getting Started
Prerequisites
•	Python
•	Node.js and npm
•	A Google Gemini API key
Clone the Repository
git clone https://github.com/freakybrian/NIYAM.git
cd NIYAM
Backend Setup
Navigate to the backend directory:
cd backend
Create and activate a Python virtual environment:
python -m venv .venv
.venv\Scripts\Activate.ps1
Install the Python dependencies:
pip install -r requirements.txt
Create a .env file inside the backend directory and add your Gemini API key:
GEMINI_API_KEY=your_gemini_api_key
Start the backend server:
uvicorn api:app --host 0.0.0.0 --port 8000
Frontend Setup
Open a second terminal and navigate to the web application directory:
cd frontend/web-app
Install the frontend dependencies:
npm install
Create a .env file inside frontend/web-app and configure the backend API URL:
VITE_API_URL=http://localhost:8000
Start the frontend development server:
npm run dev
Open the local URL displayed by Vite in your browser.

9. Security and Responsible Use
•	Store API credentials in environment variables. Never commit API keys or passwords.
•	Use only documents that are authorised for inclusion in the knowledge base.
•	Do not upload confidential banking information, restricted internal documents or customer data to a public repository.
•	The prototype is intended for demonstration and evaluation. Production use would require bank-approved infrastructure, security controls, access management and data-governance review.

10. Future Scope
Potential areas for further development include:
•	Voice-based employee interactions.
•	Expanded multilingual and code-switched conversations.
•	Automated monitoring of regulatory updates.
•	Knowledge-base synchronisation and document version management.
•	Scenario-based banking assistance.
•	Integration with approved internal banking workflows.
•	Secure deployment within a bank-controlled environment.

11. Acknowledgements
Developed by Team NetZero as part of the Google Gemini Hackathon.
Powered by Google Gemini.
________________________________________
NIYAM – Making Banking Knowledge Accessible, One Question at a Time.

