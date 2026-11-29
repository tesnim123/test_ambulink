# Test PFE ING-06 – API AmbuLink

API FastAPI + PostgreSQL 16, avec des données fictives. Plan de déploiement : [DEPLOIEMENT.md](DEPLOIEMENT.md).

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

## Sauvegarde et restauration (local)
```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > backup.dump
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' < backup.dump
```

## Choix
- **FastAPI** : peu de code, validation des entrées et documentation intégrées.
- **Healthchecks** : l'API démarre seulement quand la base est prête.
- **Volume** : les données survivent au redémarrage. `init.sql` ne s'exécute que sur un volume vide.
- **Sécurité** : secrets hors du dépôt, requêtes paramétrées, base non exposée, conteneur API non root.

## Limites et suites
Pas d'authentification, de pool de connexions, de migrations ni de tests automatisés.
`docker compose down -v` supprime aussi les données.
