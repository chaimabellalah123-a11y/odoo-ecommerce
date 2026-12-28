from odoo.tests import HttpCase, TransactionCase, tagged
from odoo.tests.common import new_test_user


@tagged('post_install', '-at_install', 'loyalty_reviews')
class TestLoyaltyPoints(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env['res.partner'].create({'name': 'Cliente Test Fidélité'})
        cls.product = cls.env['product.product'].create({
            'name': 'Produit Test Fidélité',
            'type': 'service',
            'list_price': 100.0,
        })

    def _confirmed_order(self, qty):
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [(0, 0, {
                'product_id': self.product.id,
                'product_uom_qty': qty,
                'price_unit': 100.0,
            })],
        })
        order.action_confirm()
        return order

    def test_default_levels(self):
        bronze = self.env.ref('loyalty_reviews.loyalty_level_bronze')
        silver = self.env.ref('loyalty_reviews.loyalty_level_silver')
        gold = self.env.ref('loyalty_reviews.loyalty_level_gold')
        self.assertEqual((bronze.threshold, silver.threshold, gold.threshold), (0, 500, 1500))
        self.assertEqual(self.partner.lr_level_id, bronze, "Un nouveau client est Bronze")

    def test_points_credited_on_confirmation(self):
        order = self._confirmed_order(6)
        lines = self.env['loyalty.points.history'].search([('order_id', '=', order.id)])
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines.partner_id, self.partner)
        self.assertEqual(lines.points, int(order.amount_total))
        self.assertEqual(self.partner.lr_points, int(order.amount_total))
        self.assertEqual(self.partner.lr_level_id, self.env.ref('loyalty_reviews.loyalty_level_silver'))

    def test_level_changes_with_cumulated_amount(self):
        self._confirmed_order(6)
        self.assertEqual(self.partner.lr_level_id, self.env.ref('loyalty_reviews.loyalty_level_silver'))
        self._confirmed_order(12)
        self.assertEqual(self.partner.lr_level_id, self.env.ref('loyalty_reviews.loyalty_level_gold'))

    def test_no_double_credit(self):
        order = self._confirmed_order(6)
        self.assertFalse(order._lr_credit_points())
        count = self.env['loyalty.points.history'].search_count([('order_id', '=', order.id)])
        self.assertEqual(count, 1)

    def test_threshold_change_refreshes_levels(self):
        self._confirmed_order(6)  # environ 600 de montant cumulé
        bronze = self.env.ref('loyalty_reviews.loyalty_level_bronze')
        silver = self.env.ref('loyalty_reviews.loyalty_level_silver')
        self.assertEqual(self.partner.lr_level_id, silver)
        silver.threshold = 5000  # seuil devenu inatteignable : le client redescend
        self.assertEqual(self.partner.lr_level_id, bronze)
        silver.threshold = 100  # seuil abaissé : le client remonte
        self.assertEqual(self.partner.lr_level_id, silver)

    def test_reminder_fields(self):
        order = self.env['sale.order'].create({'partner_id': self.partner.id})
        self.assertEqual(order.lr_reminder_count, 0)
        order.write({'lr_reminder_count': 1, 'lr_last_reminder_date': '2026-12-10 10:00:00'})
        self.assertEqual(order.lr_reminder_count, 1)
        self.assertFalse(order.copy().lr_reminder_count)


@tagged('post_install', '-at_install', 'loyalty_reviews')
class TestLoyaltyPortal(HttpCase):

    def test_my_points_page(self):
        portal_user = new_test_user(self.env, login='lr_portal', groups='base.group_portal')
        other = self.env['res.partner'].create({'name': 'Autre Client'})
        self.env['loyalty.points.history'].create({
            'partner_id': portal_user.partner_id.id,
            'points': 700, 'order_amount': 700, 'reason': 'MOTIF-DU-CLIENT',
        })
        self.env['loyalty.points.history'].create({
            'partner_id': other.id,
            'points': 999, 'order_amount': 999, 'reason': 'MOTIF-AUTRE-CLIENT',
        })
        self.authenticate('lr_portal', 'lr_portal')

        page = self.url_open('/my/points')
        self.assertEqual(page.status_code, 200)
        self.assertIn('Argent', page.text)
        self.assertIn('MOTIF-DU-CLIENT', page.text)
        self.assertNotIn('MOTIF-AUTRE-CLIENT', page.text, "Un client ne doit voir que son historique")

        home = self.url_open('/my')
        self.assertEqual(home.status_code, 200)
        self.assertIn('/my/points', home.text)

    def test_my_points_requires_login(self):
        self.authenticate(None, None)
        page = self.url_open('/my/points', allow_redirects=False)
        self.assertIn(page.status_code, (301, 302, 303))
