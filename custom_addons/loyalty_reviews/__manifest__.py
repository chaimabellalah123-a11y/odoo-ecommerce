# -*- coding: utf-8 -*-
{
    'name': 'Loyalty & Reviews',
    'version': '19.0.1.0.0',
    'summary': 'Programme de fidélité à niveaux, avis produits et recommandations',
    'description': """
Module personnalisé 1 du projet E-Commerce Intelligent (G1) :
- Fidélité : niveaux Bronze / Argent / Or, points, historique, page « Mes points »
- Avis produits et recommandations « Pour vous »
    """,
    'author': 'Groupe G1 - ISG Sousse',
    'category': 'Website/Website',
    'license': 'LGPL-3',
    'depends': ['website_sale', 'sale', 'stock'],
        'data': [
        'security/ir.model.access.csv',
        'data/loyalty_level_data.xml',
        'data/loyalty_cron.xml',
        'views/loyalty_views.xml',
        'views/loyalty_templates.xml',
        'views/views.xml',
        'views/templates.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
    'installable': True,
    'application': True,
}