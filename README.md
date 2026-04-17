# PlanningCare — Système de Gestion RH Hospitalière
## Architecture Phase 2

```
hopital/
├── backend/              ← Django REST API
│   ├── hopital/          ← Configuration Django
│   │   ├── settings.py
│   │   └── urls.py
│   ├── planning/         ← Application métier
│   │   ├── models.py         ← Modèles (F-01 à F-10)
│   │   ├── serializers.py    ← Sérialisation JSON
│   │   ├── views.py          ← ViewSets REST (CRUD)
│   │   ├── urls.py           ← Routage API
│   │   ├── validators.py     ← Moteur contraintes dures
│   │   ├── exceptions.py     ← Gestion erreurs 409
│   │   └── management/
│   │       └── commands/
│   │           └── seed_data.py  ← Données fictives
│   └── requirements.txt
└── frontend/
    └── index.html        ← SPA complète (HTML + CSS + JS)
```

---

## Lancement du backend

```bash
cd backend

# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Créer la base de données
python manage.py migrate --settings=hopital.settings

# 3. Peupler avec les données fictives
python manage.py seed_data --settings=hopital.settings

# 4. Lancer le serveur
python manage.py runserver --settings=hopital.settings
# → API disponible sur http://localhost:8000/api/
# → Documentation Swagger : http://localhost:8000/api/docs/
```

## Lancement du frontend

```bash
cd frontend
# Ouvrir index.html dans un navigateur
# (ou servir avec : python -m http.server 3000)
```

---

## Endpoints API

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | /api/soignants/ | Lister les soignants |
| POST | /api/soignants/ | Créer un soignant |
| GET | /api/soignants/{id}/ | Détail + certifications |
| PATCH | /api/soignants/{id}/ | Modifier |
| DELETE | /api/soignants/{id}/ | Désactiver (soft delete) |
| GET | /api/soignants/{id}/absences/ | Absences d'un soignant |
| GET | /api/soignants/{id}/affectations/ | Affectations d'un soignant |
| GET | /api/postes/ | Lister les postes |
| POST | /api/postes/ | Créer un poste |
| PATCH | /api/postes/{id}/ | Modifier un poste |
| DELETE | /api/postes/{id}/ | Supprimer un poste |
| GET | /api/affectations/ | Lister les affectations |
| POST | /api/affectations/ | **Créer une affectation (avec validation)** |
| DELETE | /api/affectations/{id}/ | Retirer une affectation |
| GET | /api/absences/ | Lister les absences |
| POST | /api/absences/ | Déclarer une absence |
| DELETE | /api/absences/{id}/ | Supprimer une absence |

### Filtres disponibles (query params)

```
GET /api/soignants/?actif=true&grade=4&search=dupont
GET /api/postes/?service=1&type_garde=3&actif=true
GET /api/affectations/?soignant=2&date_debut=2026-04-01&date_fin=2026-04-30
GET /api/absences/?soignant=4
```

---

## Contraintes dures vérifiées par le backend

À chaque `POST /api/affectations/`, le moteur `validators.py` vérifie :

| # | Contrainte | Code erreur (409) |
|---|-----------|-------------------|
| 1 | Soignant actif | `SOIGNANT_INACTIF` |
| 2 | Absence déclarée | `ABSENCE_DECLAREE` |
| 3 | Contrat actif + éligibilité nuit | `SANS_CONTRAT` / `CONTRAT_NUIT_INTERDIT` |
| 4 | Certifications requises valides | `CERTIFICATION_MANQUANTE` |
| 5 | Chevauchement horaire | `CHEVAUCHEMENT_HORAIRE` |
| 6 | Repos légal après garde de nuit | `REPOS_INSUFFISANT` |
| 7 | Quota heures hebdomadaires | `QUOTA_HEBDO_DEPASSE` |
| 8 | Contraintes impératives soignant | `CONTRAINTE_IMPERATIVE` |
| 9 | Poste déjà complet (nb_max) | `POSTE_COMPLET` |

### Format d'erreur (HTTP 409)

```json
{
  "error": true,
  "code": "CERTIFICATION_MANQUANTE",
  "message": "Julie Bernard ne possède pas la certification requise 'RCP' (ou elle est expirée à la date du 2026-05-01).",
  "details": {
    "certification": "RCP",
    "certification_libelle": "Réanimation cardio-pulmonaire"
  }
}
```

---

## Pistes de réflexion (réponses)

**Architecture REST** : URLs en noms (ressources), verbes HTTP (GET/POST/PATCH/DELETE), stateless, réponses uniformes JSON. Un `POST /affectations/` retourne 409 si contrainte violée — c'est le serveur qui décide, pas le client.

**CORS** : Django sert sur :8000, React sur :3000 → origines différentes → le navigateur bloque. `django-cors-headers` ajoute les headers `Access-Control-Allow-Origin` côté backend.

**Token JWT** : courte durée (15min) pour limiter l'exposition si volé. Le refresh token (longue durée, stocké httpOnly cookie) sert à renouveler sans ré-authentification.

**Audit log** : même base pour les petits projets (simplicité), base séparée pour conformité RGPD ou fort volume (Kafka → Elasticsearch).

# hosPiplan
