from odoo.tests.common import TransactionCase
from odoo import fields
from odoo.exceptions import ValidationError

class TestEstateRental(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.property = cls.env['estate.property'].create({
            'name': 'Rental Test Property',
            'total_area': 200,
        })

        cls.rental = cls.env['estate.property.rental'].create({
            'name': 'Test Rental',
            'property_id': cls.property.id,
            'start_date': fields.Date.today(),
            'end_date': fields.Date.add(
                fields.Date.today(),
                days=30
            ),
            'monthly_rent': 10000,
        })

    def test_rental_activation(self):
        self.rental.action_activate()

        self.assertEqual(
            self.rental.state,
            'active'
        )

        self.assertEqual(
            self.property.status,
            'rented'
        )

    def test_rental_cancellation(self):
        self.rental.action_activate()
        self.rental.action_cancel()

        self.assertEqual(
            self.rental.state,
            'cancelled'
        )

        self.assertEqual(
            self.property.status,
            'available'
        )

    def test_invalid_rental_dates(self):
        with self.assertRaises(ValidationError):
            self.env['estate.property.rental'].create({
                'name': 'Invalid Rental',
                'property_id': self.property.id,
                'start_date': '2026-12-20',
                'end_date': '2026-12-10',
                'monthly_rent': 10000,
            })