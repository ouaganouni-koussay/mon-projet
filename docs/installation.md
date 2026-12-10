# Installation et utilisation locale

Exécuter les commandes suivantes depuis la racine du dépôt `mon-projet`, sauf indication contraire. Python 3.12 doit être disponible via le lanceur Windows `py`.

## Préparer le cabinet médical

```powershell
powershell -File .\scripts\setup.ps1
```

Le script crée ou réutilise `.venv`, installe les dépendances du cabinet et applique ses migrations. Il ne crée pas de compte ni de données fictives.

Les commandes directes équivalentes sont :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py migrate
```

Ces commandes utilisent explicitement l’interpréteur : l’activation de l’environnement n’est pas nécessaire. La base locale est `projects/GestionCabinetMedical/koussay3A12.sqlite3`.

## Démarrer le serveur

```powershell
powershell -File .\scripts\start.ps1
```

Le cabinet est disponible sur [127.0.0.1:8000](http://127.0.0.1:8000/). Pour choisir un autre port :

```powershell
powershell -File .\scripts\start.ps1 -Port 8002
```

La commande directe est :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py runserver 127.0.0.1:8000
```

**Ctrl + C** arrête le serveur.

## Comptes et données du cabinet

Créer explicitement un superutilisateur :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py createsuperuser
```

Le mot de passe est demandé dans le terminal. Pour ajouter les données fictives et le secrétariat, choisir son propre mot de passe initial :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py seed_demo --password "CHOISIR_UN_MOT_DE_PASSE"
```

La commande prépare 5 spécialités, 5 médecins, 5 patients, au moins 10 rendez-vous et `secretaire1` dans `Secrétaires`. Elle conserve les comptes, mots de passe et données existants. Les médecins et patients de démonstration possèdent un mot de passe inutilisable.

Les permissions de `Secrétaires` autorisent la consultation des données métier ainsi que l’ajout et la modification des rendez-vous, sans suppression. Pour changer le mot de passe d’un compte existant :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py changepassword secretaire1
```

## VS Code et vérifications

Ouvrir la racine `mon-projet` dans VS Code. L’interpréteur est `.venv/Scripts/python.exe`. Le menu **Terminal > Exécuter la tâche** propose :

- `Cabinet médical : démarrer` ;
- `Cabinet médical : migrations` ;
- `Cabinet médical : tests` ;
- `Préparer le cabinet médical` ;
- `Vérifier le cabinet médical`.

Pour lancer les contrôles depuis le terminal :

```powershell
powershell -File .\scripts\check.ps1
```

Le détail des garanties vérifiées et des parcours manuels figure dans [validation.md](validation.md). Les fonctionnalités de l’atelier sont décrites dans [la notice du cabinet](../projects/GestionCabinetMedical/README.md).
