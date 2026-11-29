from odoo import fields, models, api
from odoo.exceptions import ValidationError, UserError
from datetime import timedelta


class EstatePropertyViewing(models.Model):
    _name = 'estate.property.viewing'

    name = fields.Char(required=True, default='New', readonly=True)
    property_id = fields.Many2one('estate.property', required=True , string='Property')
    partner_id = fields.Many2one('res.partner', required=True)
    user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user)
    viewing_date = fields.Datetime(required=True)
    duration = fields.Integer(default=30, string='Duration (min)')
    state = fields.Selection(selection=[
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('cancelled','Cancelled')],  default='scheduled')
    notes = fields.Text(string='Notes')


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('estate.property.viewing') or 'New'
        return super().create(vals_list)

    @api.constrains('property_id', 'viewing_date', 'duration')
    def _check_viewing_date(self):
        for record in self:
            if not record.viewing_date:
                continue

            if record.duration <= 0:
                raise ValidationError("Viewing duration must be greater than zero.")

            viewing_end = record.viewing_date + timedelta(
                minutes=record.duration
            )

            other_viewings = self.search([
                ('property_id', '=', record.property_id.id),
                ('id', '!=', record.id),
                ('state', '!=', 'cancelled'),
                ('viewing_date', '<', viewing_end),
            ])

            for other in other_viewings:
                other_end = other.viewing_date + timedelta(
                    minutes=other.duration
                )

                if other_end > record.viewing_date:
                    raise ValidationError(
                        "This property already has another viewing "
                        "scheduled during this time."
                    )

    @api.constrains('user_id', 'viewing_date', 'duration')
    def _check_user_availability(self):
        for record in self:
            if not record.viewing_date:
                continue

            viewing_end = record.viewing_date + timedelta(
                minutes=record.duration
            )

            other_viewings = self.search([
                ('user_id', '=', record.user_id.id),
                ('id', '!=', record.id),
                ('state', '!=', 'cancelled'),
                ('viewing_date', '<', viewing_end),
            ])

            for view in other_viewings:
                other_viewing_end = view.viewing_date + timedelta(minutes=view.duration)
                if other_viewing_end > record.viewing_date:
                    raise ValidationError( "This salesperson already has another viewing "
                    "scheduled during this time.")

    def action_cancel_viewing(self):
        for record in self:
            if record.state != 'scheduled':
                raise UserError("Only scheduled viewings can be cancelled.")

            record.state = 'cancelled'

    def action_complete_viewing(self):
        for record in self:
            if record.state != 'scheduled':
                raise UserError("Only scheduled viewings can be completed.")

            record.state = 'completed'

    def action_reschedule_viewing(self):
        self.ensure_one()
        if self.state != 'cancelled':
            raise UserError("Only scheduled viewings can be rescheduled.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Reschedule Viewing',
            'res_model': 'estate.property.reschedule.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_viewing_id': self.id,
                'default_viewing_date': fields.Datetime.to_string(self.viewing_date),
                'default_duration': self.duration,
            },
        }