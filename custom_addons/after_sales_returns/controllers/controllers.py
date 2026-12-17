# from odoo import http


# class AfterSalesReturns(http.Controller):
#     @http.route('/after_sales_returns/after_sales_returns', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/after_sales_returns/after_sales_returns/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('after_sales_returns.listing', {
#             'root': '/after_sales_returns/after_sales_returns',
#             'objects': http.request.env['after_sales_returns.after_sales_returns'].search([]),
#         })

#     @http.route('/after_sales_returns/after_sales_returns/objects/<model("after_sales_returns.after_sales_returns"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('after_sales_returns.object', {
#             'object': obj
#         })

