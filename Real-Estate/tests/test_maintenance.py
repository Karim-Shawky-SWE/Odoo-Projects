
from odoo.tests.common import TransactionCase


class TestEstateMaintenance(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.property = cls.env['estate.property'].create({
            'name': 'Maintenance Test Property',
            'total_area': 180,
        })

    def test_maintenance_cost(self):

        self.env['estate.property.maintenance'].create([
            {
                'property_id': self.property.id,
                'estimated_cost': 1000,
                'actual_cost': 800,
            },
            {
                'property_id': self.property.id,
                'estimated_cost': 2000,
                'actual_cost': 1500,
            },
        ])

        self.assertEqual(
            self.property.maintenance_cost,
            2300
        )
