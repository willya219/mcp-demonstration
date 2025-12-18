import subprocess
import json
import sys
import os

# Chemin vers le serveur
SERVER_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server.py")


def run_json_rpc(request):
    """Exécute une requête JSON-RPC contre le serveur MCP via stdio."""

    # Démarrer le processus serveur
    process = subprocess.Popen(
        [sys.executable, SERVER_SCRIPT],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        text=True,
        bufsize=0,  # Unbuffered
    )

    # Envoyer la requête
    json_request = json.dumps(request)
    print(f"Envoi de la requête : {json_request}")

    try:
        stdout, _ = process.communicate(input=json_request + "\n", timeout=5)

        # Lire la réponse (le serveur peut envoyer plusieurs lignes, on cherche la réponse JSON-RPC)
        for line in stdout.splitlines():
            if line.strip():
                try:
                    response = json.loads(line)
                    if "result" in response or "error" in response:
                        return response
                except json.JSONDecodeError:
                    continue
        return None
    except subprocess.TimeoutExpired:
        process.kill()
        return {"error": "Timeout"}


def main():
    print("--- Test du Serveur MCP ---")

    # 1. Initialisation (Simulation simplifiée)
    # Note: Un vrai client MCP fait un handshake plus complexe.
    # Ici on teste juste si le script se lance et répond.

    print("\nTest : Lister les outils...")
    # Dans le protocole MCP, on envoie 'tools/list'.
    # Note: Ce script de test est très basique et peut ne pas marcher si le serveur attend un handshake 'initialize' strict.
    # C'est pourquoi l'utilisation de Claude Desktop est recommandée.

    print(
        "Pour tester ce serveur, veuillez utiliser Claude Desktop ou l'inspecteur MCP."
    )
    print(f"Configurez Claude Desktop pour lancer : python {SERVER_SCRIPT}")


if __name__ == "__main__":
    main()
