from langchain_core.tools import tool

@tool
def find_course(course_id: str) -> dict:
    """Return one course from the local catalog."""
    return CATALOG.get(course_id, {"error": "not found"})

print(find_course.name, find_course.args)
print(find_course.invoke({"course_id": "AI101"}))
