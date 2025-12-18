import asyncio
import json
import sqlite3
import pandas as pd
import os
from datetime import datetime
from typing import Any, List, Dict
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "todos.db")
EXCEL_PATH = os.path.join(BASE_DIR, "data", "objectifs.xlsx")
CALENDAR_PATH = os.path.join(BASE_DIR, "data", "calendar_mock.json")
LOG_PATH = os.path.join(BASE_DIR, "logs", "activity.log")

# Initialisation du serveur MCP
server = Server("demo-mcp-server")


def log_activity(tool_name: str, params: Dict[str, Any], result: Any):
    """Enregistre l'activité de l'IA dans un fichier de log."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] TOOL: {tool_name} | PARAMS: {params} | RESULT: {str(result)[:100]}...\n"
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(log_entry)


# --- Outils (Tools) ---


@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="read_goals",
            description="Lit le fichier Excel des objectifs hebdomadaires personnels.",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="read_calendar",
            description="Consulte le calendrier (simulé) pour voir les rendez-vous à venir.",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="list_todos",
            description="Liste toutes les tâches actuelles dans l'application Todo.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "description": "Filtrer par statut (pending, completed, all)",
                        "default": "all",
                    }
                },
            },
        ),
        types.Tool(
            name="add_todo",
            description="Ajoute une nouvelle tâche dans l'application Todo.",
            inputSchema={
                "type": "object",
                "properties": {
                    "task": {
                        "type": "string",
                        "description": "La description de la tâche",
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Date d'échéance (YYYY-MM-DD)",
                    },
                },
                "required": ["task", "due_date"],
            },
        ),
        types.Tool(
            name="complete_todo",
            description="Marque une tâche comme terminée.",
            inputSchema={
                "type": "object",
                "properties": {
                    "todo_id": {
                        "type": "integer",
                        "description": "L'ID de la tâche à terminer",
                    }
                },
                "required": ["todo_id"],
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:

    if name == "read_goals":
        try:
            df = pd.read_excel(EXCEL_PATH)
            result = df.to_dict(orient="records")
            log_activity(name, arguments, result)
            return [
                types.TextContent(
                    type="text", text=json.dumps(result, ensure_ascii=False, indent=2)
                )
            ]
        except Exception as e:
            return [
                types.TextContent(
                    type="text",
                    text=f"Erreur lors de la lecture des objectifs: {str(e)}",
                )
            ]

    elif name == "read_calendar":
        try:
            with open(CALENDAR_PATH, "r", encoding="utf-8") as f:
                events = json.load(f)
            log_activity(name, arguments, events)
            return [
                types.TextContent(
                    type="text", text=json.dumps(events, ensure_ascii=False, indent=2)
                )
            ]
        except Exception as e:
            return [
                types.TextContent(
                    type="text",
                    text=f"Erreur lors de la lecture du calendrier: {str(e)}",
                )
            ]

    elif name == "list_todos":
        status = arguments.get("status", "all")
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if status == "all":
            cursor.execute("SELECT id, task, status, due_date FROM todos")
        else:
            cursor.execute(
                "SELECT id, task, status, due_date FROM todos WHERE status = ?",
                (status,),
            )

        rows = cursor.fetchall()
        todos = [dict(row) for row in rows]
        conn.close()

        log_activity(name, arguments, todos)
        return [
            types.TextContent(
                type="text", text=json.dumps(todos, ensure_ascii=False, indent=2)
            )
        ]

    elif name == "add_todo":
        task = arguments.get("task")
        due_date = arguments.get("due_date")

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO todos (task, status, created_at, due_date) VALUES (?, 'pending', ?, ?)",
            (task, datetime.now().isoformat(), due_date),
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()

        msg = f"Tâche ajoutée avec succès. ID: {new_id}"
        log_activity(name, arguments, msg)
        return [types.TextContent(type="text", text=msg)]

    elif name == "complete_todo":
        todo_id = arguments.get("todo_id")

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE todos SET status = 'completed' WHERE id = ?", (todo_id,))
        conn.commit()
        conn.close()

        msg = f"Tâche {todo_id} marquée comme terminée."
        log_activity(name, arguments, msg)
        return [types.TextContent(type="text", text=msg)]

    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    # Run the server using stdin/stdout streams
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="demo-mcp-server",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
