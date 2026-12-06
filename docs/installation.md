# Installation et utilisation locale

Exécuter les commandes suivantes depuis la racine du dépôt `mon-projet`, sauf indication contraire. Python 3.12 doit être disponible via le lanceur Windows `py`.

## Préparer les projets

```powershell
powershell -File .\scripts\setup.ps1
```

Le script crée ou réutilise `.venv`, installe les dépendances déclarées par les deux projets et applique leurs migrations. Il ne crée pas de compte ni de données de démonstration.

Les commandes directes équivalentes sont :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py migrate
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py migrate
```

Ces commandes utilisent explicitement l’interpréteur : l’activation de l’environnement n’est pas nécessaire.

## Démarrer les serveurs

```powershell
powershell -File .\scripts\start.ps1 -Project GestionCabinetMedical
```

Le cabinet est disponible sur [127.0.0.1:8000](http://127.0.0.1:8000/). Dans un autre terminal :

```powershell
powershell -File .\scripts\start.ps1 -Project monprojet
```

Le catalogue est disponible sur [127.0.0.1:8001](http://127.0.0.1:8001/). Pour choisir un autre port :

```powershell
powershell -File .\scripts\start.ps1 -Project GestionCabinetMedical -Port 8002
```

La commande directe du cabinet est :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py runserver 127.0.0.1:8000
```

Pour le catalogue, utiliser `projects\monprojet\manage.py` et le port 8001. **Ctrl + C** arrête le serveur concerné.

## Comptes et données du cabinet

Créer explicitement un superutilisateur dans la base du cabinet :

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

## Comptes et données du catalogue

```powershell
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py seed_catalog_demo
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py createsuperuser
```

La première commande prépare 10 produits fictifs et `Gestionnaires Catalogue`, sans créer d’utilisateur par défaut. Pour créer également un compte équipe sans privilège superutilisateur :

```powershell
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py seed_catalog_demo --create-manager --username gestionnaire_catalogue --password "CHOISIR_UN_MOT_DE_PASSE"
```

Les comptes et valeurs de produits déjà présents sont conservés. Les deux projets utilisent des bases différentes : les comptes sont créés séparément.

## VS Code et vérifications

Ouvrir la racine `mon-projet` dans VS Code. L’interpréteur partagé est `.venv/Scripts/python.exe`. Les tâches proposent le démarrage et les contrôles des deux projets.

```powershell
powershell -File .\scripts\check.ps1
```

Le détail des garanties vérifiées et des parcours manuels figure dans [validation.md](validation.md). Les fonctionnalités de chaque atelier sont décrites dans les notices du [cabinet](../projects/GestionCabinetMedical/README.md) et du [catalogue](../projects/monprojet/README.md).
