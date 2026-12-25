
from database import (
    add_memory,
    get_memories,
    search_memories
)


def save_user_memory(text, category="General"):
    """Save information in long-term memory."""
    return add_memory(text, category)


def retrieve_all_memories():
    """Retrieve all saved user memories."""
    return get_memories()


def retrieve_relevant_memories(query, limit=5):
    """Retrieve memories matching words in the user's query."""

    memories = get_memories()

    if not memories:
        return []

    query_words = set(query.lower().split())
    scored_memories = []

    for item in memories:
        memory_id, memory_text, category, created_at = item

        memory_words = set(memory_text.lower().split())
        score = len(query_words.intersection(memory_words))

        if score > 0:
            scored_memories.append((score, item))

    scored_memories.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        item for score, item in scored_memories[:limit]
    ]


def prepare_memory_context(query):
    """Prepare relevant long-term memories for the AI."""

    memories = retrieve_relevant_memories(query)

    if not memories:
        return "No relevant long-term memories found."

    context = []

    for item in memories:
        memory_id, memory_text, category, created_at = item

        context.append(
            f"- [{category}] {memory_text}"
        )

    return "\n".join(context)


def detect_memory_request(message):
    """Recognize an explicit request to remember information."""

    text = message.strip()
    lower_text = text.lower()

    prefixes = [
        "remember that ",
        "remember this: ",
        "remember this ",
        "save this: ",
        "save that ",
        "please remember that ",
        "please remember "
    ]

    for prefix in prefixes:
        if lower_text.startswith(prefix):
            memory = text[len(prefix):].strip()

            if memory:
                return memory

    return None


def get_memory_category(memory):
    """Assign a basic category using keywords."""

    text = memory.lower()

    if any(word in text for word in [
        "study", "student", "university",
        "degree", "semester", "education"
    ]):
        return "Education"

    if any(word in text for word in [
        "prefer", "like", "favorite",
        "favourite", "enjoy"
    ]):
        return "Preferences"

    if any(word in text for word in [
        "work", "job", "career", "internship",
        "developer", "profession"
    ]):
        return "Career"

    return "General"
