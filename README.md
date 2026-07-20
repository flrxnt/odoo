# Gestion Parc Automobile – Module Odoo 16

> **Examen Final – ERP Odoo | Master 2 Génie Logiciel**

Module Odoo complet pour la gestion centralisée d'un parc automobile.

---

## Fonctionnalités

| N° | Fonctionnalité | Modèle |
|----|----------------|--------|
| 1 | Gestion des véhicules avec historique complet | `parc.vehicule` |
| 2 | Gestion des chauffeurs et informations administratives | `parc.chauffeur` |
| 3 | Gestion des affectations véhicules/chauffeurs/services | `parc.affectation` |
| 4 | Gestion des entretiens préventifs et curatifs | `parc.entretien` |
| 5 | Gestion des fournisseurs et garages partenaires | `parc.fournisseur` |
| 6 | Gestion des consommations de carburant | `parc.consommation` |
| 7 | Gestion des assurances et échéances | `parc.assurance` |
| 8 | Gestion des visites techniques et renouvellements | `parc.visite.technique` |
| 9 | Gestion des sinistres et incidents | `parc.sinistre` |
| 10 | Suivi des coûts d'exploitation par véhicule | `parc.cout.exploitation` |
| 11 | Tableaux de bord et indicateurs de performance | Dashboard Kanban/Graph/Pivot |
| 12 | Notifications automatiques des échéances | `ir.cron` |
| 13 | Rapports PDF et exports de données | QWeb Reports |

---

## Architecture Technique

```
gestion_parc_automobile/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── vehicle_category.py    # parc.categorie.vehicule
│   ├── direction.py           # parc.direction
│   ├── supplier.py            # parc.fournisseur
│   ├── vehicle.py             # parc.vehicule
│   ├── driver.py              # parc.chauffeur
│   ├── assignment.py          # parc.affectation
│   ├── maintenance.py         # parc.entretien + parc.entretien.piece
│   ├── fuel_consumption.py    # parc.consommation
│   ├── insurance.py           # parc.assurance
│   ├── technical_visit.py     # parc.visite.technique
│   ├── accident.py            # parc.sinistre
│   └── exploitation_cost.py   # parc.cout.exploitation
├── views/                     # 14 fichiers de vues XML
├── security/                  # Groupes + règles d'accès
├── data/                      # Séquences + données démo + crons
├── reports/                   # 4 rapports QWeb PDF
├── wizards/                   # Assistant de rapports
└── static/src/css/            # Styles personnalisés
```

---

## Groupes d'Utilisateurs

| Groupe | Droits |
|--------|--------|
| **Utilisateur Parc** | Lecture générale, création consommations/affectations |
| **Responsable Parc** | Création et modification de tous les enregistrements |
| **Administrateur Parc** | Accès complet, configuration, suppression |

---

## Installation avec Docker

### Prérequis
- Docker Engine ≥ 24.0
- Docker Compose ≥ 2.0

### Démarrage rapide

```bash
# 1. Cloner / copier le projet
cd odoo-devoir

# 2. Construire et démarrer les conteneurs
docker compose up -d --build

# 3. Attendre ~30 secondes que Odoo démarre
# puis ouvrir : http://localhost:8069

# 4. Créer la base de données
#    - Accéder à http://localhost:8069/web/database/manager
#    - Base de données : parc_automobile
#    - Email admin     : admin@parc.dz
#    - Mot de passe    : Admin@2024
#    - Cocher "Charger les données de démonstration"

# 5. Installer le module
#    - Menu Applications → Rechercher "Parc Automobile"
#    - Cliquer "Installer"
```

### Avec pgAdmin (optionnel)

```bash
docker compose --profile tools up -d
# Accès pgAdmin : http://localhost:5050
# Email  : admin@parc.dz
# MDP    : admin123
```

### Arrêt

```bash
docker compose down          # arrêt sans supprimer les données
docker compose down -v       # arrêt + suppression des volumes
```

---

## Vues disponibles par modèle

| Modèle | List | Form | Kanban | Calendar | Graph | Pivot |
|--------|------|------|--------|----------|-------|-------|
| Véhicule | ✅ | ✅ | ✅ | — | ✅ | ✅ |
| Chauffeur | ✅ | ✅ | ✅ | — | ✅ | — |
| Affectation | ✅ | ✅ | ✅ | ✅ | — | — |
| Entretien | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Consommation | ✅ | ✅ | — | — | ✅ | ✅ |
| Assurance | ✅ | ✅ | ✅ | — | ✅ | — |
| Visite Technique | ✅ | ✅ | — | ✅ | — | — |
| Sinistre | ✅ | ✅ | ✅ | — | ✅ | — |
| Coûts Exploitation | ✅ | ✅ | — | — | ✅ | ✅ |
| Fournisseur | ✅ | ✅ | ✅ | — | — | — |

---

## Rapports PDF

1. **Fiche d'Identité Véhicule** – identification, acquisition, coûts, assurance active
2. **Rapport d'Entretien** – travaux effectués, pièces, récapitulatif coûts
3. **Attestation d'Assurance** – police, période, garanties, contact agent
4. **Rapport Coûts d'Exploitation** – tableau mensuel multi-véhicules

---

## Actions Automatisées (Crons)

| Cron | Fréquence | Action |
|------|-----------|--------|
| Mise à jour état assurances | Quotidien | Recalcule les états expirés |
| Mise à jour état visites techniques | Quotidien | Marque les visites en retard |
| Notifications assurances | Hebdomadaire | Alerte 30j avant expiration |
| Notifications permis chauffeurs | Hebdomadaire | Alerte 30j avant expiration |
| Notifications visites techniques | Hebdomadaire | Alerte 30j avant échéance |

---

## Données de Démonstration

Le module inclut un jeu de données Algérien réaliste :
- 4 véhicules (Renault Symbol, Toyota Hilux, Peugeot 308, Ford Transit)
- 3 chauffeurs
- 2 affectations actives
- 3 entretiens (différents états)
- 3 consommations carburant
- 3 assurances (Naftal, Alliance Assurances)
- 2 visites techniques
- 1 sinistre avec indemnisation

---

*Module développé dans le cadre de l'Examen Final ERP Odoo – M2 Génie Logiciel*
