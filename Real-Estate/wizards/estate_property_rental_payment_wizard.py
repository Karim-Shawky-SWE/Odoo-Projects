from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePaymentRentalPaymentWizard(models.TransientModel):
    _name = 'estate.payment.rental.payment.wizard'

    rental_id = fields.Many2one('estate.property.rental', required=True)
    currency_id = fields.Many2one(related="rental_id.property_id.currency_id", readonly=True)
    amount = fields.Monetary(currency_field='currency_id', required=True)
    payment_date = fields.Date(string='Payment Date', default=fields.Date.today)
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque'),
    ], default='cash')
    reference = fields.Char(string='Reference')

    @api.constrains('amount')
    def check_amount(self):
        for record in self:
            if record.amount <= 0:
                raise ValidationError('Amount cannot be negative')
    @api.constrains('payment_date')
    def check_payment_date(self):
        for record in self:
            if not record.payment_date:
                raise ValidationError('Payment date cannot be empty')
            if record.payment_date > fields.Date.today():
                raise ValidationError('Payment date cannot be in the future.')
    @api.constrains('amount', 'rental_id')
    def _check_remaining_amount(self):
        for record in self:
            if record.amount > record.rental_id.remaining_amount:
                raise ValidationError('Remaining amount cannot be less than payment amount')

    def action_confirm(self):
        self.ensure_one()
        if self.rental_id.state != 'active':
            raise ValidationError('Payments are only allowed for active rentals.')
        self.env['estate.property.rental.payment'].create({
            'rental_id': self.rental_id.id,
            'amount': self.amount,
            'currency_id': self.currency_id.id,
            'payment_date': self.payment_date,
            'payment_method': self.payment_method,
            'reference': self.reference,
        })
        self.rental_id.message_post(
            body= "A payment for this contract is paid"
        )

        return {
            'type': "ir.actions.act_window_close"
        }