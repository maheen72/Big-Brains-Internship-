# 🎓 AI StudyMate — Your Personal AI Learning Assistant

AI StudyMate is a Generative AI-powered learning assistant designed to help students understand, summarize, and revise their study materials more efficiently.

Built as part of the **Big Brains Generative AI Internship**, this project allows students to upload their study documents, ask questions about their notes, generate summaries, and create practice multiple-choice questions (MCQs).

## ✨ Features

- **📄 Document Upload:** Upload study materials in PDF and TXT formats.
- **💬 AI Question Answering:** Ask questions and receive answers based on uploaded study materials.
- **📝 Smart Summarization:** Generate clear and concise summaries of study documents.
- **📚 Practice MCQs:** Generate multiple-choice questions with correct answers and explanations.
- **🔎 Semantic Search:** Retrieve relevant information from uploaded documents using text embeddings and vector search.
- **🛡️ Context-Based Responses:** The application identifies when requested information is not available in the uploaded notes.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Google Gemini API | AI-powered response generation |
| ChromaDB | Vector database for storing document embeddings |
| Sentence Transformers | Text embedding generation |
| PyPDF | PDF text extraction |
| python-dotenv | Environment variable management |

## 🧠 Generative AI Concepts Implemented

This project demonstrates practical implementation of:

- Large Language Model (LLM) Integration
- Prompt Engineering
- Text Embeddings
- Semantic Search
- Vector Databases
- Retrieval-Augmented Generation (RAG)

## ⚙️ How It Works

1. The user uploads PDF or TXT study materials.
2. The application extracts text from the uploaded documents.
3. The extracted text is divided into smaller chunks.
4. Sentence Transformers converts the text chunks into embeddings.
5. ChromaDB stores the embeddings for efficient retrieval.
6. When a user asks a question, relevant chunks are retrieved from the vector database.
7. The retrieved information is provided to Google Gemini to generate a context-based response.

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd "AI Study Mate - Day 16"
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project directory and add:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
```

Replace the placeholders with your own Google Gemini API key and an available model name.

**Important:** Never upload your `.env` file or API key to GitHub.

### 5. Run the Application

```bash
python -m streamlit run main.py
```

The application will open in your browser.

## 📂 Project Structure

```text
AI Study Mate - Day 16/
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
└── .chroma_db/
```

Note: `.env` and `.chroma_db/` should be excluded from GitHub using `.gitignore`.

## 🧪 Testing

The application can be tested using different study-related scenarios:

- Upload a PDF and ask questions about its content.
- Request a summary of uploaded study materials.
- Generate practice MCQs from the notes.
- Ask a question about information not included in the uploaded documents.
- Check whether the application retrieves relevant information before generating answers.

## 🎯 Project Objective

The main objective of AI StudyMate is to demonstrate how Generative AI, embeddings, vector databases, and Retrieval-Augmented Generation can be combined to create a practical learning assistant.

## 👩‍💻 Developed By

**Maheen Nasir**

Generative AI Intern — Big Brains

## 📌 Acknowledgement

Developed as part of the Big Brains Generative AI Internship, applying concepts learned throughout the internship to build a practical Generative AI application.

---

⭐ If you find this project useful, feel free to explore the repository!