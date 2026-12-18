from odoo import Command, _, http
from odoo.exceptions import AccessError, MissingError, UserError, ValidationError
from odoo.http import request

from odoo.addons.portal.controllers.portal import CustomerPortal


class ReturnPortal(CustomerPortal):

    # ---------------------------------------------------------
    # HELPERS
    # ---------------------------------------------------------

    def _get_commercial_partner(self):
        return request.env.user.partner_id.commercial_partner_id

    def _get_return_deliveries(self, order):
        """Completed outgoing deliveries of the order."""
        return order.picking_ids.filtered(
            lambda picking: picking.state == 'done'
            and picking.picking_type_code == 'outgoing'
        )

    def _get_returnable_lines(self, delivery):
        """Delivered products with the quantity that can still be returned."""
        delivery = delivery.sudo()
        previous_lines = request.env['return.request.line'].sudo().search([
            ('request_id.delivery_id', '=', delivery.id),
            ('request_id.state', 'in', [
                'accepted', 'received', 'refunded', 'exchanged', 'closed',
            ]),
        ])

        result = []
        products = delivery.move_ids.filtered(
            lambda move: move.state == 'done'
        ).product_id

        for product in products:
            delivered = sum(
                move.product_uom._compute_quantity(
                    move.quantity, product.uom_id
                )
                for move in delivery.move_ids.filtered(
                    lambda move: move.state == 'done'
                    and move.product_id == product
                )
            )
            already = sum(
                previous_lines.filtered(
                    lambda line: line.product_id == product
                ).mapped('quantity')
            )
            returnable = delivered - already
            if returnable > 0:
                result.append({
                    'product': product,
                    'returnable': returnable,
                })
        return result

    def _render_return_form(self, order, delivery_id=None, error=None):
        order = order.sudo()
        deliveries = self._get_return_deliveries(order)
        delivery = deliveries.filtered(
            lambda picking: picking.id == delivery_id
        )[:1] or deliveries[:1]

        return request.render('after_sales_returns.portal_return_new', {
            'order': order,
            'deliveries': deliveries,
            'delivery': delivery,
            'returnable_lines': (
                self._get_returnable_lines(delivery) if delivery else []
            ),
            'reasons': request.env['return.request.line']._fields[
                'reason'].selection,
            'error': error,
            'page_name': 'return_new',
        })

    # ---------------------------------------------------------
    # PORTAL HOME COUNTER
    # ---------------------------------------------------------

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'return_count' in counters:
            ReturnRequest = request.env['return.request']
            values['return_count'] = (
                ReturnRequest.search_count([])
                if ReturnRequest.has_access('read') else 0
            )
        return values

    # ---------------------------------------------------------
    # ROUTES
    # ---------------------------------------------------------

    @http.route('/my/returns', type='http', auth='user', website=True)
    def portal_my_returns(self, **kw):
        returns = request.env['return.request'].sudo().search([
            ('partner_id', 'child_of', [self._get_commercial_partner().id]),
        ])
        return request.render('after_sales_returns.portal_my_returns', {
            'returns': returns,
            'page_name': 'returns',
        })

    @http.route('/my/returns/<int:return_id>', type='http', auth='user',
                website=True)
    def portal_return_detail(self, return_id, **kw):
        return_sudo = request.env['return.request'].sudo().browse(
            return_id).exists()
        if (
            not return_sudo
            or return_sudo.partner_id.commercial_partner_id
            != self._get_commercial_partner()
        ):
            return request.redirect('/my')
        return request.render('after_sales_returns.portal_return_detail', {
            'return_request': return_sudo,
            'page_name': 'returns',
        })

    @http.route('/my/returns/new/<int:order_id>', type='http', auth='user',
                website=True)
    def portal_return_new(self, order_id, delivery_id=None, **kw):
        try:
            order_sudo = self._document_check_access('sale.order', order_id)
        except (AccessError, MissingError):
            return request.redirect('/my')
        return self._render_return_form(
            order_sudo, int(delivery_id) if delivery_id else None
        )

    @http.route('/my/returns/submit', type='http', auth='user', website=True,
                methods=['POST'])
    def portal_return_submit(self, order_id=None, delivery_id=None, **post):
        try:
            order_sudo = self._document_check_access(
                'sale.order', int(order_id)
            )
        except (AccessError, MissingError, TypeError, ValueError):
            return request.redirect('/my')

        delivery_id = int(delivery_id) if delivery_id else None
        valid_reasons = dict(
            request.env['return.request.line']._fields['reason'].selection
        )

        lines = []
        try:
            for key, value in post.items():
                if not key.startswith('qty_'):
                    continue
                quantity = float(value or 0)
                if quantity <= 0:
                    continue
                product_id = int(key[4:])
                reason = post.get('reason_%s' % product_id, 'other')
                if reason not in valid_reasons:
                    reason = 'other'
                lines.append(Command.create({
                    'product_id': product_id,
                    'quantity': quantity,
                    'reason': reason,
                }))
        except ValueError:
            return self._render_return_form(
                order_sudo, delivery_id,
                error=_('Please enter valid quantities.'),
            )

        if not lines:
            return self._render_return_form(
                order_sudo, delivery_id,
                error=_('Please enter a quantity for at least one product.'),
            )

        try:
            with request.env.cr.savepoint():
                return_request = request.env['return.request'].sudo().create({
                    'sale_order_id': order_sudo.id,
                    'delivery_id': delivery_id,
                    'line_ids': lines,
                })
        except (ValidationError, UserError) as error:
            return self._render_return_form(
                order_sudo, delivery_id, error=error.args[0],
            )

        return request.redirect('/my/returns/%s' % return_request.id)