from odoo import fields, models, api
from odoo.exceptions import ValidationError, UserError

class EstatePropertyRescheduleWizard(models.TransientModel):
    _name = 'estate.property.reschedule.wizard'
    _description = 'Estate Property Reschedule Wizard'

    viewing_id = fields.Many2one('estate.property.viewing', string='Viewing', required=True, readonly=True, ondelete='cascade')
    viewing_date = fields.Datetime(string='Viewing Date', required=True)
    duration = fields.Integer(string='Duration (min)', required=True)

    @api.constrains('viewing_date', 'viewing_id', 'duration')
    def _check_viewing_new_date(self):
        for record in self:
            if record.viewing_date <= fields.Datetime.now():
                raise ValidationError(
                    'The new viewing date must be in the future.'
                )

            if record.viewing_date == record.viewing_id.viewing_date:
                raise ValidationError(
                    'Please select a different viewing date.'
                )

            if record.duration <= 0:
                raise ValidationError(
                    'Viewing duration must be greater than zero.'
                )

    def action_confirm(self):
        if self.viewing_id.state != 'cancelled':
            raise UserError("Only cancelled viewings can be rescheduled.")
        self.ensure_one()
        self.viewing_id.write({
            'viewing_date': self.viewing_date,
            'duration': self.duration,
            'state': 'scheduled'
        })
        return {'type' : 'ir.actions.act_window_close'}
