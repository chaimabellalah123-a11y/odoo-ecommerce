from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestProductReview(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = cls.env['res.partner'].create({'name': 'Acheteur Test'})
        cls.stranger = cls.env['res.partner'].create({'name': 'Inconnu Test'})
        # Produit de type service : la quantité livrée peut être fixée à la main
        cls.product = cls.env['product.template'].create({
            'name': 'Produit Avis Test',
            'type': 'service',
            'list_price': 10,
            'is_published': True,
        })
        order = cls.env['sale.order'].create({
            'partner_id': cls.buyer.id,
            'order_line': [(0, 0, {
                'product_id': cls.product.product_variant_id.id,
                'product_uom_qty': 1,
            })],
        })
        order.action_confirm()
        order.order_line.qty_delivered = 1

    def _review(self, partner, rating='5', comment='Test'):
        return self.env['product.review'].create({
            'product_tmpl_id': self.product.id,
            'partner_id': partner.id,
            'rating': rating,
            'comment': comment,
        })

    def test_review_without_purchase_is_blocked(self):
        """Un client qui n'a pas acheté le produit ne peut pas l'évaluer."""
        with self.assertRaises(ValidationError):
            self._review(self.stranger)

    def test_review_with_purchase_is_created_pending(self):
        """Un acheteur peut créer un avis, qui démarre en attente."""
        review = self._review(self.buyer)
        self.assertEqual(review.state, 'pending')

    def test_duplicate_review_is_blocked(self):
        """Un client ne peut évaluer un produit qu'une seule fois."""
        self._review(self.buyer)
        with self.assertRaises(ValidationError):
            self._review(self.buyer, rating='3')

    def test_average_counts_only_published_reviews(self):
        """La moyenne ne tient compte que des avis publiés."""
        review = self._review(self.buyer, rating='4')
        self.assertEqual(self.product.review_count, 0)
        self.assertEqual(self.product.review_avg, 0.0)
        review.action_publish()
        self.assertEqual(self.product.review_count, 1)
        self.assertEqual(self.product.review_avg, 4.0)

    def test_refused_review_is_not_counted(self):
        """Un avis refusé n'entre pas dans la moyenne."""
        review = self._review(self.buyer, rating='1')
        review.action_refuse()
        self.assertEqual(self.product.review_count, 0)

    def test_recommendations_are_published_and_limited(self):
        """Les recommandations sont publiées et limitées à 4 produits."""
        recos = self.env['product.template'].get_recommendations(
            self.buyer, limit=4)
        self.assertLessEqual(len(recos), 4)
        self.assertTrue(all(recos.mapped('is_published')))
        self.assertNotIn(self.product, recos)