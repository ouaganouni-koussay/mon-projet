# Architecture et noms conservés

Le dépôt `mon-projet` contient deux projets Django autonomes. `projects/` contient leur code exécutable ; `docs/` regroupe les explications communes ; `scripts/` porte les commandes de préparation et de contrôle.

## Correspondance des noms

| Nom d’origine | Emplacement | Responsabilité |
| --- | --- | --- |
| `mon-projet` | Racine du dépôt | Espace de travail et configuration commune |
| `GestionCabinetMedical` | `projects/GestionCabinetMedical/GestionCabinetMedical/` | Configuration Django du cabinet : settings, routage, ASGI et WSGI |
| `AccountApp` | `projects/GestionCabinetMedical/AccountApp/` | Utilisateurs, médecins, patients, spécialités, administration et pages des comptes |
| `AppointmentApp` | `projects/GestionCabinetMedical/AppointmentApp/` | Rendez-vous, formulaires, vues, gabarits, administration et API |
| `monprojet` | `projects/monprojet/monprojet/` | Configuration Django du catalogue |
| `catalog` | `projects/monprojet/catalog/` | Produits, administration, données de démonstration et tests |

Le déplacement des dossiers conserve les noms Python des configurations, applications, classes et champs. Les deux `manage.py` chargent chacun leur propre configuration ; il faut choisir celui du projet à exécuter.

## Cabinet médical

`AccountApp.User` hérite de `AbstractUser`. `Doctor` et `Patient` héritent de `User` par héritage multi-tables, sans redéclarer les champs du compte. Leur clé primaire correspond au lien `user_ptr`.

`Doctor.specialties` est une relation many-to-many simple vers `Specialty`. `Appointment` possède deux clés étrangères indépendantes, `doctor` et `patient` ; un même couple médecin-patient peut avoir plusieurs consultations. La contrainte SQL interdit deux rendez-vous du même médecin au même instant.

Les règles métier sont définies dans les modèles et leurs validateurs. Les ModelForm, Django Admin et l’API les appliquent avant l’enregistrement. Les gabarits se trouvent dans les applications, avec un modèle de page commun et un en-tête inclus. Les CSS et le logo sont des fichiers statiques locaux.

Le routage du projet inclut `AccountApp.urls`, `AppointmentApp.urls`, les routes de l’API et l’administration. Les vues publiques suivent le contexte pédagogique du PDF : le patient est identifié dans l’URL. L’API utilise les sessions et les permissions Django ; son contrat est décrit dans [API.md](API.md).

## Catalogue

`catalog.Product` contient `name`, `description`, `price`, `quantity`, `is_available` et `created_at`. `ProductAdmin` assure les opérations de gestion, la recherche, les filtres, le tri et les actions en masse.

Le catalogue utilise ses propres utilisateurs, groupes et permissions dans sa propre base. Un compte créé pour le cabinet n’est donc pas automatiquement un compte du catalogue.

## Données et environnement locaux

| Élément | Chemin depuis la racine |
| --- | --- |
| Environnement Python partagé | `.venv/` |
| Base du cabinet | `projects/GestionCabinetMedical/koussay3A12.sqlite3` |
| Ordonnances du cabinet | `projects/GestionCabinetMedical/media/prescriptions/` |
| Base du catalogue | `projects/monprojet/koussay3A12.sqlite3` |

Les deux bases portent le nom de classe `koussay3A12.sqlite3` et restent séparées dans leurs dossiers respectifs. Les bases et médias existants suivent leur projet. Ils sont distincts des fichiers de migration, qui font partie du code. `migrate` prépare le schéma ; les commandes de démonstration ajoutent séparément les données fictives.

## Outils communs

- `scripts/setup.ps1` : environnement, dépendances et migrations des deux projets.
- `scripts/start.ps1` : serveur du projet choisi, avec port configurable.
- `scripts/check.ps1` : configuration, état des migrations du code et suites de tests.
- `.vscode/` : interpréteur et tâches pour le même classement.
- `.github/workflows/` : vérification des deux projets sur Python 3.12.

Les commandes manuelles équivalentes sont présentées dans [installation.md](installation.md).
