# Atelier complet — Gestion des rendez-vous d’un cabinet médical

Projet `GestionCabinetMedical`, Python 3.12, Django 5.2 LTS, Django REST Framework et SQLite. Les applications `AccountApp` et `AppointmentApp` suivent le diagramme du PDF **Etude de cas -CRUDFinal**. Les exemples Book/Product des captures sont adaptés aux entités du cabinet.

## Lancer le projet dans VS Code

Dans le dossier `mon-projet` déjà ouvert, **Ctrl + Maj + B** lance la tâche « Cabinet médical : démarrer ». Ouvrir ensuite http://127.0.0.1:8000/ ; l’administration est sur http://127.0.0.1:8000/admin/.

Depuis ce dossier `GestionCabinetMedical_Atelier`, les mêmes commandes sont :

```powershell
.\env\Scripts\python.exe manage.py migrate
.\env\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

**Ctrl + C** arrête le serveur. Il n’est pas nécessaire d’activer l’environnement ni de modifier la politique PowerShell.

## Préparer une nouvelle installation

Après extraction de l’archive, ouvrir un terminal à côté de `manage.py` :

```powershell
py -3.12 -m venv env
.\env\Scripts\python.exe -m pip install -r requirements.txt
.\env\Scripts\python.exe manage.py migrate
.\env\Scripts\python.exe manage.py seed_demo --password "CHOISIR_UN_MOT_DE_PASSE"
.\env\Scripts\python.exe manage.py createsuperuser
.\env\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

`seed_demo` crée 5 spécialités, 5 médecins, 5 patients, 10 rendez-vous fictifs et `secretaire1` dans le groupe `Secrétaires`. Choisir un vrai mot de passe à la place du texte d’exemple. Une relance conserve les comptes, leurs mots de passe et les données existantes. La base porte le nom de classe déjà choisi : `koussay3A12.sqlite3`.

## Correspondance avec le PDF

| Partie | Réalisation |
| --- | --- |
| I–II | Projet et applications, `User(AbstractUser)`, héritage multi-tables Doctor/Patient, M2M Specialty, relations, migrations, validations, médias |
| III | Admin français, listes/recherche/filtres/tri, fieldsets, ordonnance PDF, inline patient, actions confirmer/annuler, identifiants métier en lecture seule, permissions Secrétaires |
| Complément Admin | Colonne médecin : total des minutes confirmées du jour local, sans compter les consultations en attente ou annulées |
| IV.1–4 | Routes incluses et nommées, bonjour dynamique, liste médecins fonctionnelle, détail médecin et ses patients avec 404 |
| IV.5–6 | Filtre de statut via `re_path` strict : en-attente, confirme, annule |
| IV.7 | Détail du rendez-vous limité au patient de l’URL, lien ordonnance ou « Aucune ordonnance » |
| V.8–9 | ListView médecins/patients, tableau MesRdv trié par date, libellés de statut et liens `{% url %}` |
| V.10 | UpdateView patient limitée aux rendez-vous en attente ; champs date/motif seulement |
| V.11 | Annulation par POST avec CSRF ; bouton désactivé une fois annulé |
| V.12 | DeleteView avec confirmation GET puis suppression POST, retour à la liste patients |
| V.13–15 | ListView et DetailView rendez-vous, CreateView associant le patient de l’URL avec statut PENDING |
| API annoncée en introduction | DRF : médecins/patients/spécialités en lecture seule, CRUD des rendez-vous, session et permissions Django |

## Routes à essayer

