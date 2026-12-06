from odoo import fields, models, api
from odoo.exceptions import ValidationError


class EstatePropertyStatusWizard(models.TransientModel):
    _name = 'estate.property.status.wizard'


    property_id = fields.Many2one('estate.property', required=True)
    current_status = fields.Selection([('available', 'Available'),
        ('reserved', 'Reserved'),
        ('sold', 'Sold'),
        ('rented', 'Rented')], related='property_id.status', readonly=True)
    new_status = fields.Selection([
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('sold', 'Sold'),
        ('rented', 'Rented')
    ], required=True)
    reason = fields.Text('Change Reason', required=True)

    def action_confirm(self):
        self.ensure_one()

        if self.current_status == self.new_status:
            raise ValidationError('The new status is the same as the current status.')

        if not self.reason or not self.reason.strip():
            raise ValidationError('A reason is required.')

        if not self.property_id:
            raise ValidationError('No property attached to the request.')

        self.property_id.status = self.new_status

        self.property_id.message_post(
            body=f"Property status changed to {self.new_status}. Reason: {self.reason}"
        )

        return {'type': 'ir.actions.act_window_close'}
