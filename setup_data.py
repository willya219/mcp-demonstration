import sqlite3
import pandas as pd
import json
from datetime import datetime, timedelta
import os

# Chemins
DATA_DIR = "data"
DB_PATH = os.path.join(DATA_DIR, "todos.db")
EXCEL_PATH = os.path.join(DATA_DIR, "objectifs.xlsx")
CALENDAR_PATH = os.path.join(DATA_DIR, "calendar_mock.json")


def create_todos_db():
    print("Création de la base de données SQLite...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TEXT,
            due_date TEXT
        )
    """
    )

    # Données initiales
    initial_todos = [
        (
            "Acheter du lait",
            "pending",
            datetime.now().isoformat(),
            (datetime.now() + timedelta(days=1)).isoformat(),
        ),
        (
            "Réviser le protocole MCP",
            "in_progress",
            datetime.now().isoformat(),
            datetime.now().isoformat(),
        ),
        (
            "Faire du sport",
            "completed",
            datetime.now().isoformat(),
            datetime.now().isoformat(),
        ),
    ]

    cursor.executemany(
        "INSERT INTO todos (task, status, created_at, due_date) VALUES (?, ?, ?, ?)",
        initial_todos,
    )
    conn.commit()
    conn.close()
    print(f"Base de données créée : {DB_PATH}")


def create_goals_excel():
    print("Création du fichier Excel des objectifs...")

    # Dates de la semaine courante
    today = datetime.now()
    start_week = today - timedelta(days=today.weekday())
    end_week = start_week + timedelta(days=6)
    date_range = f"{start_week.strftime('%d-%m')} au {end_week.strftime('%d-%m')}"

    data = {
        "Objectif": ["Marche 10km", "Lire 50 pages", "Méditation", "Code Python"],
        "Période": [date_range, date_range, date_range, date_range],
        "Cible": ["10km", "50 pages", "7 sessions", "5 heures"],
        "État Actuel": ["5km", "10 pages", "2 sessions", "1 heure"],
        "Statut": ["En cours", "En retard", "En cours", "En cours"],
    }

    df = pd.DataFrame(data)
    df.to_excel(EXCEL_PATH, index=False)
    print(f"Fichier Excel créé : {EXCEL_PATH}")


def create_mock_calendar():
    print("Création du calendrier simulé...")
    events = [
        {
            "summary": "Réunion MCP",
            "start": (datetime.now() + timedelta(hours=2)).isoformat(),
            "end": (datetime.now() + timedelta(hours=3)).isoformat(),
            "description": "Discussion sur l'architecture du serveur.",
        },
        {
            "summary": "Déjeuner d'équipe",
            "start": (datetime.now() + timedelta(days=1, hours=12)).isoformat(),
            "end": (datetime.now() + timedelta(days=1, hours=14)).isoformat(),
            "description": "Restaurant Le Gourmet.",
        },
        {
            "summary": "Dentiste",
            "start": (datetime.now() + timedelta(days=3, hours=9)).isoformat(),
            "end": (datetime.now() + timedelta(days=3, hours=10)).isoformat(),
            "description": "Contrôle annuel.",
        },
    ]

    with open(CALENDAR_PATH, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=4, ensure_ascii=False)
    print(f"Calendrier simulé créé : {CALENDAR_PATH}")


if __name__ == "__main__":
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    create_todos_db()
    create_goals_excel()
    create_mock_calendar()
    print("Initialisation des données terminée.")
