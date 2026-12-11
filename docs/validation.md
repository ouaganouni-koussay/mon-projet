# Validation du cabinet médical

Les contrôles utilisent la configuration Django de `GestionCabinetMedical`. Les commandes vérifient la configuration et les migrations ; les fonctionnalités se vérifient avec les parcours manuels ci-dessous.

## Contrôles Django

Depuis la racine du dépôt :

```powershell
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py check
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe .\projects\GestionCabinetMedical\manage.py showmigrations AccountApp AppointmentApp
```

`check` contrôle la configuration et `makemigrations --check --dry-run` vérifie qu’aucune migration du code ne manque. Ces commandes n’appliquent pas de migration à la base de travail. La préparation du schéma se fait avec `manage.py migrate`.

## Points de vérification manuelle

| Domaine | Comportements à contrôler |
| --- | --- |
| Modèles | Héritage utilisateur, relations, formats des identifiants, dates, ordonnance PDF et unicité médecin/instant |
| Administration | Formulaires, mots de passe, identifiants métier en lecture seule, inline patient, filtres, actions et permissions |
| Colonne médecin | Minutes confirmées du jour local ; exclusion des autres jours et statuts |
| Pages et routes | Vues fonctionnelles/génériques, gabarits, listes vides, tri, 404 et regex de statut |
| CRUD spécialités | Liste et détail publics (ID, dates et médecins associés), écriture protégée par permissions Django, suppression POST conservant les médecins |
| CRUD patient | Patient fourni par l’URL, rendez-vous en attente seulement à la modification, absence de modification croisée, annulation POST et CSRF |
| CRUD général | Création, modification, confirmation de suppression, validation de date et créneau occupé |
| API REST | Session équipe, droits de consultation/modification/suppression, CSRF, validation et absence d’écriture après refus |
| Démonstration | Données fictives, relance sans écrasement des données et conservation des comptes existants |

Le workflow GitHub Actions exécute les contrôles Django et applique les migrations sur une base neuve avec Python 3.12. Les fonctionnalités du cabinet et de l’API se vérifient avec les parcours manuels ci-dessous et dans [le contrat API](API.md).

## Parcours manuel

1. Ouvrir l’accueil, les médecins et les patients ; consulter les liens vers les rendez-vous. Depuis la navigation, ouvrir `/specialites/` et vérifier que la page affiche uniquement les noms des spécialités, triés de A à Z, sans liste de médecins.
2. Prendre un rendez-vous pour un patient ; saisir ensuite une date passée ou un créneau déjà pris et observer l’erreur du formulaire.
3. Modifier un rendez-vous en attente, puis l’annuler. Vérifier que l’annulation utilise POST et que le bouton devient désactivé.
4. Consulter un détail sans ordonnance puis avec une ordonnance PDF. Une URL associant un autre patient au rendez-vous doit répondre 404.
5. Ouvrir la confirmation de suppression et revenir à la liste ; aucune suppression ne doit avoir lieu sur GET.
6. Dans l’admin, rechercher un patient, filtrer les rendez-vous et exécuter les actions confirmer/annuler.
7. Comparer le superutilisateur et `secretaire1` : le secrétariat peut ajouter/modifier les rendez-vous, sans supprimer.
8. Ouvrir l’API avec une session autorisée et comparer les mêmes droits avec le [contrat API](API.md).
9. Depuis `/specialites/`, ouvrir le détail `/specialites/<int:pk>/`. Avec un compte équipe disposant de `add_specialty`, `change_specialty` et `delete_specialty`, créer puis modifier une spécialité via les liens de gestion. Vérifier le refus de chaque opération avec un compte sans la permission requise. Vérifier que le formulaire et l'administration refusent un nom vide ou déjà utilisé.
10. Associer cette spécialité à un médecin, ouvrir `/specialites/<int:pk>/supprimer/`, puis confirmer par POST. Vérifier que la spécialité et son association disparaissent, tandis que le médecin est conservé ; un simple GET doit seulement afficher la confirmation.

Les noms et routes du cabinet médical sont conservés.
