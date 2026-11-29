from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from datetime import timedelta

class EstatePropertyRentalRenewalWizard(models.TransientModel):
    _name = 'estate.property.rental.renewal.wizard'

    rental_id = fields.Many2one('estate.property.rental', required=True, string='Rental Contract')
    new_start_date = fields.Date(required=True)
    new_end_date = fields.Date(required=True)
    new_monthly_rent = fields.Float(required=True)

    @api.constrains('rental_id')
    def _check_rental_contract_state(self):
        for record in self:
            if record.rental_id.state not in ['active', 'expired']:
                raise ValidationError('Property contract is not active or expired to be renewed.')

    @api.constrains('new_monthly_rent')
    def _check_new_monthly_rent(self):
        for record in self:
            if record.new_monthly_rent < 0:
                raise ValidationError('New monthly rent cannot be negative.')

    @api.constrains('new_start_date', 'new_end_date')
    def _check_new_start_date(self):
        for record in self:
            if record.new_start_date < record.rental_id.start_date:
                raise ValidationError('Renewal start date is before rental start date.')
            if record.new_end_date < record.rental_id.end_date:
                raise ValidationError('Renewal end date is before rental end date.')
            if record.new_end_date <= record.new_start_date:
                raise ValidationError('Renewal end date is before rental new start date.')
            if record.new_start_date != record.rental_id.end_date + timedelta(days=1):
                raise ValidationError('Renewal must start the day after the old rental ends.')

    @api.constrains('rental_id','new_end_date','new_start_date')
    def _check_other_contracts(self):
        for record in self:
            other_contracts = self.env['estate.property.rental'].search_count([
                ('id', '!=', record.rental_id.id),
                ('property_id' , '=', record.rental_id.property_id.id),
                ('start_date' ,'<=' , record.new_end_date),
                ('end_date', '>=', record.new_start_date),
                ('state', '=', 'active')
            ])
            if other_contracts:
                raise ValidationError('There are other active contracts.')


    def action_confirm_renewal(self):
        for record in self:
            if record.rental_id.is_renewed:
                raise ValidationError('Property contract is already renewed.')
            self.env['estate.property.rental'].create({
                'property_id': record.rental_id.property_id.id,
                'tenant_id': record.rental_id.tenant_id.id,
                'start_date': record.new_start_date,
                'end_date': record.new_end_date,
                'monthly_rent': record.new_monthly_rent,
                'deposit': record.rental_id.deposit,
                'state': 'active',
                'note': record.rental_id.note,
                'company_id': record.rental_id.company_id.id,
                'is_renewed': False,
                'previous_rental_id': record.rental_id.id
            })
            record.rental_id.is_renewed = True
            record.rental_id.property_id.status = 'rented'
        return {'type': 'ir.actions.act_window_close'}