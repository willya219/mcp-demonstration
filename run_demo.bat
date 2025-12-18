@echo off
echo --- Initialisation de la Demo MCP ---

echo [1/3] Installation des dependances...
pip install -r requirements.txt

echo [2/3] Generation des donnees (Excel, DB, Calendrier)...
python setup_data.py

echo [3/3] Lancement de l'interface Web...
echo L'application sera accessible a l'adresse : http://localhost:8000
echo Appuyez sur Ctrl+C pour arreter le serveur.
python app/main.py

pause
