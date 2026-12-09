# from odoo import http


# class LoyaltyReviews(http.Controller):
#     @http.route('/loyalty_reviews/loyalty_reviews', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/loyalty_reviews/loyalty_reviews/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('loyalty_reviews.listing', {
#             'root': '/loyalty_reviews/loyalty_reviews',
#             'objects': http.request.env['loyalty_reviews.loyalty_reviews'].search([]),
#         })

#     @http.route('/loyalty_reviews/loyalty_reviews/objects/<model("loyalty_reviews.loyalty_reviews"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('loyalty_reviews.object', {
#             'object': obj
#         })

