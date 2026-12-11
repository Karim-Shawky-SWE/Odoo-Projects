from odoo import models, fields, api
from datetime import timedelta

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

    @api.model
    def _cron_expire_rentals(self):
        today = fields.Date.today()

        rentals = self.env['estate.property.rental'].search([
            ('state', '=', 'active'),
            ('end_date', '<', today),
        ])

        for rental in rentals:
            rental.write({'state': 'expired'})

            if rental.property_id:
                rental.property_id.write({
                    'status': 'available'
                })

    @api.model
    def _cron_send_expiration_reminders(self):
        today = fields.Date.today()
        reminder_date = today + timedelta(days=7)

        rentals = self.env['estate.property.rental'].search([
            ('state', '=', 'active'),
            ('end_date', '>=', today),
            ('end_date', '<=', reminder_date),
            ('reminder_sent', '=', False),
        ])

        template = self.env.ref(
            'estate_management.mail_template_rental_expiration',
            raise_if_not_found=False
        )

        if not template:
            return

        for rental in rentals:
            template.send_mail(
                rental.id,
                force_send=True
            )

            rental.reminder_sent = True

            rental.activity_schedule(
                'mail.mail_activity_data_todo',
                summary=_('Rental Expiration Follow-up'),
                note=_(
                    'Contact the tenant regarding the upcoming '
                    'rental expiration.'
                ),
                date_deadline=rental.end_date
            )