| URL | Fonction |
| --- | --- |
| `/` | Accueil, statistiques, prochaines consultations |
| `/bonjour/koussay3A12/` | HttpResponse « Bonjour koussay3A12 » |
| `/medecins/` | Liste générique triée par username et spécialités |
| `/medecins/fonction/` | Même résultat avec une fonction et render |
| `/medecins/<doctor_id>/` | Fiche médecin, spécialités, consultations et patients |
| `/patients/` | Choisir un patient |
| `/rdv/<patient_id>/` | Mes rendez-vous : détails, modifier, annuler, supprimer |
| `/rdv/<patient_id>/nouveau/` | Prendre rendez-vous sans choisir le patient ni le statut |
| `/rdv/<patient_id>/<rdv_id>/` | Détail appartenant au patient de l’URL |
| `/rdv/` | Planning général avec liens du CRUD |
| `/rdv/fonction/` | Liste fonctionnelle, gabarit commun |
| `/rdv/rendez-vous/en-attente/` | Filtre regex (également confirme et annule) |
| `/rdv/detail/<pk>/` | DetailView et cible de `get_absolute_url()` |
| `/rdv/ajouter/` | CRUD général : CreateView avec ModelForm |
| `/rdv/ajouter/fonction/` | Défi : même ajout avec fonction et ModelForm |
| `/rdv/<pk>/modifier/` | CRUD général : modifier participants, date, motif et statut |
| `/rdv/<pk>/supprimer/` | CRUD général : page de confirmation puis POST |
| `/medecin/<matricule>/` | Défi regex : exactement 6 chiffres, recherche par license_number |
| `/admin/` | Back-Office |
| `/api/` | API REST réservée aux comptes équipe autorisés |
| `/api-auth/login/` | Connexion à l’API navigable |

Les variantes fonctionnelles et génériques utilisent les mêmes gabarits pour permettre la comparaison demandée par les captures. La base commune, l’en-tête inclus, les fichiers statiques, le logo, `{% for %}/{% empty %}`, `{% if %}`, le filtre `date` et les liens nommés sont utilisés dans les pages.

## Règles métier et contexte pédagogique

La naissance doit être passée ; CIN et téléphone ont 8 chiffres ; l’inscription médicale a 6 caractères et est unique. L’ordonnance est facultative, avec extension PDF. Deux consultations du même médecin au même instant sont refusées. Les rendez-vous passés restent modifiables si leur date ne change pas. Les formulaires conservent les secondes de l’instant d’origine lorsque la minute affichée reste identique.

Le formulaire patient ignore les tentatives de changer le patient, le médecin (à la modification) ou le statut. Une URL patient ne peut pas viser le rendez-vous d’un autre patient. Le CRUD général des captures permet volontairement de gérer participants et statut. Les vues publiques identifient le patient par son URL, conformément au PDF : ce sont des exercices locaux avec données fictives, sans authentification patient. L’API, elle, exige une session équipe et les permissions du modèle ; le secrétariat n’a pas le droit de supprimer. Son contrat est décrit dans [API.md](API.md).

Les validations sont exécutées par ModelForm, l’admin et full_clean(), pas par save() seul. Les vues et l’API transforment les conflits de réservation en erreurs de formulaire/validation. L’unicité concerne le même instant et ne détecte pas les chevauchements de durées. Le contrôle PDF porte sur l’extension.

## Vérifier

```powershell
.\env\Scripts\python.exe manage.py check
.\env\Scripts\python.exe manage.py makemigrations --check --dry-run
.\env\Scripts\python.exe manage.py showmigrations AccountApp AppointmentApp
.\env\Scripts\python.exe manage.py test AccountApp AppointmentApp
```

Les tests utilisent une base temporaire. Ils couvrent modèles, admin, permissions, données de démonstration, vues, CRUD, appartenance au patient, CSRF, dates, créneaux occupés et API. GitHub Actions exécute les contrôles dans ce dossier, puis vérifie séparément l’ancien exercice catalog de la racine.

Le TP catalogue des nouvelles captures est réalisé séparément à la racine du dépôt, dans l’application `catalog`, sur le port 8001. Son modèle Product, son administration, ses dix produits fictifs et son groupe Gestionnaires Catalogue sont décrits dans la notice racine.

Le dossier historique `CabinetMedicalAtelier/` n’est pas exécuté. Les environnements, bases, médias, accès personnels et caches ne sont pas inclus dans l’archive. Les comptes administrateurs déjà présents dans la base locale sont conservés.
