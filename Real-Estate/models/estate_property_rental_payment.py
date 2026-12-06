from odoo import api, fields, models


class EstatePropertyRentalPayment(models.Model):
    _name = 'estate.property.rental.payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Name', default='New', readonly=True)
    rental_id = fields.Many2one('estate.property.rental', required=True)
    currency_id = fields.Many2one(
        related='rental_id.property_id.currency_id',
        readonly=True
    )
    amount = fields.Monetary(string='Amount', required=True, currency_field='currency_id')
    payment_date = fields.Date(string='Payment Date', required=True)
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque'),
    ], default='cash')
    reference = fields.Char(string='Reference')
    state = fields.Selection([
        ('registered', 'Registered'),
        ('cancelled', 'Cancelled'),
    ], default='registered', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', "New") == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('estate.property.rental.payment') or "New"
        return super().create(vals_list)
