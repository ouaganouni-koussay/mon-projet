# Architecture du cabinet médical

Le dépôt `mon-projet` contient le projet Django `GestionCabinetMedical`. Son code se trouve dans `projects/GestionCabinetMedical/`, sa documentation dans `docs/` et ses commandes de préparation et de contrôle dans `scripts/`.

## Noms et responsabilités

| Nom | Emplacement | Responsabilité |
| --- | --- | --- |
| `mon-projet` | Racine du dépôt | Espace de travail et outils du dépôt |
| `GestionCabinetMedical` | `projects/GestionCabinetMedical/GestionCabinetMedical/` | Configuration Django : settings, routage, ASGI et WSGI |
| `AccountApp` | `projects/GestionCabinetMedical/AccountApp/` | Utilisateurs, médecins, patients, spécialités, administration et pages des comptes |
| `AppointmentApp` | `projects/GestionCabinetMedical/AppointmentApp/` | Rendez-vous, formulaires, vues, gabarits, administration et API |

Le fichier `projects/GestionCabinetMedical/manage.py` charge la configuration `GestionCabinetMedical.settings`. Les noms Python des applications, classes et champs du cabinet sont conservés.

## Modèles et relations

`AccountApp.User` hérite de `AbstractUser`. `Doctor` et `Patient` héritent de `User` par héritage multi-tables, sans redéclarer les champs du compte. Leur clé primaire correspond au lien `user_ptr`.

`Doctor.specialties` est une relation many-to-many simple vers `Specialty`. `Appointment` possède deux clés étrangères indépendantes, `doctor` et `patient` ; un même couple médecin-patient peut avoir plusieurs consultations. La contrainte SQL interdit deux rendez-vous du même médecin au même instant.

Les règles métier sont définies dans les modèles et leurs validateurs. Les ModelForm, Django Admin et l’API les appliquent avant l’enregistrement. Les gabarits se trouvent dans les applications, avec un modèle de page commun et un en-tête inclus. Les CSS et le logo sont des fichiers statiques locaux.

Le routage du projet inclut `AccountApp.urls`, `AppointmentApp.urls`, les routes de l’API et l’administration. Les vues publiques suivent le contexte pédagogique du PDF : le patient est identifié dans l’URL. L’API utilise les sessions et les permissions Django ; son contrat est décrit dans [API.md](API.md).

## Données et environnement locaux

| Élément | Chemin depuis la racine |
| --- | --- |
| Environnement Python | `.venv/` |
| Base du cabinet | `projects/GestionCabinetMedical/koussay3A12.sqlite3` |
| Ordonnances du cabinet | `projects/GestionCabinetMedical/media/prescriptions/` |

La base porte le nom de classe `koussay3A12.sqlite3`. La base et les médias locaux sont distincts des fichiers de migration, qui font partie du code. `migrate` prépare le schéma ; la commande `seed_demo` ajoute séparément les données fictives.

## Outils

- `scripts/setup.ps1` : environnement, dépendances et migrations du cabinet.
- `scripts/start.ps1` : serveur local, avec port configurable.
- `scripts/check.ps1` : configuration et état des migrations du code.
- `.vscode/` : interpréteur `.venv` et tâches du cabinet médical.
- `.github/workflows/` : contrôles Django et application des migrations sur une base neuve avec Python 3.12.

Les commandes manuelles équivalentes sont présentées dans [installation.md](installation.md).
