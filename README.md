# GestionCabinetMedical : atelier Django

Ce dépôt contient le projet `GestionCabinetMedical`, réalisé avec Python 3.12, Django 5.2 LTS, Django REST Framework et SQLite. Il couvre les modèles, l’administration, les pages du cabinet médical, les formulaires et le CRUD des rendez-vous.

## Démarrage

Depuis la racine de ce dépôt :

```powershell
powershell -File .\scripts\setup.ps1
powershell -File .\scripts\start.ps1
```

Ouvrir [le cabinet médical](http://127.0.0.1:8000/) ou [l’administration](http://127.0.0.1:8000/admin/). **Ctrl + C** arrête le serveur. L’option `-Port` permet de choisir un autre port.

`setup.ps1` prépare l’environnement `.venv`, installe les dépendances et applique les migrations du cabinet. Les comptes et les données fictives se créent explicitement avec les commandes de [la notice d’installation](docs/installation.md).

## Organisation

```text
mon-projet/
├── projects/
│   └── GestionCabinetMedical/
│       ├── AccountApp/
│       ├── AppointmentApp/
│       ├── GestionCabinetMedical/
│       ├── manage.py
│       ├── requirements.txt
│       └── README.md
├── docs/
├── scripts/
├── .vscode/
├── requirements.txt
└── README.md
```

Le code et les migrations se trouvent dans `projects/GestionCabinetMedical/`. La base locale porte le nom `koussay3A12.sqlite3` dans ce dossier. Les dépendances sont installées dans `.venv` à la racine. La base, les médias, l’environnement et les accès personnels sont exclus du code livré.

## Documentation et vérification

| Document | Contenu |
| --- | --- |
| [Installation](docs/installation.md) | Préparation, commandes directes, comptes et données fictives |
| [Architecture](docs/architecture.md) | Dossiers, modèles et données locales |
| [Validation](docs/validation.md) | Contrôles, tests et parcours de vérification |
| [Atelier du cabinet médical](projects/GestionCabinetMedical/README.md) | Correspondance avec le PDF, routes et règles métier |
| [Contrat API](docs/API.md) | Ressources REST, authentification, permissions et exemples |

Pour vérifier le cabinet :

```powershell
powershell -File .\scripts\check.ps1
```

Les tests utilisent une base temporaire. Dans VS Code, ouvrir ce dossier `mon-projet` et utiliser **Terminal > Exécuter la tâche** :

| Tâche | Action |
| --- | --- |
| `Cabinet médical : démarrer` | Lancer le serveur local |
| `Cabinet médical : migrations` | Appliquer les migrations |
| `Cabinet médical : tests` | Exécuter les tests Django |
| `Préparer le cabinet médical` | Préparer l’environnement et la base |
| `Vérifier le cabinet médical` | Contrôler la configuration, les migrations du code et les tests |
