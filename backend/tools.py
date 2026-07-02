import db

TOOL_SCHEMAS = [
    {
        "name": "add_todo",
        "description": "Add a new to-do item to the user's list.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The to-do item text."}
            },
            "required": ["text"],
        },
    },
    {
        "name": "list_todos",
        "description": "List the user's to-do items.",
        "input_schema": {
            "type": "object",
            "properties": {
                "include_done": {
                    "type": "boolean",
                    "description": "Whether to include already-completed items. Defaults to true.",
                }
            },
        },
    },
    {
        "name": "complete_todo",
        "description": "Mark a to-do item as done (or not done).",
        "input_schema": {
            "type": "object",
            "properties": {
                "todo_id": {"type": "integer", "description": "The id of the to-do item."},
                "done": {"type": "boolean", "description": "True to mark done, false to mark not done. Defaults to true."},
            },
            "required": ["todo_id"],
        },
    },
    {
        "name": "delete_todo",
        "description": "Delete a to-do item permanently.",
        "input_schema": {
            "type": "object",
            "properties": {
                "todo_id": {"type": "integer", "description": "The id of the to-do item to delete."}
            },
            "required": ["todo_id"],
        },
    },
    {
        "name": "add_event",
        "description": "Add an event or reminder to the user's schedule.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short title of the event."},
                "when_text": {
                    "type": "string",
                    "description": "When it happens, in natural language or a date/time string (e.g. '2026-07-05 14:00', 'tomorrow morning').",
                },
                "notes": {"type": "string", "description": "Optional extra notes."},
            },
            "required": ["title", "when_text"],
        },
    },
    {
        "name": "list_events",
        "description": "List the user's upcoming events and reminders.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "delete_event",
        "description": "Delete an event permanently.",
        "input_schema": {
            "type": "object",
            "properties": {
                "event_id": {"type": "integer", "description": "The id of the event to delete."}
            },
            "required": ["event_id"],
        },
    },
]


def execute_tool(name, tool_input):
    if name == "add_todo":
        todo_id = db.add_todo(tool_input["text"])
        return {"ok": True, "todo_id": todo_id}
    if name == "list_todos":
        return db.list_todos(include_done=tool_input.get("include_done", True))
    if name == "complete_todo":
        ok = db.complete_todo(tool_input["todo_id"], tool_input.get("done", True))
        return {"ok": ok}
    if name == "delete_todo":
        ok = db.delete_todo(tool_input["todo_id"])
        return {"ok": ok}
    if name == "add_event":
        event_id = db.add_event(tool_input["title"], tool_input["when_text"], tool_input.get("notes"))
        return {"ok": True, "event_id": event_id}
    if name == "list_events":
        return db.list_events()
    if name == "delete_event":
        ok = db.delete_event(tool_input["event_id"])
        return {"ok": ok}
    return {"error": f"unknown tool: {name}"}
