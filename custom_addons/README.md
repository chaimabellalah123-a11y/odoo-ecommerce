# After Sales Returns (`after_sales_returns`)

Module Odoo 19 de gestion des **retours et du service après-vente** pour la boutique en ligne du groupe G1 (ISG Sousse).
Auteur : Ben Alaya Yasmine.

## Fonctionnalités

- **Demande de retour** liée à une commande et à sa livraison, avec une ou plusieurs lignes (produit, quantité, motif, action de stock).
- **Numérotation automatique** `RET/00001`.
- **Cycle de vie** : Requested → Accepted → Received → Refunded / Exchanged → Closed, ou Requested → Refused → Closed.
- **Règles de validation** (contrôlées à l'enregistrement et à l'acceptation) :
  - la livraison d'origine doit être terminée et appartenir à la commande ;
  - délai maximum de **14 jours** après la livraison (constante `RETURN_LIMIT_DAYS` dans `models/return_request.py`) ;
  - le produit doit avoir été livré ;
  - la quantité retournée ne peut pas dépasser la quantité livrée moins les quantités déjà retournées.
- **Intégration stock** : à l'acceptation, un transfert de retour est créé automatiquement à partir de la livraison. À la réception, les lignes marquées _Scrap_ sont mises au rebut ; les autres restent en stock.
- **Intégration facturation** : à l'état Received, création d'un brouillon d'avoir (`out_refund`) avec uniquement les produits et quantités retournés, au prix, avec la remise et les taxes de la facture d'origine. Le remboursement n'est confirmé que lorsque l'avoir est comptabilisé.
- **Échange** : création d'un devis de remplacement (prix à 0, à ajuster) pour les mêmes produits.
- **Emails automatiques** au client à la création et à chaque changement d'état (modèle `mail.template`), en plus du suivi dans le chatter.
- **Portail client** : bouton « Request a return » sur chaque commande livrée, formulaire de demande, liste « Your Returns » et page de détail.
- **Vues** : kanban groupé par état, liste, formulaire, recherche, et analyse (graphique et tableau croisé des retours par motif et par produit).
- **Droits d'accès** : utilisateurs internes (lecture, écriture, création), responsables des ventes (suppression en plus), clients du portail (lecture seule de leurs propres retours, par règle d'accès).

## Dépendances

`sale`, `sale_stock`, `stock`, `account`, `portal`, `mail`.

## Installation

Le module se trouve dans `custom_addons/` et est monté dans le conteneur Odoo.

```bash
docker compose up -d
docker compose exec odoo odoo -d <nom_base> -u after_sales_returns --stop-after-init --no-http
docker compose restart odoo
```

Pour une première installation : activer le mode développeur, Applications > Mettre à jour la liste des applications, puis installer **After Sales Returns**.

Pour tester les emails en local : `docker compose --profile mail up -d`, puis configurer un serveur de messagerie sortant (hôte `mailpit`, port `1025`, sans chiffrement). Les emails sont visibles sur http://localhost:8025.

## Utilisation

1. **Côté client** : sur une commande livrée de son espace client, clic sur _Request a return_, saisie des quantités et des motifs.
2. **Côté back-office** : Ventes > After Sales Returns > Return Requests.
3. _Accept_ crée le transfert de retour (Inventaire). Valider ce transfert, puis _Receive Products_.
4. _Create Credit Note_ crée le brouillon d'avoir. Le comptabiliser dans Facturation, puis _Confirm Refund_. Ou _Exchange_ pour créer un devis de remplacement.
5. _Close_ pour clôturer.
6. Ventes > After Sales Returns > Analysis : retours par motif et par produit.

## Structure

```
after_sales_returns/
├── __manifest__.py
├── controllers/portal.py          routes du portail client
├── data/
│   ├── return_sequence.xml        séquence RET/xxxxx
│   └── mail_template.xml          email de notification
├── models/
│   ├── return_request.py          demande, états, validations, stock, avoir, échange, emails
│   └── return_request_line.py     lignes (produit, quantité, motif, action de stock)
├── security/
│   ├── ir.model.access.csv        droits par groupe
│   └── return_security.xml        règles d'accès du portail
└── views/
    ├── return_request_views.xml   kanban, liste, formulaire, recherche, analyse, menus
    └── portal_templates.xml       pages du portail client
```
