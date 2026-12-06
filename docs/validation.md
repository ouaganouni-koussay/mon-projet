# Validation des ateliers

Les deux projets se vérifient indépendamment avec leur propre configuration Django. Les tests créent une base temporaire ; ils ne réutilisent pas les données de démonstration de la base locale.

## Contrôle commun

Depuis la racine :

```powershell
powershell -File .\scripts\check.ps1
```

Le script exécute `check`, vérifie qu’aucune migration du code ne manque avec `makemigrations --check --dry-run`, puis lance les tests des deux projets. Il n’applique pas de migration à la base de travail. La préparation du schéma se fait avec `setup.ps1` ou `migrate`.

## Commandes par projet

Cabinet médical :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py check
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py showmigrations AccountApp AppointmentApp
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py test AccountApp AppointmentApp
```

Catalogue :

```powershell
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py check
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe .\projects\monprojet\manage.py test catalog
```

## Couverture fonctionnelle

| Domaine | Comportements vérifiés |
| --- | --- |
| Modèles du cabinet | Héritage utilisateur, relations, formats des identifiants, dates, ordonnance PDF et unicité médecin/instant |
| Administration | Formulaires, mots de passe, identifiants métier en lecture seule, inline patient, filtres, actions et permissions |
| Colonne médecin | Minutes confirmées du jour local ; exclusion des autres jours et statuts |
| Pages et routes | Vues fonctionnelles/génériques, gabarits, listes vides, tri, 404 et regex de statut |
| CRUD patient | Patient fourni par l’URL, rendez-vous en attente seulement à la modification, absence de modification croisée, annulation POST et CSRF |
| CRUD général | Création, modification, confirmation de suppression, validation de date et créneau occupé |
| API REST | Session équipe, droits de consultation/modification/suppression, CSRF, validation et absence d’écriture après refus |
| Catalogue | Modèle `Product`, CRUD Admin, recherche, filtres, tri, actions et gestion des permissions |
| Démonstration | Données fictives, relance sans écrasement des données et conservation des comptes existants |

Les tests API peuvent être lancés seuls :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py test AppointmentApp.test_api
```

Le workflow GitHub Actions exécute les contrôles et tests des deux projets sur Python 3.12. Les résultats de test décrivent le comportement local du code, sans constituer une vérification d’un déploiement externe.

## Parcours manuel du cabinet

1. Ouvrir l’accueil, les médecins et les patients ; consulter les spécialités et les liens vers les rendez-vous.
2. Prendre un rendez-vous pour un patient ; saisir ensuite une date passée ou un créneau déjà pris et observer l’erreur du formulaire.
3. Modifier un rendez-vous en attente, puis l’annuler. Vérifier que l’annulation utilise POST et que le bouton devient désactivé.
4. Consulter un détail sans ordonnance puis avec une ordonnance PDF. Une URL associant un autre patient au rendez-vous doit répondre 404.
5. Ouvrir la confirmation de suppression et revenir à la liste ; aucune suppression ne doit avoir lieu sur GET.
6. Dans l’admin, rechercher un patient, filtrer les rendez-vous et exécuter les actions confirmer/annuler.
7. Comparer le superutilisateur et `secretaire1` : le secrétariat peut ajouter/modifier les rendez-vous, sans supprimer.
8. Ouvrir l’API avec une session autorisée et comparer les mêmes droits avec le [contrat API](API.md).

## Parcours manuel du catalogue

1. Créer puis modifier un produit dans l’admin ; vérifier ses sections Informations, Stock et Suivi.
2. Rechercher un nom ou une description, filtrer la disponibilité ou la date et trier les colonnes.
3. Sélectionner des produits et utiliser les actions de disponibilité ; vérifier le message indiquant le nombre de produits modifiés.
4. Ouvrir la confirmation de suppression avant d’envoyer le POST.
5. Comparer les accès du superutilisateur, d’un membre de `Gestionnaires Catalogue` et d’un compte équipe sans permission.

Les noms et routes des ateliers sont conservés ; le classement des dossiers ne modifie pas ces parcours.
