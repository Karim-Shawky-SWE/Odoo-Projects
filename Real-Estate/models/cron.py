from odoo import models, fields, api

class EstateRentalCron(models.AbstractModel):
    _name = 'estate.cron'
    _description = 'Estate Cron Jobs'

    @api.model
    def _cron_expire_rentals(self):
        rentals = self.env['estate.property.rental'].search([
            ('state', '=', 'active'),
            ('end_date', '<', fields.Date.today()),
        ])
        rentals.property_id.write({'status' : 'available'})
        rentals.write({'state': 'expired'})