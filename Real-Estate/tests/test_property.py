from odoo.tests.common import TransactionCase

class TestEstateProperty(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.property = cls.env['estate.property'].create({
            'name': 'Test Property',
            'total_area': 150,
        })

    def test_property_creation(self):
        self.assertEqual(
            self.property.name,
            'Test Property'
        )

        self.assertEqual(
            self.property.total_area,
            150
        )

    def test_property_initial_status(self):
        self.assertEqual(
            self.property.status,
            'available'
        )