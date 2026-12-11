
from odoo.tests.common import TransactionCase
from odoo import fields


class TestEstateRentalPayment(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.property = cls.env['estate.property'].create({
            'name': 'Payment Test Property',
            'total_area': 150,
        })

        cls.rental = cls.env['estate.property.rental'].create({
            'name': 'Payment Test Rental',
            'property_id': cls.property.id,
            'start_date': fields.Date.today(),
            'end_date': fields.Date.add(
                fields.Date.today(),
                days=30
            ),
            'monthly_rent': 10000,
        })

    def test_payment_creation(self):

        payments = self.env[
            'estate.property.rental.payment'
        ].create([
            {
                'rental_id': self.rental.id,
                'amount': 5000,
                'payment_date': fields.Date.today(),
                'method': 'cash',
            },
            {
                'rental_id': self.rental.id,
                'amount': 5000,
                'payment_date': fields.Date.today(),
                'method': 'bank_transfer',
            },
        ])

        self.assertEqual(len(payments), 2)

        self.assertNotEqual(
            payments[0].name,
            payments[1].name
        )

        self.assertNotEqual(
            payments[0].name,
            'New'
        )
