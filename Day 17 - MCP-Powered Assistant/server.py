
from mcp.server.fastmcp import FastMCP

# Create the MCP server
mcp = FastMCP("Student Assistant MCP Server")

# Sample student database
students = {
    "STU-101": {
        "name": "Ali",
        "department": "Artificial Intelligence",
        "semester": 5,
        "programming": 85,
        "machine_learning": 92
    },
    "STU-102": {
        "name": "Sara",
        "department": "Computer Science",
        "semester": 4,
        "programming": 90,
        "machine_learning": 96
    },
    "STU-103": {
        "name": "Ahmed",
        "department": "Software Engineering",
        "semester": 5,
        "programming": 72,
        "machine_learning": 80
    }
}


# TOOL 1: Get student information
@mcp.tool()
def get_student_info(student_id: str) -> dict:
    """
    Retrieve a student's name, department and semester.

    Args:
        student_id: Unique student ID, for example STU-101.
    """
    student = students.get(student_id.upper())

    if not student:
        return {"error": "Student not found. Please check the student ID."}

    return {
        "student_id": student_id.upper(),
        "name": student["name"],
        "department": student["department"],
        "semester": student["semester"]
    }


# TOOL 2: Get student results
@mcp.tool()
def get_student_results(student_id: str) -> dict:
    """
    Retrieve programming and machine learning marks.

    Args:
        student_id: Unique student ID, for example STU-101.
    """
    student = students.get(student_id.upper())

    if not student:
        return {"error": "Student not found. Please check the student ID."}

    return {
        "student_id": student_id.upper(),
        "name": student["name"],
        "programming": student["programming"],
        "machine_learning": student["machine_learning"]
    }


# TOOL 3: Calculate average marks
@mcp.tool()
def calculate_average_marks(
    programming: float,
    machine_learning: float
) -> dict:
    """
    Calculate the average marks of two subjects.

    Args:
        programming: Marks in programming.
        machine_learning: Marks in machine learning.
    """
    if not (0 <= programming <= 100 and 0 <= machine_learning <= 100):
        return {"error": "Marks must be between 0 and 100."}

    average = (programming + machine_learning) / 2

    return {
        "programming": programming,
        "machine_learning": machine_learning,
        "average": round(average, 2)
    }


if __name__ == "__main__":
    print("Starting Student Assistant MCP Server...")
    mcp.run(transport="streamable-http")
