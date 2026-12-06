# Correction à copier de l'atelier Django

Ce guide suit les parties modèles, associations, validations et migrations du document d'atelier. Il utilise Windows CMD et la méthode A avec venv et pip. Exécuter chaque commande séparément avec Entrée.

## 1 Créer un nouveau projet

Dans CMD :

```bat
cd /d "%USERPROFILE%"
mkdir CabinetMedicalAtelier
cd CabinetMedicalAtelier
python -m venv env
env\Scripts\activate.bat
python -m pip install "Django>=5.2,<5.3"
django-admin startproject GestionCabinetMedical .
python manage.py startapp AccountApp
python manage.py startapp AppointmentApp
```

Attendre d'avoir copié les quatre fichiers ci-dessous avant d'effectuer les migrations. `AUTH_USER_MODEL` doit être déclaré avant la toute première migration.

Le dossier contient `manage.py`, les dossiers `AccountApp`, `AppointmentApp`, `GestionCabinetMedical` et l'environnement `env`. Le projet d'introduction `monprojet` reste dans son propre dossier.

## 2 Copier les fichiers complets

### AccountApp/models.py

Remplacer le contenu de ce fichier, puis enregistrer avec Ctrl + S.

```python
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models
from django.utils import timezone


phone_validator = RegexValidator(
    regex=r"^\d{8}$",
    message="Le téléphone doit contenir 8 chiffres.",
)


def validate_past_date(value):
    if value >= timezone.localdate():
        raise ValidationError(
            "La date de naissance doit être antérieure à aujourd'hui."
        )


class User(AbstractUser):
    pass


class Specialty(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Doctor(User):
    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)],
    )
    phone = models.CharField(max_length=8, validators=[phone_validator])
    specialties = models.ManyToManyField(Specialty)

    def __str__(self):
        return self.get_full_name() or self.username


class Patient(User):
    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^\d{8}$",
                message="La CIN doit contenir 8 chiffres.",
            )
        ],
    )
    phone = models.CharField(max_length=8, validators=[phone_validator])
    birth_date = models.DateField(validators=[validate_past_date])

    def __str__(self):
        return self.get_full_name() or self.username
```

### AppointmentApp/models.py

Remplacer le contenu de ce fichier, puis enregistrer avec Ctrl + S.

```python
from datetime import datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    doctor = models.ForeignKey("AccountApp.Doctor", on_delete=models.CASCADE)
    patient = models.ForeignKey("AccountApp.Patient", on_delete=models.CASCADE)
    reason = models.TextField()
    appointment_date = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=9,
        choices=Status.choices,
        default=Status.PENDING,
    )
    prescription = models.FileField(
        upload_to="prescriptions/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"])],
    )

    def clean(self):
        super().clean()

        # Les erreurs de format sont déjà traitées par clean_fields().
        if not isinstance(self.appointment_date, datetime):
            return

        if settings.USE_TZ and timezone.is_naive(self.appointment_date):
            self.appointment_date = timezone.make_aware(
                self.appointment_date, timezone.get_default_timezone()
            )

        date_changed = True
        if not self._state.adding:
            old_date = Appointment.objects.filter(pk=self.pk).values_list(
                "appointment_date", flat=True
            ).first()
            date_changed = old_date != self.appointment_date

        if date_changed and self.appointment_date <= timezone.now():
            raise ValidationError(
                {"appointment_date": "Le rendez-vous doit être futur."}
            )

    class Meta:
        ordering = ["appointment_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unique_doctor_appointment_date",
            )
        ]
```

### GestionCabinetMedical/settings.py

Remplacer le contenu de ce fichier, puis enregistrer avec Ctrl + S.

