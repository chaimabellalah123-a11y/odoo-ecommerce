{
    'name': "After Sales Returns",

    'summary': "Manage customer product returns and after-sales requests",

    'description': """
        Module for managing customer return requests.
        It handles return validation, stock operations,
        and credit notes.
    """,

    'author': "Groupe G1 - ISG Sousse",

    'category': 'Sales',

    'license': 'LGPL-3',

    'version': '19.0.1.0.0',

    'depends': [
        'sale',
        'sale_stock',
        'stock',
        'account',
        'portal',
        'mail',
    ],

    'data': [
        'security/ir.model.access.csv',
        'security/return_security.xml',
        'data/return_sequence.xml',
        'data/mail_template.xml',
        'views/return_request_views.xml',
        'views/portal_templates.xml',
    ],

    'installable': True,
    'application': True,
}