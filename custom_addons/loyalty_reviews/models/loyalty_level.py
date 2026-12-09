# -*- coding: utf-8 -*-
from odoo import fields, models


class LoyaltyLevel(models.Model):
    _name = 'loyalty_reviews.level'
    _description = 'Niveau de fidélité'
    _order = 'threshold asc'

    name = fields.Char(string='Nom', required=True)
    threshold = fields.Float(
        string='Seuil (montant cumulé)',
        required=True,
        help="Montant cumulé des commandes payées à atteindre pour obtenir ce niveau.",
    )
    benefit = fields.Text(
        string='Avantage',
        help="Avantage associé au niveau (remise, livraison offerte, etc.).",
    )
    active = fields.Boolean(default=True)