# Gestion des rendez-vous d’un cabinet médical

Projet de l’atelier Django « Models & Migrations ». La configuration porte le nom `monprojet`, comme sur les captures du cours. Les applications métier sont `AccountApp` et `AppointmentApp`.

La page d’accueil `/` fonctionne et donne accès à l’administration. L’administration permet de créer, rechercher, modifier et supprimer les spécialités, médecins, patients et rendez-vous. Les interfaces publiques de réservation et l’API REST correspondent aux ateliers suivants et ne sont pas incluses ici.

## Démarrage sous Windows PowerShell

Prérequis du cours : Python 3.12. Ouvrir un terminal dans ce dossier, à côté de `manage.py`.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

Le script crée `.venv`, installe Django, vérifie la configuration et applique les migrations. Sur une base neuve, il demande de créer le compte administrateur avant de lancer le serveur. Le mot de passe saisi est invisible ; c’est normal.

- Accueil : http://127.0.0.1:8001/
- Administration : http://127.0.0.1:8001/admin/

Le compte administrateur se connecte avec son **nom d’utilisateur** et son mot de passe. Aucun compte ni mot de passe réel n’est publié dans ce dépôt. Arrêter le serveur avec Ctrl+C. Pour choisir un autre port : `powershell -ExecutionPolicy Bypass -File .\start.ps1 -Port 8002`.

## Commandes une par une

Ces commandes utilisent directement l’exécutable Python du projet : aucune activation de l’environnement n’est nécessaire.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py showmigrations AccountApp AppointmentApp
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py test AccountApp AppointmentApp
.\.venv\Scripts\python.exe manage.py runserver 8001
```

Les migrations initiales sont déjà versionnées. `migrate` doit afficher `[X]` devant celles des deux applications dans `showmigrations`. Après une modification des modèles, utiliser `manage.py makemigrations AccountApp AppointmentApp`, puis `manage.py migrate`.

Avec uv, les mêmes commandes sont disponibles sous la forme `uv run python manage.py check`, `uv run python manage.py migrate`, etc. `pyproject.toml` décrit la dépendance Django.

## Modèles de l’atelier

| Modèle | Champs et relations |
| --- | --- |
| `User` | Hérite de `AbstractUser` sans ajouter de champ |
| `Specialty` | Nom de spécialité |
| `Doctor(User)` | Inscription unique de 6 caractères, téléphone de 8 chiffres, relation many-to-many avec les spécialités |
| `Patient(User)` | CIN unique de 8 chiffres, téléphone de 8 chiffres, date de naissance strictement passée |
| `Appointment` | Médecin, patient, motif, date et heure, durée par défaut de 30 minutes, statut, ordonnance PDF facultative et horodatages |

Les champs `username`, `password`, `email`, `first_name` et `last_name` sont hérités. `Doctor` et `Patient` utilisent l’héritage multi-tables avec un lien `user_ptr` vers `User`. Les rendez-vous utilisent deux `ForeignKey` avec `CASCADE`. Seule la relation médecin-spécialités est un `ManyToManyField`.

## Configuration, comme en cours

Dans `monprojet/settings.py` :

```python
AUTH_USER_MODEL = "AccountApp.User"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

Les deux applications sont présentes dans `INSTALLED_APPS`. La base locale s’appelle `koussay3A12.sqlite3` ; le nom peut être adapté à la classe. La langue est le français et le fuseau est `Africa/Tunis`. Le routage passe par `monprojet/urls.py`, puis `AppointmentApp/urls.py` pour l’accueil.

Il faut déclarer le modèle utilisateur personnalisé avant la première migration d’une nouvelle base. Ce projet dispose déjà de ses migrations initiales ; ne pas le superposer à la base d’un autre projet utilisant `auth.User`.

## Règles vérifiées

- Une date de naissance égale à aujourd’hui ou future est refusée.
- Un rendez-vous doit être futur à sa création ou lorsqu’on change sa date. Son statut peut être modifié lorsqu’il est passé, si sa date reste inchangée.
- Deux rendez-vous du même médecin au même instant sont interdits, y compris au niveau de la base de données.
- Plusieurs rendez-vous entre le même médecin et le même patient sont permis.
- La CIN et le numéro d’inscription sont accessibles à la création puis en lecture seule dans l’administration.
- Les mots de passe créés dans l’administration sont hachés.
- L’ordonnance est facultative et son extension doit être `.pdf`.

`full_clean()` et les formulaires exécutent les validations ; `save()` seul ne les exécute pas. La contrainte d’unicité contrôle le même instant, pas le chevauchement des durées. La vérification PDF porte sur l’extension. Les médias sont servis directement uniquement pendant le développement, selon le mécanisme du cours ; les ordonnances réelles exigent un téléchargement avec contrôle d’accès avant un déploiement.

## Vérification pratique

Dans l’administration : créer d’abord une spécialité, puis un médecin et un patient. Créer ensuite un rendez-vous futur et essayer de saisir un second rendez-vous pour le même médecin au même instant : une erreur de validation doit apparaître.

Les tests couvrent les modèles, les mots de passe, les relations, les formats, les dates, les contraintes d’unicité et les opérations dans l’administration. Le workflow GitHub exécute aussi les vérifications et les tests sur Python 3.12.

Les environnements virtuels, bases SQLite, médias et comptes locaux sont exclus de Git. Le dépôt contient uniquement le code et les migrations. Pour un déploiement, configurer `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS` et éventuellement `DJANGO_DB_PATH`.

## Références

- Atelier fourni : `Atelier_Django_Models_Migrations.docx`.
- [Modèle utilisateur personnalisé](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/).
- [Validation des modèles](https://docs.djangoproject.com/en/5.2/ref/models/instances/#validating-objects).
