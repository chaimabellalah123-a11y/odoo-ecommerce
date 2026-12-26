# loyalty_reviews : partie fidélité

Module Odoo 19 du projet « Plateforme E-Commerce Intelligente » (groupe G1, ISG Sousse).
Cette partie (Tesnim Azzem) gère le programme de fidélité. La partie avis et
recommandations est développée par Irada dans le même module.

## Fonctionnalités

- **Niveaux** : Bronze (0), Argent (500), Or (1500), selon le montant cumulé des commandes.
- **Points** : 1 point pour 10 unités de montant, crédité automatiquement à la
  confirmation d'une commande.
- **Historique** des mouvements de points (date, commande, points, motif).
- **Expiration** : une action planifiée quotidienne retire les points de plus de
  12 mois et recalcule les niveaux.
- **Espace client** : page « Mes points » (`/my/points`) avec points, niveau,
  progression et historique, et une carte sur la page `/my`.
- **Champs de relance** (pour le workflow n8n de Baha) sur `sale.order` :
  `relance_count` et `last_relance_date`.

## Modèles

| Modèle                    | Rôle                                                         |
| ------------------------- | ------------------------------------------------------------ |
| `loyalty_reviews.level`   | Niveaux de fidélité (nom, seuil, avantage)                   |
| `loyalty_reviews.history` | Historique des points                                        |
| `res.partner` (hérité)    | `loyalty_points`, `loyalty_level_id`, `loyalty_total_amount` |
| `sale.order` (hérité)     | Crédit des points, champs de relance                         |

## Installation

1. Lancer l'environnement : `docker compose up -d`
2. Installer : `docker compose exec odoo odoo -d <base> -i loyalty_reviews --stop-after-init`
3. Mettre à jour : `docker compose exec odoo odoo -d <base> -u loyalty_reviews --stop-after-init`
4. Redémarrer : `docker compose restart odoo`

## Utilisation

- Menu **Fidélité → Niveaux** (administrateur) pour gérer les niveaux.
- Onglet **Fidélité** sur la fiche client.
- Les points se créditent à la confirmation d'une commande.
- Le client consulte ses points sur `/my/points`.

## Données de démonstration

3 niveaux et 3 clients de démo (Client Démo Bronze, Argent, Or) avec leur historique.
