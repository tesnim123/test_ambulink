# Test PFE ING-06 – AmbuLink

Réponse au test pratique : un fichier Docker Compose pour une API simple et une base de données, avec un plan de déploiement.
Toutes les données sont fictives.

| Demandé | Où le trouver |
|---|---|
| Docker Compose (API + base de données) | [docker-compose.yml](docker-compose.yml) |
| Plan : environnements, mise à l'échelle, supervision, sauvegardes | [DEPLOIEMENT.md](DEPLOIEMENT.md) |

## Architecture
```mermaid
flowchart LR
    A[Ambulances simulées] -->|PUT position| B[API]
    R[Régulation] -->|GET / PATCH| B
    B -->|pool de connexions| D[(PostgreSQL)]
    D --> V[Volume persistant]
```

## Lancement
Prérequis : Docker avec Compose.
```bash
cp .env.example .env
docker compose up -d --build --wait
```
Documentation interactive : http://localhost:8000/docs

| Route | Rôle |
|---|---|
| `GET /health` | État de l'API et de la base |
| `GET /ambulances` | Liste de la flotte |
| `PATCH /ambulances/{code}` | Changer le statut |
| `PUT /ambulances/{code}/position` | Recevoir une position GPS |

## Démarche
- **Cas métier :** après une coupure réseau, une ambulance peut renvoyer d'anciennes positions. Elles n'écrasent pas les plus récentes
  (`recorded_at`), et une heure située plus d'une minute dans le futur est refusée.
- **Fiabilité :** l'API attend que la base soit prête, les données sont conservées dans un volume.
- **Sécurité :** secrets hors du dépôt, requêtes paramétrées, base non exposée, conteneur API non root.

## Décisions et compromis
| Choix | Alternative écartée | Raison | À revoir quand |
|---|---|---|---|
| PostgreSQL | Base NoSQL | Données structurées, contraintes, transactions | Historique volumineux |
| Docker Compose | Kubernetes | Suffisant pour un prototype local | Haute disponibilité requise |
| Pool de connexions | Une connexion par requête | Évite le coût d'ouverture à chaque requête | Plusieurs répliques : PgBouncer |
| Écriture directe | File de messages | Moins de composants | Pics après coupure réseau |

## Vérifications
Python 3 suffit, sans dépendance. `init.sql` ne s'exécute que sur un volume vide.
```bash
python scripts/smoke_test.py     # comportement de l'API
python scripts/simulate.py       # 500 ambulances, une position toutes les 5 s, pendant 60 s
sh scripts/restore_test.sh       # sauvegarde puis restauration dans une base séparée
```
La CI GitHub Actions lance ces vérifications à chaque push.

## Résultats mesurés (en local)
Simulation de 500 ambulances (6 000 requêtes sur 60 s), sous Windows avec Docker.
Machine : [processeur, RAM, système]

| Version de l'API | Débit | Erreurs | p95 |
|---|---|---|---|
| Sans pool (plusieurs essais) | 51 à 74/s | 0 | 20 à 57 s |
| Avec pool (3 essais) | 100/s | 0 | 384 à 467 ms |

L'ancienne version, avec une connexion par requête, ne tenait pas la charge visée. Avec le pool, le seuil de 500 ms est
respecté, avec une marge limitée.

Restauration vérifiée : 500 ambulances dans la source, 500 après restauration.
Ces tests courts ne prouvent pas la tenue en production.
## Limites et suites
Pas d'authentification, d'historique des positions, de migrations ni de tests unitaires.
Les tests de charge sont courts et ne prouvent pas la tenue en production.
