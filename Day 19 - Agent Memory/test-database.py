from database import (
    initialize_db,
    add_memory,
    get_memories,
    search_memories,
    delete_memory,
    clear_memories
)

# Initialize database
initialize_db()

# Add sample memories
add_memory(
    "My name is Maheen.",
    category="Personal"
)

add_memory(
    "I am studying BS Artificial Intelligence at UAF.",
    category="Education"
)

add_memory(
    "I prefer Python for AI development.",
    category="Preferences"
)

# Display all memories
print("\n--- All Saved Memories ---")

for memory in get_memories():
    print(memory)

# Search memories
print("\n--- Search Results ---")

for memory in search_memories("Python"):
    print(memory)

print("\nDatabase test completed!")