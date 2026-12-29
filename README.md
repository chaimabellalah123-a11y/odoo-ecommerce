# Plateforme E-Commerce Intelligente (Odoo 19 + n8n)

Projet final de Gestion des Technologies de l'Information, ISG Sousse (encadrant : M. Wahbi Saied).
Groupe G1 : une boutique en ligne sur Odoo 19 Community, avec deux modules personnalisés et deux workflows n8n pilotés par IA.

## Équipe

| Membre | Rôle |
|---|---|
| Belallah Chaima (chef d'équipe) | Coordination, dépôt, intégration, démo |
| Azzem Tesnim | Module `loyalty_reviews` : fidélité |
| Ben Amor Irada | Module `loyalty_reviews` : avis et recommandations |
| Ben Alaya Yasmine | Module `after_sales_returns` : retours et SAV |
| Khedira Oussema | Workflow n8n 1 : chatbot IA d'assistance client |
| Baccouchi Baha | Workflow n8n 2 : relance des paniers abandonnés |
| Benabdelaziz Ahmed Hassen | Configuration Odoo, modélisation, tests, rapport |

## Prérequis

- Docker Desktop (lancé) et Docker Compose
- Git et GitHub Desktop
- Visual Studio Code avec un agent IA

## Lancer le projet

```bash
git clone https://github.com/<compte>/odoo-ecommerce.git
cd odoo-ecommerce
docker compose up -d
```

| Service | Adresse |
|---|---|
| Odoo 19 | http://localhost:8069 |
| n8n | http://localhost:5678 |
| Mailpit (optionnel, `docker compose --profile mail up -d`) | http://localhost:8025 |

Au premier lancement d'Odoo, créez une base de données (mot de passe maître : voir `config/odoo.conf`), puis installez les applications Website, eCommerce, Inventaire, Ventes, Facturation et CRM.

Commandes utiles :

```bash
docker compose ps                 # état des conteneurs
docker compose logs -f odoo       # journaux d'Odoo
docker compose restart odoo       # redémarrer Odoo après modification d'un module
docker compose down               # arrêter (les données sont conservées)
docker compose down -v            # arrêter ET supprimer toutes les données
```

## Structure du dépôt

```
docker-compose.yml     environnement commun
config/odoo.conf       configuration d'Odoo
custom_addons/         modules personnalisés (loyalty_reviews, after_sales_returns)
workflows/             exports JSON des workflows n8n
```

## Modules personnalisés

Créer un squelette de module :

```bash
docker compose exec odoo odoo scaffold mon_module /mnt/extra-addons
```

Installer ou mettre à jour un module, puis redémarrer Odoo :

```bash
docker compose exec odoo odoo -d <nom_base> -u mon_module --stop-after-init
docker compose restart odoo
```

Dans Odoo : activer le mode développeur, puis Applications > Mettre à jour la liste des applications.

## Workflows n8n

Exporter tous les workflows vers le dossier `workflows/` :

```bash
docker compose exec n8n n8n export:workflow --all --separate --output=/workflows/
```

Importer un workflow :

```bash
docker compose exec n8n n8n import:workflow --separate --input=/workflows/
```

Dans n8n, Odoo est joignable à l'adresse `http://odoo:8069`. Les clés API ne doivent jamais être ajoutées au dépôt.

## Organisation Git

- `main` : version stable, protégée (Pull Request obligatoire, 1 validation).
- `feature/<nom>` : une branche par fonctionnalité, créée à partir de `main`.
- Avant de créer une branche : Fetch origin puis Pull origin sur `main`.
- Les Pull Requests visent `main` et sont validées par le chef d'équipe.
- Messages de commit préfixés : `feat:`, `fix:`, `docs:`, `refactor:`.
