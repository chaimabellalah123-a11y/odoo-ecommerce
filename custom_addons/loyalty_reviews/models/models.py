# from odoo import models, fields, api


# class loyalty_reviews(models.Model):
#     _name = 'loyalty_reviews.loyalty_reviews'
#     _description = 'loyalty_reviews.loyalty_reviews'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

