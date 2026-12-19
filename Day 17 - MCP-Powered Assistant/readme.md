# MCP-Powered Student Assistant

A Python-based AI agent built using **Google Gemini** and **Model Context Protocol (MCP)**. This project demonstrates how an AI agent can connect to external tools, discover available functions and execute multiple tools to answer student-related queries.

## Project Overview

The MCP-Powered Student Assistant allows users to retrieve student information, access academic results and calculate average marks through natural language queries.

## Technologies Used

- Python
- Google Gemini API
- Model Context Protocol (MCP)
- FastMCP
- Streamable HTTP
- Python-dotenv
- VS Code

## Project Structure

```text
Day 17 - MCP-Powered Assistant/
│
├── server.py
├── agent.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## MCP Tools

The MCP server provides three custom tools:

### 1. get_student_info(student_id)

Retrieves:
- Student name
- Department
- Semester

### 2. get_student_results(student_id)

Retrieves:
- Programming marks
- Machine Learning marks

### 3. calculate_average_marks(programming, machine_learning)

Calculates the average marks of two subjects.

## Sample Student Data

| Student ID | Name | Department | Semester |
|---|---|---|---|
| STU-101 | Ali | Artificial Intelligence | 5 |
| STU-102 | Sara | Computer Science | 4 |
| STU-103 | Ahmed | Software Engineering | 5 |

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/maheen72/Big-Brains-Internship-.git
```

### 2. Open the Project Folder

```bash
cd "Big-Brains-Internship-/Day 17 - MCP-Powered Assistant"
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your actual `.env` file or API key to GitHub.

## Running the Project

### Terminal 1: Start the MCP Server

```bash
python server.py
```

The MCP server runs locally using Streamable HTTP.

Default endpoint:

```text
http://127.0.0.1:8000/mcp
```

### Terminal 2: Start the AI Agent

```bash
python agent.py
```

The agent connects to the MCP server, discovers available tools and waits for user queries.

## Example Queries

```text
Get the information of student STU-101.
```

```text
Show the results of student STU-102.
```

```text
Find all information about student STU-101, retrieve the student's results and calculate the average marks. Give me a complete report.
```

## Expected Result

For student STU-101:

- Name: Ali
- Department: Artificial Intelligence
- Semester: 5
- Programming: 85
- Machine Learning: 92
- Average Marks: 88.5

## Key Learning Outcomes

- Understanding Model Context Protocol (MCP).
- Creating an MCP server using Python.
- Defining and exposing custom tools.
- Connecting an AI agent with an MCP server.
- Discovering and executing MCP tools.
- Integrating Google Gemini with MCP.
- Implementing multi-tool workflows.
- Handling tool responses and errors.

## Conclusion

This project demonstrates how MCP connects AI agents with external tools through a standardized protocol. Building this Student Assistant provided practical experience in developing tool-enabled AI applications using Python and Google Gemini.

**Internship:** Big Brains – Generative AI Internship  
**Task:** Day 17 – Learn MCP and Build Your First MCP-Powered AI Agent