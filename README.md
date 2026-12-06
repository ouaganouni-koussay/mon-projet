# Ateliers Django : cabinet médical et catalogue

Deux projets pédagogiques sont disponibles dans ce dépôt. Ils utilisent Django 5.2 LTS et des bases SQLite distinctes.

| Atelier | Configuration | Accès local |
| --- | --- | --- |
| Cabinet médical — étude de cas CRUD Final | `GestionCabinetMedical_Atelier/GestionCabinetMedical` | http://127.0.0.1:8000/ |
| Catalogue — TP Django Admin des captures | `monprojet`, application `catalog` à la racine | http://127.0.0.1:8001/ |

## Démarrer dans VS Code

Ouvrir le dossier `mon-projet` dans VS Code.

- **Ctrl + Maj + B** : démarrer le cabinet médical.
- **Terminal > Exécuter la tâche > Catalogue : démarrer** : démarrer le catalogue.
- Les tâches « Cabinet médical : tests » et « Catalogue : tests » vérifient chaque atelier sur une base temporaire.

Ces tâches utilisent l’environnement Python 3.12 du cabinet pour les deux projets. Aucun changement de politique PowerShell ni activation n’est nécessaire.

## Installation après extraction de l’archive

Depuis ce dossier, à côté du `manage.py` racine :

```powershell
py -3.12 -m venv GestionCabinetMedical_Atelier\env
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe -m pip install -r .\GestionCabinetMedical_Atelier\requirements.txt
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py migrate
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py migrate
```

## Cabinet médical

Le cabinet comprend les modèles et migrations, Django Admin, les vues fonctionnelles et génériques, les formulaires, les gabarits du Front-Office et l’API REST avec Django REST Framework.

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py seed_demo --password "CHOISIR_UN_MOT_DE_PASSE"
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py createsuperuser
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py runserver 127.0.0.1:8000
```

`seed_demo` crée 5 spécialités, 5 médecins, 5 patients, 10 rendez-vous fictifs et le groupe `Secrétaires`. Une relance conserve les données et les mots de passe existants.

- Accueil : http://127.0.0.1:8000/
- Médecins : http://127.0.0.1:8000/medecins/
- Patients : http://127.0.0.1:8000/patients/
- Rendez-vous : http://127.0.0.1:8000/rdv/
- Administration : http://127.0.0.1:8000/admin/
- API REST : http://127.0.0.1:8000/api/ ; [contrat et permissions](GestionCabinetMedical_Atelier/API.md).

La [notice détaillée](GestionCabinetMedical_Atelier/README.md) donne la correspondance avec les parties I–V du PDF et les défis des captures. L’admin médecin inclut le total des minutes de rendez-vous confirmés du jour local, calculé sans requête supplémentaire par ligne.

## TP catalogue : modèle, administration et permissions

Le modèle `Product` contient `name`, `description`, `price`, `quantity`, `is_available` et `created_at`. Son nom est affiché grâce à `__str__()`.

`ProductAdmin` utilise `@admin.register`, plusieurs colonnes, une colonne calculée de valeur du stock, des filtres date/disponibilité, la recherche par nom/description, le tri par nom et des sections de formulaire. `created_at` reste en lecture seule. Les actions de disponibilité utilisent `queryset.update()`, indiquent le nombre de produits traités et exigent la permission de modification.

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py seed_catalog_demo
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py createsuperuser
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py runserver 127.0.0.1:8001
```

La commande de démonstration crée 10 produits fictifs et le groupe `Gestionnaires Catalogue` avec les permissions de consultation, ajout, modification et suppression de Product. Pour créer aussi un compte équipe sans privilège superutilisateur :

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py seed_catalog_demo --create-manager --password "CHOISIR_UN_MOT_DE_PASSE"
```

Le compte est `gestionnaire_catalogue`. Les comptes déjà présents et leurs mots de passe sont conservés. Les comptes et mots de passe réels ne sont jamais intégrés à l’archive du code.

- Accueil du catalogue : http://127.0.0.1:8001/
- Gestion des produits : http://127.0.0.1:8001/admin/catalog/product/
- Groupes et utilisateurs : http://127.0.0.1:8001/admin/

Parcours : ajouter un produit, modifier son prix, rechercher un nom, filtrer la disponibilité ou la date, trier les colonnes, exécuter une action en masse et consulter la confirmation de suppression. Comparer ensuite les accès du superutilisateur, du gestionnaire et d’un compte équipe sans permissions.

Le script `start.ps1` reste disponible pour préparer un environnement racine `.venv` et lancer ce catalogue sur 8001.

## Vérifications

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py check
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py makemigrations --check --dry-run
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe .\GestionCabinetMedical_Atelier\manage.py test AccountApp AppointmentApp
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py check
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py makemigrations --check --dry-run
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py test catalog
```

GitHub Actions vérifie les deux projets sur Python 3.12. Les tests utilisent des bases temporaires. La base du cabinet est `GestionCabinetMedical_Atelier/koussay3A12.sqlite3` ; celle du catalogue est `db.sqlite3`. **Ctrl + C** arrête chaque serveur.

Les anciens dossiers `AccountApp/` et `AppointmentApp/` à la racine et `GestionCabinetMedical_Atelier/CabinetMedicalAtelier/` sont conservés dans le dépôt, mais ne sont pas les applications exécutées. Les environnements, bases locales, médias et accès personnels sont exclus de Git et de l’archive. Le rendu sert à la démonstration locale avec données fictives.
