
# Day 18 - Advanced RAG with Hybrid Search and Reranking

## Project Overview

This project implements an Advanced Retrieval-Augmented Generation (RAG) system that improves document question answering using Hybrid Search and Reranking.

Users can upload PDF and TXT documents and ask questions about their content.

## Features

- PDF and TXT document loading
- Text extraction and chunking
- Semantic search using Sentence Transformers
- Keyword search using BM25
- Hybrid Search using Reciprocal Rank Fusion
- Cross-Encoder document reranking
- Gemini-powered answer generation
- Source-aware answers
- Missing-information handling
- Interactive Streamlit interface

## Technologies Used

- Python
- Streamlit
- ChromaDB
- Sentence Transformers
- BM25
- Cross-Encoder
- Google Gemini API
- PyPDF

## Installation

Clone the repository and navigate to this folder.

Install dependencies:

    pip install -r requirements.txt

Create a .env file:

    GEMINI_API_KEY=your_api_key
    GEMINI_MODEL=gemini-2.5-flash

Run the application:

    streamlit run main.py

## Workflow

1. Upload PDF or TXT documents.
2. Extract and split document text into chunks.
3. Generate embeddings.
4. Store embeddings in ChromaDB.
5. Perform semantic and keyword searches.
6. Combine search results using Reciprocal Rank Fusion.
7. Rerank retrieved documents using a Cross-Encoder.
8. Generate answers using Gemini.

## Learning Outcomes

This project demonstrates how Hybrid Search and Reranking can improve retrieval quality in RAG applications.

## Internship

Big Brains Generative AI Internship - Day 18
