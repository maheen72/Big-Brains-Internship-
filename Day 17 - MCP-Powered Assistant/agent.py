
import asyncio
import json
import os
import traceback

from dotenv import load_dotenv
from google import genai
from google.genai import types

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )

# Initialize Gemini
gemini = genai.Client(api_key=API_KEY)


# ==========================================
# 2. CONVERT MCP TOOLS FOR GEMINI
# ==========================================

def convert_mcp_tools(mcp_tools):
    """Convert MCP tool definitions into Gemini function declarations."""

    declarations = []

    for tool in mcp_tools:

        declarations.append(
            types.FunctionDeclaration(
                name=tool.name,
                description=tool.description or "MCP tool",
                parameters=tool.inputSchema
            )
        )

    return declarations


# ==========================================
# 3. EXTRACT MCP TOOL RESULTS
# ==========================================

def extract_tool_result(result):
    """Convert MCP tool output into readable text."""

    if result.isError:
        raise RuntimeError("MCP tool execution failed.")

    if result.structuredContent:
        return json.dumps(result.structuredContent)

    texts = [
        item.text
        for item in result.content
        if hasattr(item, "text")
    ]

    return "\n".join(texts)


# ==========================================
# 4. RUN THE AI AGENT
# ==========================================

async def run_agent(session, user_question):
    """Allow Gemini to select and execute MCP tools."""

    # Discover MCP tools
    tools_response = await session.list_tools()
    mcp_tools = tools_response.tools

    print("\nConnected to MCP server successfully!")

    print("\nAvailable MCP tools:")

    for tool in mcp_tools:
        print(f"- {tool.name}: {tool.description}")

    # Convert MCP tools into Gemini declarations
    declarations = convert_mcp_tools(mcp_tools)

    gemini_tools = [
        types.Tool(function_declarations=declarations)
    ]

    # Start conversation
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=user_question)
            ]
        )
    ]

    # Allow multiple tool calls
    for step in range(6):

        print(f"\nAI processing step {step + 1}...")

        response = gemini.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                tools=gemini_tools,

                automatic_function_calling=(
                    types.AutomaticFunctionCallingConfig(
                        disable=True
                    )
                ),

                system_instruction=(
                    "You are a helpful Student Assistant. "
                    "Use MCP tools whenever student information "
                    "or marks are required. "
                    "Never invent student records or results. "
                    "For a complete student report, use the "
                    "student information tool, results tool, "
                    "and average calculation tool when needed. "
                    "Explain all results clearly."
                )
            )
        )

        if not response.candidates:
            print("The AI did not return a response.")
            return

        # Save model response
        contents.append(response.candidates[0].content)

        function_calls = response.function_calls

        # If no tools are requested, display final answer
        if not function_calls:

            print("\n========== AI FINAL RESPONSE ==========")

            print(
                response.text or "No final text was returned."
            )

            print("=======================================")

            return

        # Execute requested MCP tools
        for function_call in function_calls:

            tool_name = function_call.name
            arguments = dict(function_call.args)

            print(f"\nAI selected tool: {tool_name}")
            print("Arguments:", arguments)

            try:

                tool_result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                result_text = extract_tool_result(tool_result)

            except Exception as error:

                result_text = json.dumps({
                    "error": str(error)
                })

                print("Tool execution error:", error)

            print("Tool result:", result_text)

            # Send tool result back to Gemini
            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            name=tool_name,
                            response={
                                "result": result_text
                            }
                        )
                    ]
                )
            )

    print("\nMaximum tool steps reached.")


# ==========================================
# 5. MAIN APPLICATION
# ==========================================

async def main():

    print("\n====================================")
    print("     MCP POWERED STUDENT ASSISTANT")
    print("====================================")

    try:

        async with streamable_http_client(
            "http://127.0.0.1:8000/mcp"
        ) as (read_stream, write_stream, _):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                # Initialize MCP connection
                await session.initialize()

                print("\nMCP connection established!")

                print("\nExample questions:")

                print("1. Get information about STU-101")

                print("2. Show Sara's results using STU-102")

                print(
                    "3. Find STU-101's information, "
                    "results and average marks."
                )

                # Interactive question loop
                while True:

                    question = input(
                        "\nAsk your Student Assistant "
                        "(type 'exit' to quit): "
                    ).strip()

                    if question.lower() == "exit":

                        print("\nGoodbye!")

                        break

                    if not question:
                        continue

                    await run_agent(
                        session,
                        question
                    )

    except Exception as error:

        print(
            "\nConnection or agent error:",
            repr(error)
        )

        traceback.print_exc()

        if isinstance(error, BaseExceptionGroup):

            for sub_error in error.exceptions:

                print("\nDetailed underlying error:")

                traceback.print_exception(sub_error)


# ==========================================
# 6. START APPLICATION
# ==========================================

if __name__ == "__main__":

    asyncio.run(main())
