# Contrat local de l’API REST

Cette extension complète l’objectif REST annoncé dans l’étude de cas. Les parties IV et V conservent leurs pages HTML et leurs routes pédagogiques.

## Accès

Préfixe : `/api/`. Authentification par session Django : se connecter dans `/api-auth/login/` ou dans `/admin/`. L’API exige un compte actif avec `is_staff=True` et les permissions Django du modèle. Les requêtes de modification exigent aussi le jeton CSRF de la session.

| Requête | Permission |
| --- | --- |
| GET / HEAD | `view_<modèle>` |
| POST | `add_appointment` |
| PUT / PATCH | `change_appointment` |
| DELETE | `delete_appointment` |

Le groupe Secrétaires de l’atelier peut consulter les quatre ressources et créer/modifier les rendez-vous ; il ne peut pas les supprimer. Un superutilisateur possède tous les droits. L’accès anonyme ou sans les droits nécessaires répond 403 avec l’authentification par session.

## Ressources

Les collections renvoient une liste JSON sans pagination ; les identifiants des ressources sont des entiers. Les quatre ressources proposent GET collection et GET détail. Les médecins, patients et spécialités sont en lecture seule dans cette API.

| Collection | Champs de réponse |
| --- | --- |
| `/api/doctors/` | `id`, `username`, `first_name`, `last_name`, `specialties` (liste de `{id, name}`) |
| `/api/patients/` | `id`, `username`, `first_name`, `last_name` |
| `/api/specialties/` | `id`, `name` |
| `/api/appointments/` | `id`, `doctor`, `patient`, `reason`, `appointment_date`, `duration_minutes`, `status`, `prescription`, `created_at`, `updated_at` |

Un détail se trouve à `/<collection>/<id>/`. Les mots de passe, e-mails, CIN et téléphones ne sont pas exposés par les ressources des comptes.

## CRUD des rendez-vous

- `POST /api/appointments/` : création, réponse 201.
- `GET /api/appointments/<id>/` : détail, réponse 200.
- `PUT /api/appointments/<id>/` : remplacement des champs modifiables, réponse 200.
- `PATCH /api/appointments/<id>/` : modification partielle, réponse 200.
- `DELETE /api/appointments/<id>/` : suppression, réponse 204 sans contenu.

Exemple de corps JSON de création (adapter les identifiants et choisir une date future) :

```json
{
  "doctor": 1,
  "patient": 6,
  "reason": "Consultation de démonstration",
  "appointment_date": "2030-01-15T10:00:00+01:00"
}
```

`doctor`, `patient`, `reason` et `appointment_date` sont requis à la création. La durée vaut 30 et le statut `PENDING` par défaut. Statuts admis : `PENDING`, `CONFIRMED`, `CANCELLED`. `id`, `created_at` et `updated_at` sont en lecture seule. `prescription` est facultatif et accepte un fichier `.pdf` via `multipart/form-data` ; sa représentation JSON est l’URL du fichier ou `null`.

Une nouvelle date doit être future. Modifier uniquement le motif, le statut ou l’ordonnance d’un rendez-vous passé est permis si sa date reste inchangée. Un médecin ne peut pas avoir deux rendez-vous au même instant. Les validateurs du modèle sont appliqués avant l’enregistrement. Un format incorrect, un choix invalide, un fichier d’extension différente ou un doublon renvoie 400 avec des erreurs par champ ou `non_field_errors`. Un identifiant absent renvoie 404. Une méthode non proposée renvoie 405 pour un compte autorisé.

## Vérification manuelle locale

Avec des données fictives et le serveur local démarré :

1. Se connecter dans `/api-auth/login/` avec un compte équipe autorisé et consulter les quatre collections.
2. Créer un rendez-vous avec le corps JSON d’exemple, en adaptant les identifiants et la date : la réponse attendue est 201.
3. Consulter puis modifier ce rendez-vous ; essayer une date passée ou un créneau déjà occupé et vérifier la réponse 400 sans modification enregistrée.
4. Sur un rendez-vous déjà passé, modifier uniquement le statut ou le motif : sa date inchangée doit rester acceptée.
5. Comparer les droits du superutilisateur et du secrétariat : ce dernier peut créer et modifier, mais une suppression doit répondre 403.
6. Se déconnecter et vérifier que la lecture des ressources répond 403. Les modifications avec une session exigent un jeton CSRF valide.

Les tests automatisés conservés dans le projet ciblent `AccountApp`. Les opérations API se vérifient avec ce parcours et le contrat ci-dessus.

Références : [permissions DRF](https://www.django-rest-framework.org/api-guide/permissions/) et [validation des serializers](https://www.django-rest-framework.org/api-guide/serializers/#validation).
