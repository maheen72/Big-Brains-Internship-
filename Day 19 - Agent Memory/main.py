
import os
import streamlit as st

from dotenv import load_dotenv
from google import genai

from database import (
    initialize_db,
    add_memory,
    get_memories,
    delete_memory,
    clear_memories
)

from memory import (
    detect_memory_request,
    get_memory_category,
    prepare_memory_context
)


# -----------------------------
# CONFIGURATION
# -----------------------------

load_dotenv()

st.set_page_config(
    page_title="AI Agent Memory Assistant",
    page_icon="🧠",
    layout="wide"
)

initialize_db()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    st.error("Gemini API key not found. Please configure your .env file.")
    st.stop()

client = genai.Client(api_key=API_KEY)

USER_ID = "default_user"


# -----------------------------
# SESSION STATE
# -----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "show_retrieval" not in st.session_state:
    st.session_state.show_retrieval = False


# -----------------------------
# AI RESPONSE FUNCTION
# -----------------------------

def generate_response(user_message):

    # Retrieve relevant long-term memories
    memory_context = prepare_memory_context(user_message)

    # Get previous conversation messages
    conversation_context = ""

    for message in st.session_state.messages[-10:]:
        role = message["role"]
        content = message["content"]

        conversation_context += (
            f"{role.upper()}: {content}\n"
        )

    prompt = f"""
You are a helpful AI assistant with memory.

LONG-TERM USER MEMORIES:
{memory_context}

RECENT CONVERSATION:
{conversation_context}

INSTRUCTIONS:
1. Answer the user's latest question clearly.
2. Use relevant stored memories when helpful.
3. Never invent personal information.
4. If a memory is unavailable, say you don't know.
5. Respect the user's privacy.
6. Do not claim to save information unless it was actually saved.

LATEST USER MESSAGE:
{user_message}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text or "I couldn't generate a response."


# -----------------------------
# SIDEBAR
# -----------------------------

st.sidebar.title("🧠 Memory Assistant")

page = st.sidebar.radio(
    "Navigation",
    [
        "Chat Assistant",
        "Memory Management",
        "About"
    ]
)

st.sidebar.divider()

memories = get_memories(USER_ID)

st.sidebar.metric(
    "Saved Long-Term Memories",
    len(memories)
)

if st.sidebar.button(
    "🗑️ Clear Conversation",
    use_container_width=True
):
    st.session_state.messages = []
    st.rerun()


# -----------------------------
# CHAT ASSISTANT
# -----------------------------

if page == "Chat Assistant":

    st.title("🧠 AI Agent Memory Assistant")

    st.write(
        "An AI assistant that remembers conversations "
        "and stores useful information for future chats."
    )

    st.info(
        "Try saying: Remember that I prefer Python."
    )

    # Display previous conversation
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_message = st.chat_input(
        "Ask me anything or tell me something to remember..."
    )

    if user_message:

        with st.chat_message("user"):
            st.markdown(user_message)

        st.session_state.messages.append({
            "role": "user",
            "content": user_message
        })

        # Detect explicit memory-saving command
        memory_to_save = detect_memory_request(user_message)

        if memory_to_save:

            category = get_memory_category(memory_to_save)

            saved = add_memory(
                memory_to_save,
                category,
                USER_ID
            )

            if saved:
                answer = (
                    f"🧠 I've saved this information "
                    f"in long-term memory:\n\n"
                    f"**{memory_to_save}**\n\n"
                    f"Category: {category}"
                )
            else:
                answer = "I couldn't save that memory."

        else:

            with st.spinner("Thinking..."):

                try:
                    answer = generate_response(user_message)

                except Exception as e:
                    answer = (
                        "Sorry, I encountered an error "
                        f"while generating a response: {e}"
                    )

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        with st.chat_message("assistant"):
            st.markdown(answer)

    # Retrieval process display
    st.divider()

    st.subheader("🔍 Memory Retrieval Process")

    if st.button("Show Retrieved Memories"):

        if st.session_state.messages:

            latest_message = next(
                (
                    msg["content"]
                    for msg in reversed(st.session_state.messages)
                    if msg["role"] == "user"
                ),
                ""
            )

            retrieved = prepare_memory_context(latest_message)

            st.session_state.show_retrieval = True
            st.session_state.retrieved_context = retrieved

        else:
            st.warning("Send a message first.")

    if st.session_state.show_retrieval:

        st.write("Retrieved memory context:")

        st.code(
            st.session_state.retrieved_context,
            language="text"
        )


# -----------------------------
# MEMORY MANAGEMENT
# -----------------------------

elif page == "Memory Management":

    st.title("🗂️ Memory Management")

    st.write(
        "View, search, add and delete your saved memories."
    )

    memories = get_memories(USER_ID)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Memories", len(memories))

    with col2:
        categories = set(item[2] for item in memories)
        st.metric("Memory Categories", len(categories))

    st.divider()

    # Manually add memory
    st.subheader("➕ Add New Memory")

    with st.form("add_memory_form"):

        memory_text = st.text_area(
            "Memory Information",
            placeholder="Enter information you want the AI to remember..."
        )

        category = st.selectbox(
            "Category",
            [
                "Personal",
                "Education",
                "Career",
                "Preferences",
                "General"
            ]
        )

        submit = st.form_submit_button("Save Memory")

        if submit:

            if memory_text.strip():

                add_memory(
                    memory_text,
                    category,
                    USER_ID
                )

                st.success("Memory saved successfully!")
                st.rerun()

            else:
                st.warning("Please enter some information.")

    st.divider()

    # Search memories
    st.subheader("🔎 Search Memories")

    search_query = st.text_input(
        "Search saved information"
    )

    if search_query:

        results = [
            item for item in memories
            if search_query.lower() in item[1].lower()
        ]

    else:
        results = memories

    st.write(f"Showing {len(results)} memories")

    # Display memories
    for item in results:

        memory_id, memory_text, category, created_at = item

        with st.expander(
            f"🧠 {category} | Memory #{memory_id}"
        ):

            st.write(memory_text)

            st.caption(f"Saved: {created_at}")

            if st.button(
                "Delete This Memory",
                key=f"delete_{memory_id}"
            ):

                delete_memory(memory_id, USER_ID)

                st.success("Memory deleted.")
                st.rerun()

    st.divider()

    # Delete all memories
    st.subheader("⚠️ Delete All Memories")

    st.warning(
        "This action permanently deletes all stored "
        "long-term memories for this user."
    )

    confirm_delete = st.checkbox(
        "I understand that all saved memories will be deleted."
    )

    if st.button(
        "Delete All Memories",
        type="primary",
        disabled=not confirm_delete
    ):

        deleted_count = clear_memories(USER_ID)

        st.success(
            f"Successfully deleted {deleted_count} memories."
        )

        st.rerun()


# -----------------------------
# ABOUT PAGE
# -----------------------------

elif page == "About":

    st.title("ℹ️ About This Project")

    st.markdown("""
    ### AI Agent Memory and Conversation State

    This application demonstrates how an AI assistant
    can maintain conversation context and remember
    useful information across different sessions.

    **Technologies Used:**

    - Python
    - Streamlit
    - Google Gemini API
    - SQLite
    - Session State

    **Memory Types:**

    - Short-Term Memory: Stores conversation history
      during the current application session.

    - Long-Term Memory: Stores selected information
      permanently in an SQLite database.

    **Privacy:**

    Users can view, manage and delete their saved
    long-term memories.
    """)
