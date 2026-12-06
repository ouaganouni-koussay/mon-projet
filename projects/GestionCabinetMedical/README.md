# GestionCabinetMedical : atelier du cabinet médical

Projet Django de l’étude de cas **Etude de cas -CRUDFinal** : modèles, Back-Office, Front-Office, formulaires et API REST. Les noms `GestionCabinetMedical`, `AccountApp`, `AppointmentApp` et les classes métier d’origine sont conservés.

## Lancer et préparer les données

L’installation commune se fait une fois depuis la racine du dépôt avec `scripts/setup.ps1` ; voir [la notice d’installation](../../docs/installation.md).

Depuis ce dossier `projects/GestionCabinetMedical`, les commandes directes sont :

```powershell
..\..\.venv\Scripts\python.exe manage.py migrate
..\..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Ouvrir [l’accueil](http://127.0.0.1:8000/) ou [l’administration](http://127.0.0.1:8000/admin/). **Ctrl + C** arrête le serveur. Dans VS Code ouvert à la racine, la tâche « Cabinet médical : démarrer » lance le même projet.

Pour ajouter les données fictives et créer séparément son administrateur :

```powershell
..\..\.venv\Scripts\python.exe manage.py seed_demo --password "CHOISIR_UN_MOT_DE_PASSE"
..\..\.venv\Scripts\python.exe manage.py createsuperuser
```

`seed_demo` prépare 5 spécialités, 5 médecins, 5 patients, au moins 10 rendez-vous fictifs et `secretaire1` dans `Secrétaires`. Choisir son propre mot de passe initial. Une relance conserve les comptes, leurs mots de passe et les données existantes. Aucun compte n’est créé automatiquement par le script d’installation.

La base est `koussay3A12.sqlite3` dans ce dossier. Elle reste distincte de la base du même nom utilisée par le catalogue. Les ordonnances locales se trouvent dans `media/prescriptions/`.

## Modèles et responsabilités

| Nom conservé | Rôle |
| --- | --- |
| `AccountApp.User` | Modèle personnalisé héritant de `AbstractUser`, sans champ supplémentaire |
| `AccountApp.Doctor` | Médecin, inscription unique de six caractères, téléphone et spécialités |
| `AccountApp.Patient` | Patient, CIN unique, téléphone et date de naissance |
| `AccountApp.Specialty` | Liste ouverte des spécialités, reliée aux médecins par ManyToMany |
| `AppointmentApp.Appointment` | Rendez-vous autonome reliant un médecin et un patient |

`Doctor` et `Patient` héritent de `User` par héritage multi-tables. Leurs noms, prénoms, e-mails et identifiants de connexion sont hérités. `Appointment` utilise deux ForeignKey distinctes ; plusieurs consultations du même couple médecin-patient sont possibles.

## Correspondance avec le PDF et les captures

| Partie | Réalisation |
| --- | --- |
| I–II | Projet et applications, utilisateur personnalisé, héritage, relations, migrations, validations et médias |
| III | Admin français, listes, recherche, filtres, tri, fieldsets, ordonnance PDF, inline patient et actions confirmer/annuler |
| III : comptes | Mots de passe hachés par UserAdmin, identifiants métier en lecture seule après création et permissions Secrétaires |
| Complément Admin | Colonne médecin : minutes des consultations confirmées du jour local, sans requête supplémentaire par ligne |
| IV.1–4 | Routes incluses et nommées, bonjour dynamique, liste fonctionnelle des médecins et détail avec 404 |
| IV.5–6 | Statuts filtrés par `re_path` strict : en-attente, confirme, annule |
| IV.7 | Détail du rendez-vous limité au patient de l’URL, ordonnance ou « Aucune ordonnance » |
| V.8–9 | ListView médecins/patients, tableau MesRdv trié par date, libellés de statut et liens `{% url %}` |
| V.10 | UpdateView patient limitée aux rendez-vous en attente ; date et motif seulement |
| V.11 | Annulation par POST avec CSRF et bouton désactivé une fois annulé |
| V.12 | DeleteView : confirmation GET, suppression POST, retour aux patients |
| V.13–15 | ListView/DetailView des rendez-vous et CreateView associant le patient de l’URL avec statut PENDING |
| Défis des captures | CRUD général, ModelForm, ajout fonctionnel et générique, `get_absolute_url()`, regex du matricule |
| Objectif REST | API DRF, session et permissions Django ; [contrat détaillé](../../docs/API.md) |

Les gabarits utilisent une base commune, un en-tête inclus, des fichiers statiques locaux, un logo, `{% for %}/{% empty %}`, `{% if %}`, le filtre `date` et des liens nommés. Les variantes fonctionnelles et génériques partagent les mêmes gabarits pour faciliter leur comparaison.

## Routes à essayer

| URL | Fonction |
| --- | --- |
| `/` | Accueil, statistiques et prochaines consultations |
| `/bonjour/koussay3A12/` | HttpResponse « Bonjour koussay3A12 » |
| `/medecins/` | ListView triée par username et affichage des spécialités |
| `/medecins/fonction/` | Même liste avec une fonction et render |
| `/medecins/<doctor_id>/` | Fiche médecin, spécialités, consultations et patients |
| `/patients/` | Choix du patient |
| `/rdv/<patient_id>/` | Mes rendez-vous : détails, modifier, annuler, supprimer |
| `/rdv/<patient_id>/nouveau/` | Prendre rendez-vous sans choisir le patient ni le statut |
| `/rdv/<patient_id>/<rdv_id>/` | Détail appartenant au patient de l’URL |
| `/rdv/` | Planning général et liens du CRUD |
| `/rdv/fonction/` | Liste fonctionnelle avec gabarit commun |
| `/rdv/rendez-vous/en-attente/` | Filtre regex ; variantes `confirme` et `annule` |
| `/rdv/detail/<pk>/` | DetailView, cible de `get_absolute_url()` |
| `/rdv/ajouter/` | CreateView et ModelForm du CRUD général |
| `/rdv/ajouter/fonction/` | Même ajout avec une fonction et ModelForm |
| `/rdv/<pk>/modifier/` | Modification générale : participants, date, motif et statut |
| `/rdv/<pk>/supprimer/` | Confirmation de suppression puis POST |
| `/medecin/<matricule>/` | Défi regex : licence de six chiffres exactement |
| `/admin/` | Back-Office |
| `/api/` | API REST réservée aux comptes équipe autorisés |
| `/api-auth/login/` | Connexion à l’API navigable |

La route du défi matricule accepte six chiffres ; le champ métier `license_number` accepte six caractères. Les autres fiches médecin utilisent leur identifiant entier.

## Règles métier

La CIN et le téléphone contiennent huit chiffres. La naissance doit être antérieure au jour courant. Le numéro d’inscription est unique et comporte six caractères. L’ordonnance est facultative et limitée à l’extension PDF.

Deux consultations du même médecin au même instant sont refusées. Une nouvelle date doit être future ; un rendez-vous passé reste modifiable si sa date ne change pas. Les formulaires conservent les secondes de l’instant d’origine lorsque la minute affichée reste identique.

Le formulaire patient ignore les tentatives de changer le patient, le médecin à la modification ou le statut. Une URL patient ne peut pas cibler le rendez-vous d’un autre patient. Le CRUD général des captures permet la gestion des participants et du statut.

Les vues publiques identifient le patient par son URL, conformément au PDF : l’atelier est prévu pour la démonstration locale avec données fictives. L’API exige une session équipe et les permissions du modèle ; le secrétariat ne peut pas supprimer de rendez-vous.

ModelForm, Django Admin et `full_clean()` exécutent les validations ; `save()` seul ne les exécute pas. Les conflits de réservation sont rendus comme erreurs de formulaire ou de validation API. L’unicité concerne le même instant et ne détecte pas les chevauchements de durées. Le contrôle PDF porte sur l’extension.

## Vérification

Depuis ce dossier :

```powershell
..\..\.venv\Scripts\python.exe manage.py check
..\..\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
..\..\.venv\Scripts\python.exe manage.py showmigrations AccountApp AppointmentApp
..\..\.venv\Scripts\python.exe manage.py test AccountApp AppointmentApp
```

Les tests utilisent une base temporaire et couvrent les modèles, l’admin, les permissions, la démonstration, les pages, le CRUD, l’appartenance au patient, le CSRF et l’API. Les commandes communes et les parcours manuels sont présentés dans [validation.md](../../docs/validation.md).

Le TP `Product` se trouve dans le projet voisin [monprojet](../monprojet/README.md), exécuté par son propre `manage.py` sur le port 8001.
