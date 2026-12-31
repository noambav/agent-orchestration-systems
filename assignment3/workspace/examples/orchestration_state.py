class State(TypedDict):
    course_id: str
    course: dict
    answer: str

def search(state: State) -> dict:
    return {"course": CATALOG.get(state["course_id"], {})}

def answer(state: State) -> dict:
    needed = state["course"]["prerequisites"]
    return {"answer": ", ".join(needed) or "none"}

def not_found(state: State) -> dict:
    return {"answer": "course not found"}