```python
"""
Django settings for GestionCabinetMedical project.

Generated by 'django-admin startproject' using Django 5.2.19.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/5.2/ref/settings/
"""

from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-td0tfet#$5$z_f^p@l)*u5q0%)z&xjh1kq0yq%okwqb40nl4vl'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'AccountApp',
    'AppointmentApp',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'GestionCabinetMedical.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'GestionCabinetMedical.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / '5SE1.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'fr-fr'

TIME_ZONE = 'Africa/Tunis'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = 'static/'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'AccountApp.User'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### GestionCabinetMedical/urls.py

Remplacer le contenu de ce fichier, puis enregistrer avec Ctrl + S.

```python
"""
URL configuration for GestionCabinetMedical project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

## 3 Créer et appliquer les migrations

Les commandes sont exécutées dans le dossier qui contient manage.py, avec `(env)` actif. Si le serveur tourne déjà dans ce terminal, l'arrêter avec Ctrl + C ou Ctrl + Break avant de taper les commandes.

```bat
python manage.py check
```

```bat
python manage.py makemigrations AccountApp AppointmentApp
```

```bat
python manage.py migrate
```

```bat
python manage.py showmigrations AccountApp AppointmentApp
```

Le résultat doit afficher :

```text
AccountApp
 [X] 0001_initial
AppointmentApp
 [X] 0001_initial
```

La base `5SE1.sqlite3` est créée dans le dossier de manage.py. Remplacer `5SE1` par le nom de votre classe dans settings.py avant les migrations si nécessaire. Dans l'archive complète, les migrations sont déjà fournies : `makemigrations` indiquera alors qu'aucune modification n'est détectée.

## 4 Vérifier avec le shell Django

Sur une base neuve, lancer :

```bat
python manage.py shell
```

Dans le shell Python, copier ce code :

```python
from datetime import date, timedelta
from django.core.exceptions import ValidationError
from django.utils import timezone
from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment

specialty = Specialty.objects.create(name="Cardiologie")

doctor = Doctor(
    username="doctor1",
    first_name="Ahmed",
    last_name="Ali",
    license_number="ABC123",
    phone="22123456",
)
doctor.set_password("DemoPass123!")
doctor.full_clean()
doctor.save()
doctor.specialties.add(specialty)

patient = Patient(
    username="patient1",
    first_name="Amine",
    last_name="Salah",
    national_id="01234567",
    phone="55123456",
    birth_date=date(2000, 1, 1),
)
patient.set_password("DemoPass123!")
patient.full_clean()
patient.save()

rdv = Appointment(
    doctor=doctor,
    patient=patient,
    reason="Consultation",
    appointment_date=timezone.now() + timedelta(days=1),
)
rdv.full_clean()
rdv.save()

print(rdv.status, rdv.duration_minutes)
print(list(doctor.specialties.values_list("name", flat=True)))
```

Résultat attendu :

```text
PENDING 30
['Cardiologie']
```

Ces données sont des exemples fictifs. Exécuter ce bloc de création une fois sur une base neuve ; le rejouer avec les mêmes usernames et identifiants produit des doublons.

### Refuser un rendez-vous passé

```python
invalid = Appointment(
    doctor=doctor,
    patient=patient,
    reason="Test date invalide",
    appointment_date=timezone.now(),
)

try:
    invalid.full_clean()
except ValidationError as error:
    print(error.message_dict)
```

Le dictionnaire contient la clé `appointment_date`. Ne pas enregistrer cet objet invalide.

### Refuser un doublon de créneau pour un médecin

```python
duplicate = Appointment(
    doctor=doctor,
    patient=patient,
    reason="Test doublon",
    appointment_date=rdv.appointment_date,
)

try:
    duplicate.full_clean()
except ValidationError as error:
    print(error.message_dict)
```

Ce test doit signaler la contrainte d'unicité.

### Exemples de QuerySets et de Q

```python
from django.db.models import Q

print(list(Specialty.objects.all()))
print(list(Doctor.objects.filter(specialties__name="Cardiologie")))
print(list(Patient.objects.filter(national_id__startswith="0")))
print(list(Appointment.objects.filter(
    appointment_date__gt=timezone.now(),
    status=Appointment.Status.PENDING,
).order_by("appointment_date")))
print(list(Doctor.objects.filter(
    Q(first_name__icontains="ah") | Q(last_name__icontains="ali")
)))
```

Quitter le shell :

```python
exit()
```

## 5 Relancer le serveur

Dans le terminal :

```bat
python manage.py runserver
```

L'interface native de connexion à l'administration est accessible à http://127.0.0.1:8000/admin/. Cet atelier prépare le modèle de données ; les pages métier et leur administration seront développées ensuite.

## 6 Ce que font les commandes

| Commande | Action |
| --- | --- |
| check | Vérifie la configuration Django |
| makemigrations | Génère les fichiers décrivant les changements des modèles |
| migrate | Applique les fichiers de migration à SQLite |
| showmigrations | Affiche les migrations et leur état |
| shell | Ouvre Python avec Django configuré |
| test | Lance les tests du projet |

`full_clean()` appelle les validateurs et `clean()`. `save()` seul ne les appelle pas. Les contraintes d'unicité sont aussi garanties en base de données.

Le contrôle PDF vérifie l'extension, pas le contenu. L'unicité du couple médecin et date n'empêche pas les chevauchements de rendez-vous avec des horaires de départ différents.

## 7 Fichiers à exclure de Git

Créer un fichier `.gitignore` à la racine :

```gitignore
env/
.venv/
__pycache__/
*.py[cod]
*.sqlite3
media/
.env
```

Enregistrer les versions installées :

```bat
python -m pip freeze > requirements.txt
```

Le code et les fichiers de migrations sont à conserver dans Git.
