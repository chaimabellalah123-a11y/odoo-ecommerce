# Part of the G1 project (ISG Sousse). License LGPL-3.
{
    'name': 'Loyalty & Reviews - Fidélité',
    'summary': 'Niveaux de fidélité, points clients et page « Mes points »',
    'description': """
Module personnalisé 1 : loyalty_reviews (partie fidélité)
==========================================================
* Niveaux de fidélité Bronze / Argent / Or selon le montant cumulé des commandes.
* Points crédités automatiquement à la confirmation d'une commande, avec historique.
* Onglet « Fidélité » sur la fiche client et menu « Fidélité » dans Ventes.
* Page « Mes points » dans l'espace client du site.
* Champs de suivi des relances (nombre et date) sur la commande, pour le workflow n8n.
""",
    'version': '19.0.1.0.0',
    'category': 'Website/Website',
    'author': 'Groupe G1 - ISG Sousse',
    'license': 'LGPL-3',
    'depends': ['website_sale', 'sale_management', 'stock'],
    'data': [
        'security/loyalty_security.xml',
        'security/review_access.xml',
        'security/ir.model.access.csv',
        'data/loyalty_level_data.xml',
        'data/ir_cron_data.xml',
        'views/loyalty_level_views.xml',
        'views/points_history_views.xml',
        'views/res_partner_views.xml',
        'views/sale_order_views.xml',
        'views/loyalty_menus.xml',
        'views/portal_templates.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/review_views.xml',
        'views/website_review_templates.xml',
    ],
    'demo': [
        'demo/loyalty_demo.xml',
    ],
    'installable': True,
    'application': False,
}
