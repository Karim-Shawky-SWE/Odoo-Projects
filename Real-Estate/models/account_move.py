from odoo import fields, models

class MoveAccount(models.Model):
    _inherit = 'account.move'

    rental_id = fields.Many2one('estate.property.rental')
    rental_period_start = fields.Date(string='Start Date')
    rental_period_end = fields.Date(string='End Date')
