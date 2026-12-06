# Ateliers Django : cabinet médical et catalogue

Ce dépôt regroupe deux projets indépendants utilisant Python 3.12, Django 5.2 LTS et SQLite. Leurs noms d’origine, leurs applications et leurs modèles sont conservés.

| Projet | Dossier | Rôle | Port |
| --- | --- | --- | --- |
| `GestionCabinetMedical` | [`projects/GestionCabinetMedical`](projects/GestionCabinetMedical/README.md) | Étude de cas : modèles, administration, rendez-vous, formulaires et API REST | 8000 |
| `monprojet` | [`projects/monprojet`](projects/monprojet/README.md) | TP catalogue : `Product`, Django Admin et permissions | 8001 |

## Démarrage

Depuis la racine de ce dépôt :

```powershell
powershell -File .\scripts\setup.ps1
powershell -File .\scripts\start.ps1 -Project GestionCabinetMedical
```

Ouvrir [le cabinet médical](http://127.0.0.1:8000/). Pour démarrer le catalogue dans un autre terminal :

```powershell
powershell -File .\scripts\start.ps1 -Project monprojet
```

Ouvrir [le catalogue](http://127.0.0.1:8001/). **Ctrl + C** arrête le serveur du terminal concerné. L’option `-Port` permet de choisir un autre port.

`setup.ps1` prépare l’environnement partagé `.venv`, installe les dépendances et applique les migrations des deux projets. La création des comptes et des données fictives se fait explicitement avec les commandes des notices de chaque projet.

## Organisation

```text
mon-projet/
├── projects/
│   ├── GestionCabinetMedical/
│   │   ├── AccountApp/
│   │   ├── AppointmentApp/
│   │   ├── GestionCabinetMedical/
│   │   ├── manage.py
│   │   ├── requirements.txt
│   │   └── README.md
│   └── monprojet/
│       ├── catalog/
│       ├── monprojet/
│       ├── manage.py
│       ├── requirements.txt
│       └── README.md
├── docs/
├── scripts/
├── .vscode/
├── requirements.txt
└── README.md
```

Chaque projet possède son `manage.py`, sa configuration et sa base `koussay3A12.sqlite3`, placée dans son propre dossier. Les dépendances sont installées dans `.venv` à la racine. Les bases SQLite, médias, environnements et accès personnels restent des données locales exclues du code livré.

## Documentation et vérification

| Document | Contenu |
| --- | --- |
| [Installation](docs/installation.md) | Préparation, commandes directes, comptes et données de démonstration |
| [Architecture](docs/architecture.md) | Classement des dossiers, noms conservés, modèles et données locales |
| [Validation](docs/validation.md) | Contrôles, suites de tests et parcours de vérification |
| [Cabinet médical](projects/GestionCabinetMedical/README.md) | Correspondance avec le PDF, routes et règles métier |
| [Catalogue](projects/monprojet/README.md) | Modèle `Product`, administration et gestionnaire |
| [Contrat API](docs/API.md) | Ressources REST, authentification, permissions et exemples |

Pour contrôler les deux projets :

```powershell
powershell -File .\scripts\check.ps1
```

Les tests utilisent des bases temporaires. Dans VS Code, ouvrir ce dossier `mon-projet` ; les tâches de démarrage, migrations et tests ciblent les projets classés dans `projects/`.
