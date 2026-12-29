# loyalty_reviews : fidélité, avis et recommandations

Module personnalisé 1 du projet G1 (Odoo 19). Il regroupe :

- la **fidélité** (Tesnim) : niveaux, points et page « Mes points » ;
- les **avis et recommandations** (Irada).

## Fonctionnalités

### Fidélité

- **Niveaux** Bronze, Argent, Or (seuil sur le montant cumulé, remise, livraison offerte).
  Valeurs par défaut : 0, 500 et 1500 (devise de la société). Modifiables dans
  *Ventes > Fidélité > Niveaux de fidélité*.
- **Points** crédités automatiquement à la **confirmation d'une commande** (commande payée sur
  le site, ou confirmée dans le backend). Règle : 1 point par unité monétaire dépensée
  (paramètre système `loyalty_reviews.points_per_currency_unit`). Une commande ne crédite
  qu'une seule fois.
- **Historique** des mouvements de points (date, commande, montant, points, motif).
- **Fiche client** : onglet *Fidélité* (niveau, points, montant cumulé, historique).
- **Menu** *Ventes > Fidélité* : clients et niveaux, historique des points, niveaux.
- **Page « Mes points »** dans l'espace client (`/my/points`) : niveau, points, avantages,
  progression vers le niveau suivant, historique. Un client ne voit que ses données.
- **Action planifiée** quotidienne qui recalcule les niveaux.
- **Champs de relance** sur la commande (`lr_reminder_count`, `lr_last_reminder_date`) pour le
  workflow n8n des paniers abandonnés.

### Avis produits et recommandations

- Un client ne peut évaluer un produit que s'il l'a acheté (commande confirmée, livrée ou
  facturée), une seule fois.
- Un avis est créé « En attente » : l'administrateur le publie ou le refuse (menu Avis produits).
- La note moyenne et le nombre d'avis apparaissent sur la fiche produit du site.
- Le bloc « Pour vous » (accueil et fiche produit) propose des produits achetés avec
  l'historique du client, de la même catégorie, ou les mieux notés.

## Pour le workflow n8n (Baha)

| Modèle | Champ | Usage |
|---|---|---|
| `res.partner` | `lr_level_id` | niveau de fidélité (many2one vers `loyalty.customer.level`) |
| `res.partner` | `lr_points`, `lr_total_spent` | points et montant cumulé |
| `sale.order` | `lr_reminder_count` | nombre de relances déjà envoyées |
| `sale.order` | `lr_last_reminder_date` | date de la dernière relance |

## Installation

```
docker compose exec odoo odoo -d <base> -i loyalty_reviews --stop-after-init --db_host=db --db_user=odoo --db_password=odoo
docker compose restart odoo
```

Mise à jour : même commande avec `-u` à la place de `-i`.

## Tests

Sur une base de test neuve (pour une base où le module est déjà installé, utiliser `-u`) :

```
docker compose exec odoo odoo -d <base_de_test> -i loyalty_reviews --test-tags /loyalty_reviews --stop-after-init --db_host=db --db_user=odoo --db_password=odoo
```

## Données de démonstration

Trois clients (Bronze, Argent, Or) avec un historique de points, chargés avec les données de démo.