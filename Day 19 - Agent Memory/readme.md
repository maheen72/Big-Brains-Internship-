
# Day 20 - AI Agent Memory and Conversation State

## Project Overview

This project demonstrates how to build an AI assistant that can remember previous conversations and store useful user information for future interactions.

The application uses short-term memory to maintain conversation context and long-term memory to save selected information permanently using SQLite.

It also provides a memory management interface where users can view, search, add, and delete saved memories.

## Features

- AI-powered chatbot using Google Gemini API.
- Short-term conversation memory using Streamlit Session State.
- Long-term memory storage using SQLite.
- Automatic saving through explicit memory requests.
- Retrieval of relevant stored memories.
- Personalized AI responses using retrieved information.
- Memory management dashboard.
- Add and search saved memories.
- Delete individual memories.
- Delete all stored memories.
- Persistent memory storage after application restart.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- SQLite
- Google GenAI SDK
- Python-dotenv

## Project Structure

```text
Day 20 - Agent Memory/
│
├── main.py
├── database.py
├── memory.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The `.env` file and generated `memory.db` database are excluded from GitHub.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/maheen72/Big-Brains-Internship-.git
```

### 2. Navigate to the Project

```bash
cd "Big-Brains-Internship-/Day 20 - Agent Memory"
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file and add:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Replace the placeholder with your Gemini API key.

### 5. Run the Application

```bash
python -m streamlit run main.py
```

The application will open in your browser at:

http://localhost:8501

## How It Works

### Short-Term Memory

Streamlit Session State stores conversation messages during the current application session. Previous messages are included in the context provided to the AI.

### Long-Term Memory

SQLite stores selected user information in a local database. These memories remain available after restarting the application.

### Memory Retrieval

The application uses keyword-based matching to find relevant stored memories and includes them in the prompt sent to Gemini.

### Memory Management

Users can view, search, add, and delete individual memories or clear all saved memories through the management dashboard.

## Testing

The application was tested for:

- Maintaining conversation context.
- Saving long-term user information.
- Retrieving relevant memories.
- Remembering stored information after restarting the application.
- Searching and displaying saved memories.
- Deleting individual memories.
- Clearing all stored memories.

## Learning Outcomes

- Understanding stateless and stateful AI applications.
- Implementing short-term conversation memory.
- Implementing long-term memory with SQLite.
- Managing conversation history.
- Retrieving relevant user information.
- Understanding context windows and AI personalization.
- Learning basic memory privacy and data management.

## Future Improvements

- Semantic memory retrieval using embeddings.
- User authentication and separate memory spaces.
- Automatic memory summarization.
- Better memory relevance ranking.
- Advanced memory privacy controls.

## Author

Maheen Nasir

BS Artificial Intelligence Student

University of Agriculture Faisalabad

## Internship

Big Brains - Generative AI Internship

**Day 20: Build AI Agent Memory and Conversation State**
