# Plan de déploiement – ING-06 (une page)

**Hypothèse de charge :** 500 ambulances envoyant leur position toutes les 5 s, soit environ 100 écritures/s.
Le prototype reçoit les positions et ignore celles qui arrivent en retard ; il ne garde pas d'historique.
Ce plan décrit la cible de production, non implémentée sauf mention dans le README.

## 1. Environnements
| Environnement | Infrastructure | Données | Déploiement |
|---|---|---|---|
| Développement | Docker Compose local | Fictives | Manuel |
| Staging | Kubernetes, 1 réplique API | Fictives | Automatique depuis `main` |
| Production | Kubernetes sur plusieurs zones, base managée | Réelles | Tag de version + validation manuelle |

CI/CD : tests, construction de l'image, scan de vulnérabilités, publication, déploiement. La même image passe de staging à production.
Secrets dans un gestionnaire dédié, HTTPS obligatoire, authentification des clients avant toute mise en production.

## 2. Mise à l'échelle
- API sans état : 2 répliques minimum derrière un répartiteur de charge, autoscaling (CPU à 70 %, puis requêtes/s).
- Base : pool de connexions (PgBouncer), index selon les requêtes, réplica en attente pour la bascule.
- Si la charge ou les pics l'exigent : file de messages entre les ambulances et la base, historique des positions partitionné par date.
- Valider par un test de charge (k6) à 2 fois la charge estimée.

## 3. Supervision
- Métriques (Prometheus, Grafana) : taux d'erreur, latence p95, requêtes/s, CPU, mémoire, connexions et disque de la base.
- Logs JSON centralisés (Loki). Sondes de disponibilité sur `/health`.
- Alertes initiales : erreurs 5xx > 1 % pendant 5 min, p95 > 500 ms pendant 5 min, disque > 80 %, échec de sauvegarde,
  ambulance en mission sans position depuis 30 s.

**Mode dégradé (à prévoir) :** sans réseau, l'ambulance garde ses positions et les renvoie ensuite ; l'écran de régulation
affiche l'âge de chaque position ; une procédure radio prend le relais si la plateforme est indisponible.

## 4. Sauvegardes et reprise
- Objectifs : perte de données maximale (RPO) de 5 min, reprise (RTO) en 30 min.
- Sauvegarde complète quotidienne et archivage continu des journaux WAL (restauration à un instant donné).
- Copies chiffrées sur un stockage distinct, dans une autre région ; conservation 30 jours.
- Test de restauration mensuel, avec durée mesurée. Un réplica ne remplace pas une sauvegarde.