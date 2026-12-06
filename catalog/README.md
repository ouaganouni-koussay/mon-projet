# TP catalogue : modèles et Django Admin

Cette application appartient au projet d'introduction `monprojet`, exécuté par le `manage.py` à la racine du dépôt. Le cabinet médical est un projet séparé dans `GestionCabinetMedical_Atelier/`.

`Product` possède un nom, une description facultative, un prix décimal, une quantité, une disponibilité et une date de création automatique. Son administration permet le CRUD, la recherche par nom ou description, les filtres par date et disponibilité, le tri alphabétique et les actions en masse. La colonne « Valeur du stock » calcule prix × quantité.

Depuis la racine du dépôt, avec l'interpréteur de l'environnement du projet :

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py migrate
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py seed_catalog_demo
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py runserver 127.0.0.1:8001
```

La commande crée dix produits fictifs et le groupe `Gestionnaires Catalogue` avec les permissions de consultation, ajout, modification et suppression des produits. Elle réutilise les produits déjà présents et conserve leurs valeurs modifiées. Aucun utilisateur n'est créé par défaut.

Pour créer aussi un gestionnaire du catalogue, choisir son propre mot de passe :

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py seed_catalog_demo --create-manager --username gestionnaire_catalogue --password "CHOISIR_UN_MOT_DE_PASSE"
```

Le nouveau compte est actif et membre de l'équipe, sans privilège superutilisateur. Si ce nom d'utilisateur existe déjà, son mot de passe et ses droits restent inchangés. La commande ne crée aucun administrateur.

Ouvrir <http://127.0.0.1:8001/admin/>. Dans le formulaire produit, les champs sont regroupés en Informations, Stock et Suivi. La date de création est affichée en lecture seule. L'accueil original reste accessible sur <http://127.0.0.1:8001/>.

Les contrôles et tests utilisent une base temporaire :

```powershell
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py check
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py makemigrations --check --dry-run
.\GestionCabinetMedical_Atelier\env\Scripts\python.exe manage.py test catalog
```
