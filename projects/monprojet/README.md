# monprojet : TP catalogue et Django Admin

Le projet Django `monprojet` contient l’application `catalog` et son modèle `Product`. Ses noms d’origine sont conservés. Le cabinet médical se trouve dans le projet voisin [GestionCabinetMedical](../GestionCabinetMedical/README.md).

## Démarrer

Préparer d’abord l’environnement partagé avec `scripts/setup.ps1` depuis la racine ; voir [installation.md](../../docs/installation.md).

Depuis ce dossier `projects/monprojet` :

```powershell
..\..\.venv\Scripts\python.exe manage.py migrate
..\..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001
```

Ouvrir [l’accueil](http://127.0.0.1:8001/) ou [l’administration](http://127.0.0.1:8001/admin/). **Ctrl + C** arrête le serveur. Dans VS Code ouvert à la racine, la tâche « Catalogue : démarrer » utilise la même configuration.

La base locale porte le nom de classe `koussay3A12.sqlite3` dans ce dossier. Elle est indépendante de la base médicale, même si les deux fichiers portent le même nom.

## Modèle et administration

| Élément conservé | Rôle |
| --- | --- |
| `monprojet` | Configuration, routage, ASGI et WSGI du projet |
| `catalog` | Application du catalogue |
| `Product` | Produit : nom, description facultative, prix, quantité, disponibilité et date de création |
| `ProductAdmin` | Administration enregistrée avec `@admin.register(Product)` |

`Product.__str__()` renvoie son nom. `ProductAdmin` affiche le nom, le prix, la quantité, la date de création et une colonne « Valeur du stock » calculant prix × quantité.

L’administration propose :

- CRUD avec page de confirmation avant la suppression ;
- recherche par nom ou description, filtres par date et disponibilité, tri alphabétique ;
- formulaires regroupés en Informations, Stock et Suivi, avec `created_at` en lecture seule ;
- actions en masse pour marquer disponible ou indisponible, avec le nombre de produits traités.

Les actions utilisent `queryset.update()` et exigent la permission de modification. Django Admin génère les formulaires d’ajout et de modification à partir du modèle.

## Données fictives et comptes

Depuis ce dossier :

```powershell
..\..\.venv\Scripts\python.exe manage.py seed_catalog_demo
..\..\.venv\Scripts\python.exe manage.py createsuperuser
```

La commande de démonstration prépare dix produits fictifs et `Gestionnaires Catalogue`, avec les permissions de consultation, ajout, modification et suppression de `Product`. Elle réutilise les produits présents et conserve leurs valeurs modifiées. Aucun utilisateur n’est créé par défaut.

Pour créer aussi un compte équipe sans privilège superutilisateur, choisir son propre mot de passe :

```powershell
..\..\.venv\Scripts\python.exe manage.py seed_catalog_demo --create-manager --username gestionnaire_catalogue --password "CHOISIR_UN_MOT_DE_PASSE"
```

Le compte créé est actif, membre de l’équipe et du groupe. Si ce nom d’utilisateur existe déjà, son mot de passe et ses droits restent inchangés. Aucun mot de passe fixe n’est défini dans le code.

Les utilisateurs et groupes du cabinet médical appartiennent à une autre base ; créer les comptes du catalogue séparément.

## Vérifier le TP

```powershell
..\..\.venv\Scripts\python.exe manage.py check
..\..\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
..\..\.venv\Scripts\python.exe manage.py test catalog
```

Les tests utilisent une base temporaire. Pour une démonstration, ajouter un produit, modifier son prix, rechercher un nom, filtrer la disponibilité, trier les colonnes puis exécuter une action en masse. Ouvrir la confirmation de suppression avant de valider son POST. Comparer les accès du superutilisateur, du gestionnaire et d’un compte équipe sans permissions.

Les contrôles des deux projets et les parcours complets sont décrits dans [validation.md](../../docs/validation.md).
