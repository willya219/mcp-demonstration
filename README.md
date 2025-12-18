# Démo MCP : Assistant Personnel de Productivité

Ce projet est une démonstration pédagogique du **Model Context Protocol (MCP)**. Il simule un environnement où une IA peut interagir avec vos données personnelles (Calendrier, Objectifs Excel) et vos applications (Todo List) pour vous aider à gérer votre quotidien.

## 🏗️ Architecture

Le projet se compose de trois parties :

1.  **Les Ressources (Données)** :

    - `data/todos.db` : Base de données SQLite pour les tâches.
    - `data/objectifs.xlsx` : Fichier Excel contenant vos objectifs hebdomadaires.
    - `data/calendar_mock.json` : Un fichier simulant l'API Google Calendar.

2.  **L'Interface Web (Application Todo)** :

    - Une application web moderne (FastAPI + TailwindCSS) pour voir et gérer vos tâches visuellement.
    - Accessible sur `http://localhost:8000`.

3.  **Le Serveur MCP (`server.py`)** :
    - Le pont entre l'IA et vos données.
    - Il expose des outils (`read_goals`, `read_calendar`, `add_todo`, etc.) que l'IA peut utiliser.
    - Il journalise toutes les actions de l'IA dans `logs/activity.log`.

## 🚀 Installation et Démarrage

### Prérequis

- Python 3.10 ou supérieur installé.
- Git (optionnel).

### Étape 1 : Installation des dépendances

Ouvrez un terminal (PowerShell ou CMD) dans le dossier du projet et exécutez :

```bash
pip install -r requirements.txt
```

### Étape 2 : Initialisation des données

Générez les fichiers de données initiaux (Excel, DB, Calendrier) :

```bash
python setup_data.py
```

### Étape 3 : Lancer l'Interface Web

Dans un terminal, lancez l'application web :

```bash
python app/main.py
```

Ouvrez votre navigateur sur [http://localhost:8000](http://localhost:8000). Vous verrez l'interface de gestion des tâches.

## 🤖 Utilisation avec un Client MCP (Claude Desktop)

Pour que Claude (ou une autre IA compatible MCP) puisse utiliser ces outils, vous devez configurer votre client.

### Configuration pour Claude Desktop

1.  Ouvrez le fichier de configuration de Claude Desktop :

    - Windows : `%APPDATA%\Claude\claude_desktop_config.json`
    - macOS : `~/Library/Application Support/Claude/claude_desktop_config.json`

2.  Ajoutez la configuration suivante (ajustez le chemin vers votre dossier projet) :

```json
{
  "mcpServers": {
    "demo-productivite": {
      "command": "python",
      "args": ["D:\\Projects\\DIC-MCP\\server.py"]
    }
  }
}
```

_Note : Assurez-vous d'utiliser le chemin absolu vers `server.py`._

3.  Redémarrez Claude Desktop.

### Exemple de scénario à demander à l'IA

Une fois connecté, vous pouvez demander à Claude :

> "Consulte mes objectifs de la semaine dans le fichier Excel et mon calendrier. En fonction de cela, vérifie si j'ai prévu du temps pour mes objectifs dans ma liste de tâches. Si non, ajoute des tâches pour moi."

L'IA va alors :

1.  Lire le fichier Excel (`read_goals`).
2.  Lire le calendrier (`read_calendar`).
3.  Lister les tâches (`list_todos`).
4.  Ajouter des tâches (`add_todo`) si nécessaire.

## 📝 Journalisation (Audit)

Pour voir ce que l'IA a fait "sous le capot", consultez le fichier :
`logs/activity.log`

Chaque appel d'outil par l'IA y est enregistré avec les paramètres et le résultat.

## 🛠️ Structure du Code

- `server.py` : Contient la logique du serveur MCP et la définition des outils.
- `app/main.py` : Le code de l'application Web (FastAPI).
- `setup_data.py` : Script utilitaire pour créer les fausses données.
