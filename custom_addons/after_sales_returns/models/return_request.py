from datetime import timedelta


from odoo import Command, api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare


# A CONFIRMER AVEC LE GROUPE :
# Le délai de 14 jours est provisoire.
RETURN_LIMIT_DAYS = 14


class ReturnRequest(models.Model):
    _name = 'return.request'
    _description = 'After Sales Return Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'request_date desc, id desc'

    # ---------------------------------------------------------
    # FIELDS
    # ---------------------------------------------------------

    name = fields.Char(
        string='Return Reference',
        required=True,
        copy=False,
        readonly=True,
        default='New'
    )

    sale_order_id = fields.Many2one(
        'sale.order',
        string='Sales Order',
        required=True,
        tracking=True
    )

    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        related='sale_order_id.partner_id',
        store=True,
        readonly=True
    )

    request_date = fields.Date(
        string='Request Date',
        default=fields.Date.context_today,
        required=True
    )

    state = fields.Selection([
        ('requested', 'Requested'),
        ('accepted', 'Accepted'),
        ('refused', 'Refused'),
        ('received', 'Received'),
        ('refunded', 'Refunded'),
        ('exchanged', 'Exchanged'),
        ('closed', 'Closed'),
    ], string='Status',
       default='requested',
       required=True,
       tracking=True)

    line_ids = fields.One2many(
        'return.request.line',
        'request_id',
        string='Returned Products'
    )

    delivery_id = fields.Many2one(
        'stock.picking',
        string='Delivery',
        domain="[('sale_id', '=', sale_order_id), ('state', '=', 'done')]"
    )

    return_picking_id = fields.Many2one(
        'stock.picking',
        string='Return Transfer',
        readonly=True,
        copy=False
    )

    credit_note_id = fields.Many2one(
        'account.move',
        string='Credit Note',
        readonly=True,
        copy=False
    )

    exchange_order_id = fields.Many2one(
        'sale.order',
        string='Replacement Order',
        readonly=True,
        copy=False
    )

    notes = fields.Text(string='Internal Notes')

    # ---------------------------------------------------------
    # CONSTRAINTS AND ONCHANGE
    # ---------------------------------------------------------

    @api.constrains('delivery_id', 'line_ids')
    def _constrain_return_validity(self):
        """Block invalid returns as soon as they are saved."""
        for record in self:
            if (
                record.state == 'requested'
                and record.delivery_id
                and record.line_ids
            ):
                record._check_return_validity()

    @api.onchange('sale_order_id')
    def _onchange_sale_order_id(self):
        """Pre-select the delivery when the order has only one."""
        deliveries = self.sale_order_id.picking_ids.filtered(
            lambda picking: picking.state == 'done'
            and picking.picking_type_code == 'outgoing'
        )
        self.delivery_id = deliveries if len(deliveries) == 1 else False

    # ---------------------------------------------------------
    # CREATE
    # ---------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'after.sales.return'
                    ) or 'New'
                )

                records = super().create(vals_list)
                records._send_state_email()
                return records

    def write(self, vals):
        result = super().write(vals)
        if 'state' in vals:
            self._send_state_email()
        return result

    def _send_state_email(self):
        """Email the customer when a request is created or changes state."""
        template = self.env.ref(
            'after_sales_returns.mail_template_return_state',
            raise_if_not_found=False,
        )
        if not template:
            return
        for record in self:
            if record.partner_id.email:
                template.send_mail(record.id, force_send=True)

    # ---------------------------------------------------------
    # VALIDATION METHODS
    # ---------------------------------------------------------

    def _get_delivered_quantity(self, product):
        """Calculate the quantity of a product delivered to the customer."""
        self.ensure_one()

        if not self.delivery_id or self.delivery_id.state != 'done':
            return 0.0

        moves = self.delivery_id.move_ids.filtered(
            lambda move:
                move.product_id == product
                and move.state == 'done'
        )

        total = 0.0

        for move in moves:
            total += move.product_uom._compute_quantity(
                move.quantity,
                product.uom_id
            )

        return total

    def _get_already_returned_quantity(self, product):
        """Calculate quantities reserved or already returned."""
        self.ensure_one()

        previous_requests = self.search([
            ('id', '!=', self.id),
            ('delivery_id', '=', self.delivery_id.id),
            ('state', 'in', [
                'accepted',
                'received',
                'refunded',
                'exchanged',
                'closed'
            ]),
        ])

        total = 0.0

        for request in previous_requests:
            for line in request.line_ids.filtered(
                lambda line: line.product_id == product
            ):
                total += line.product_id.uom_id._compute_quantity(
                    line.quantity,
                    product.uom_id
                )

        return total

    def _check_return_validity(self):
        """Check whether the requested return is allowed."""

        self.ensure_one()

        # Check original delivery
        if not self.delivery_id:
            raise ValidationError(
                _('Please select the original delivery.')
            )

        if self.delivery_id.state != 'done':
            raise ValidationError(
                _('The original delivery must be completed.')
            )

        if self.delivery_id.sale_id != self.sale_order_id:
            raise ValidationError(
                _('The selected delivery does not belong to this order.')
            )

        # Check delivery date
        if not self.delivery_id.date_done:
            raise ValidationError(
                _('The delivery date is missing.')
            )

        delivery_date = fields.Date.to_date(
            self.delivery_id.date_done
        )

        deadline = delivery_date + timedelta(
            days=RETURN_LIMIT_DAYS
        )

        if fields.Date.context_today(self) > deadline:
            raise ValidationError(
                _('The return period of %s days has expired.')
                % RETURN_LIMIT_DAYS
            )

        # Check return lines
        if not self.line_ids:
            raise ValidationError(
                _('Please add at least one product to return.')
            )

        # Group quantities by product to handle duplicate lines
        requested_quantities = {}

        for line in self.line_ids:

            if line.quantity <= 0:
                raise ValidationError(
                    _('Return quantity must be greater than zero.')
                )

            product = line.product_id

            requested_quantities[product.id] = (
                requested_quantities.get(product.id, 0.0)
                + line.quantity
            )

        # Check delivered and remaining quantities
        for product_id, requested_qty in requested_quantities.items():

            product = self.env['product.product'].browse(product_id)

            delivered_qty = self._get_delivered_quantity(product)

            if float_compare(
                delivered_qty,
                0.0,
                precision_rounding=product.uom_id.rounding
            ) <= 0:
                raise ValidationError(
                    _('The product %s was not delivered.')
                    % product.display_name
                )

            already_returned_qty = (
                self._get_already_returned_quantity(product)
            )

            remaining_qty = delivered_qty - already_returned_qty

            if float_compare(
                requested_qty,
                remaining_qty,
                precision_rounding=product.uom_id.rounding
            ) > 0:
                raise ValidationError(
                    _(
                        'You cannot return %(qty)s units of %(product)s. '
                        'Only %(remaining)s units remain returnable.'
                    ) % {
                        'qty': requested_qty,
                        'product': product.display_name,
                        'remaining': max(remaining_qty, 0.0),
                    }
                )

    # ---------------------------------------------------------
    # STOCK INTEGRATION
    # ---------------------------------------------------------

    def _create_return_picking(self):
        """Create the return transfer from the original delivery."""
        self.ensure_one()

        wizard = self.env['stock.return.picking'].with_context(
            active_id=self.delivery_id.id,
            active_ids=self.delivery_id.ids,
            active_model='stock.picking',
        ).create({'picking_id': self.delivery_id.id})

        # Total quantity to return, per product
        remaining = {}
        for line in self.line_ids:
            remaining[line.product_id.id] = (
                remaining.get(line.product_id.id, 0.0) + line.quantity
            )

        # In Odoo 19 the wizard lines start at 0: fill them ourselves
        for return_line in wizard.product_return_moves:
            wanted = remaining.get(return_line.product_id.id, 0.0)
            qty = min(wanted, return_line.move_quantity)
            return_line.quantity = qty
            if qty:
                remaining[return_line.product_id.id] -= qty

        action = wizard.action_create_returns()
        self.return_picking_id = action['res_id']
        self.message_post(
            body=_('Return transfer %s created.')
            % self.return_picking_id.display_name
        )

    def _scrap_damaged_products(self):
        """Scrap the lines marked 'Scrap' once the products are received."""
        self.ensure_one()

        for line in self.line_ids.filtered(
            lambda l: l.stock_action == 'scrap'
        ):
            scrap = self.env['stock.scrap'].create({
                'product_id': line.product_id.id,
                'scrap_qty': line.quantity,
                'picking_id': self.return_picking_id.id,
                'origin': self.name,
            })
            scrap.action_validate()

            if scrap.state != 'done':
                raise UserError(
                    _('The scrap of %s could not be completed.')
                    % line.product_id.display_name
                )

    # ---------------------------------------------------------
    # ACCEPT / REFUSE
    # ---------------------------------------------------------

    def action_accept(self):

        for record in self:

            if record.state != 'requested':
                raise UserError(
                    _('Only requested returns can be accepted.')
                )

            record._check_return_validity()

            record._create_return_picking()

            record.state = 'accepted'

    def action_refuse(self):

        for record in self:

            if record.state != 'requested':
                raise UserError(
                    _('Only requested returns can be refused.')
                )

            record.state = 'refused'

    # ---------------------------------------------------------
    # RECEIVE
    # ---------------------------------------------------------

    def action_receive(self):

        for record in self:

            if record.state != 'accepted':
                raise UserError(
                    _('Only accepted returns can be received.')
                )

            if not record.return_picking_id:
                raise UserError(
                    _(
                        'The return stock transfer has not been created yet. '
                        'Stock integration must be implemented first.'
                    )
                )

            if record.return_picking_id.state != 'done':
                raise UserError(
                    _(
                        'Validate the return stock transfer before '
                        'marking the products as received.'
                    )
                )

            record._scrap_damaged_products()

            record.state = 'received'

    # ---------------------------------------------------------
    # REFUND
    # ---------------------------------------------------------

    def action_create_credit_note(self):

         for record in self:

            if record.state != 'received':
                raise UserError(
                    _('Receive the products before creating a credit note.')
                )

            if record.credit_note_id:
                raise UserError(
                    _('A credit note already exists for this return.')
                )

            invoices = record.sale_order_id.invoice_ids.filtered(
                lambda move: move.move_type == 'out_invoice'
                and move.state == 'posted'
            )

            if not invoices:
                raise UserError(
                    _('No posted invoice was found for this order.')
                )

            invoice_lines = invoices.invoice_line_ids.filtered(
                lambda inv_line: inv_line.display_type == 'product'
            )

            lines_vals = []

            for line in record.line_ids:

                invoice_line = invoice_lines.filtered(
                    lambda inv_line: inv_line.product_id == line.product_id
                )[:1]

                if not invoice_line:
                    raise UserError(
                        _('The product %s is not on any posted invoice.')
                        % line.product_id.display_name
                    )

                lines_vals.append(Command.create({
                    'product_id': line.product_id.id,
                    'quantity': line.quantity,
                    'price_unit': invoice_line.price_unit,
                    'discount': invoice_line.discount,
                    'tax_ids': [Command.set(invoice_line.tax_ids.ids)],
                    'sale_line_ids': [
                        Command.set(invoice_line.sale_line_ids.ids)
                    ],
                }))

            original_invoice = invoices[:1]

            credit_note = self.env['account.move'].create({
                'move_type': 'out_refund',
                'partner_id': record.partner_id.id,
                'currency_id': original_invoice.currency_id.id,
                'invoice_origin': record.name,
                'ref': _('Return %s') % record.name,
                'reversed_entry_id': original_invoice.id,
                'invoice_line_ids': lines_vals,
            })

            record.credit_note_id = credit_note

            record.message_post(
                body=_(
                    'Draft credit note %s created. Post it, then '
                    'confirm the refund.'
                ) % credit_note.display_name
            )
    
    
    
    
    
    def action_refund(self):

        for record in self:

            if record.state != 'received':
                raise UserError(
                    _('Receive the products before creating a refund.')
                )

            if not record.credit_note_id:
                raise UserError(
                    _(
                        'The credit note has not been created yet. '
                        'Accounting integration must be implemented first.'
                    )
                )

            if record.credit_note_id.state != 'posted':
                raise UserError(
                    _('The credit note must be posted first.')
                )

            record.state = 'refunded'

    # ---------------------------------------------------------
    # EXCHANGE
    # ---------------------------------------------------------

    def action_exchange(self):

         for record in self:

            if record.state != 'received':
                raise UserError(
                    _('Receive the products before exchanging them.')
                )

            if record.credit_note_id:
                raise UserError(
                    _('A credit note already exists for this return, '
                      'so it cannot be exchanged.')
                )

            if record.exchange_order_id:
                raise UserError(
                    _('A replacement order already exists for this return.')
                )

            order_lines = [
                Command.create({
                    'product_id': line.product_id.id,
                    'product_uom_qty': line.quantity,
                    'price_unit': 0.0,
                })
                for line in record.line_ids
            ]

            replacement = self.env['sale.order'].create({
                'partner_id': record.partner_id.id,
                'origin': record.name,
                'order_line': order_lines,
            })

            record.exchange_order_id = replacement

            record.message_post(
                body=_(
                    'Replacement quotation %s created (price set to 0, '
                    'adjust it if needed).'
                ) % replacement.display_name
            )

            record.state = 'exchanged'

    # ---------------------------------------------------------
    # CLOSE
    # ---------------------------------------------------------

    def action_close(self):

        for record in self:

            if record.state not in (
                'refunded',
                'exchanged',
                'refused'
            ):
                raise UserError(
                    _(
                        'Only refunded, exchanged or refused returns '
                        'can be closed.'
                    )
                )

            record.state = 'closed'