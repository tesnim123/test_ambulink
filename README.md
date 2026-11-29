# Test PFE ING-06 – API AmbuLink

API FastAPI + PostgreSQL 16, avec des données fictives. Plan de déploiement : [DEPLOIEMENT.md](DEPLOIEMENT.md).

## Architecture du prototype
```mermaid
flowchart LR
    A[Ambulances simulées] -->|PUT position| B[API FastAPI]
    R[Régulation] -->|GET / PATCH| B
    B --> D[(PostgreSQL)]
    D --> V[Volume persistant]
```

## Le problème métier traité
Une ambulance qui perd le réseau peut renvoyer d'anciennes positions. L'API ne les applique que si leur heure de mesure
(`recorded_at`) est plus récente, et refuse une heure située plus d'une minute dans le futur.

## Lancement
```bash
cp .env.example .env
docker compose up -d --build --wait
```
Documentation interactive : http://localhost:8000/docs

## Essais
```bash
curl http://localhost:8000/health
curl http://localhost:8000/ambulances
curl -X PATCH http://localhost:8000/ambulances/AMB-001 \
  -H "Content-Type: application/json" -d '{"status":"en_mission"}'
```

## Vérifications (Python 3 sur la machine, sans dépendance)
```bash
python scripts/smoke_test.py     # comportement de l'API
python scripts/simulate.py       # 500 ambulances, une position toutes les 5 s, pendant 60 s
sh scripts/restore_test.sh       # sauvegarde puis restauration dans une base séparée
```
La CI GitHub Actions rejoue ces vérifications à chaque push.

## Sauvegarde et restauration (local)
```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > backup.dump
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' < backup.dump
```

## Décisions et compromis
| Choix | Alternative écartée | Raison | À revoir quand |
|---|---|---|---|
| FastAPI | Spring Boot | Peu de code, validation et documentation intégrées | Selon la stack de l'équipe |
| PostgreSQL | Base NoSQL | Données structurées, contraintes, transactions | Historique volumineux : partitionnement |
| Docker Compose | Kubernetes | Suffisant pour un prototype local | Haute disponibilité requise |
| Une connexion par requête | Pool | Code plus simple | Latence ou nombre de connexions en hausse |
| Écriture directe | File de messages | Moins de composants | Pics après coupure réseau |

Aussi : healthchecks avant démarrage, volume persistant, secrets hors du dépôt, requêtes paramétrées, base non exposée,
conteneur API non root. `init.sql` ne s'exécute que sur un volume vide.
## Résultats mesurés (en local)
Machine : [processeur, RAM, système]
Ce test court ne prouve pas la tenue en production.6000 requêtes en 93.6 s (64/s)
erreurs : 0 | p95 : 32232 ms | max : 33854 ms
## Limites et suites
Pas d'authentification, de pool de connexions, de migrations ni de tests automatisés.
`docker compose down -v` supprime aussi les données.
