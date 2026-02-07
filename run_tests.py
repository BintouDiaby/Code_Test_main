"""Script utilitaire pour exécuter les tests du module `customer`.

Usage:
    "C:/chemin/vers/.venv/Scripts/python.exe" run_tests.py

Le script utilise l'interpréteur courant (`sys.executable`) pour lancer
`manage.py test customer --verbosity 2` afin d'exécuter la suite de tests.
"""
import os
import sys
import subprocess


def main():
    root = os.path.dirname(__file__)
    manage = os.path.join(root, "manage.py")
    if not os.path.exists(manage):
        print("manage.py introuvable dans le dossier courant. Lancez ce script depuis le répertoire racine du projet.")
        return 2
    cmd = [sys.executable, manage, "test", "customer", "--verbosity", "2"]
    print("Exécution des tests 'customer' avec :", " ".join(cmd))
    rc = subprocess.call(cmd)
    if rc == 0:
        print("Tests terminés avec succès.")
    else:
        print(f"Tests échoués (code de retour {rc}).")
    return rc


if __name__ == "__main__":
    sys.exit(main())
