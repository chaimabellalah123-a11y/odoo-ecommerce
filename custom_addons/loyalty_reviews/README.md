# Loyalty & Reviews

## Avis produits et recommandations

- Un client ne peut évaluer un produit que s'il l'a acheté (commande confirmée, livrée ou facturée), une seule fois.
- Un avis est créé « En attente » : l'administrateur le publie ou le refuse (menu Avis produits).
- La note moyenne et le nombre d'avis apparaissent sur la fiche produit du site.
- Le bloc « Pour vous » (accueil et fiche produit) propose des produits achetés avec l'historique du client, de la même catégorie, ou les mieux notés.
- Tests : `odoo -d <base> -u loyalty_reviews --test-tags /loyalty_reviews --stop-after-init`