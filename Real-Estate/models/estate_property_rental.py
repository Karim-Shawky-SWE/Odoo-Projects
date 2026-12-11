from dateutil.relativedelta import relativedelta
from datetime import timedelta
from odoo import api, fields, models
from odoo.exceptions import ValidationError, UserError

class EstatePropertyRental(models.Model):
    _name = 'estate.property.rental'
    _description = 'Estate Property Rental'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(required=True, default='New', readonly=True)
    property_id = fields.Many2one('estate.property', required=True, string='Property', ondelete='cascade')
    tenant_id = fields.Many2one('res.partner', string='Partner', required=True)
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    currency_id = fields.Many2one('res.currency', related='property_id.currency_id', readonly=True)
    deposit = fields.Monetary(
        string='Deposit',
        groups='estate_management.group_estate_manager,estate_management.group_estate_accountant',
        currency_field="currency_id"
    )
    state = fields.Selection([
        ('draft','Draft'),
        ('active','Active'),
        ('expired','Expired'),
        ('cancelled','Cancelled'),
    ], string='draft', default='draft', index=True)
    note = fields.Text(string='Note')
    company_id = fields.Many2one('res.company', string='Company')

    is_renewed = fields.Boolean(string='Is Renewed', readonly=True)

    previous_rental_id = fields.Many2one('estate.property.rental', string='Previous Rental', default="None")

    invoice_ids = fields.One2many(
        'account.move',
        'rental_id',
        string='Invoices'
    )
    invoice_count = fields.Integer(string='Invoice Count', compute='_compute_invoice_count')
    rent_product_id = fields.Many2one('product.product', string='Products')

    payment_ids = fields.One2many('estate.property.rental.payment',inverse_name= 'rental_id')
    payment_count = fields.Integer(string='Payment Count', compute='_compute_payment_count')
    total_paid = fields.Monetary(string='Total', compute='_compute_total_payment')
    remaining_amount = fields.Monetary(string='Remaining', compute='_compute_remaining_amount')

    reminder_sent = fields.Boolean(string='Expiration Reminder Sent',default=False,copy=False)

    @api.depends('payment_ids.amount', 'payment_ids.state')
    def _compute_payment_count(self):
        for record in self:
            record.payment_count = len(record.payment_ids)

    @api.depends('payment_ids.amount', 'payment_ids.state')
    def _compute_total_payment(self):
        for record in self:
            total=0
            for payment in record.payment_ids:
                total += payment.amount
            record.total_paid = total

    @api.depends('total_paid','remaining_amount')
    def _compute_remaining_amount(self):
        for record in self:
            diff = relativedelta(record.end_date, record.start_date)
            duration_in_month = diff.years * 12 + diff.months
            total_rent = duration_in_month * record.monthly_rent
            record.remaining_amount = total_rent - record.total_paid

    @api.depends('invoice_ids')
    def _compute_invoice_count(self):
        for record in self:
            record.invoice_count = len(record.invoice_ids)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
           if vals.get('name', 'New') == 'New':
               vals['name'] = self.env['ir.sequence'].next_by_code('estate.property.rental') or 'New'
        return super().create(vals_list)

    @api.constrains('end_date')
    def _check_end_date(self):
        for record in self:
            if record.end_date and record.end_date < record.start_date:
                raise ValidationError('End date must be after start date')

    @api.constrains('monthly_rent')
    def _check_price(self):
        for record in self:
            if record.monthly_rent <= 0:
                raise ValidationError('Monthly rent must be greater than 0')

    @api.constrains('deposit')
    def _check_deposit(self):
        for record in self:
            if record.deposit < 0:
                raise ValidationError('Deposit must be greater than 0')


    def action_activate(self):
        self.ensure_one()
        if self.state != 'draft':
            raise UserError('Rental contact state must be draft')
        if self.property_id.status != 'available':
            raise UserError('Rental contact property not available')
        self.state = 'active'
        self.property_id.status = 'rented'

    def action_cancel(self):
        self.ensure_one()
        if self.state not in ['draft', 'active']:
            raise UserError('Rental contact state must be draft or active to be cancelled')
        self.state = 'cancelled'
        self.property_id.status = 'available'
    def action_expire(self):
        self.ensure_one()
        if self.state == 'expired':
            raise UserError('Rental contact is expired already')
        if self.state in ['cancelled', 'draft']:
            raise UserError('Rental contact must be active to be expired')
        if self.state == 'active':
            self.state = 'expired'
        self.property_id.status = 'available'

    def action_renewal(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name' : 'Renew Rental',
            'res_model': 'estate.property.rental.renewal.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_rental_id': self.id,
                'default_new_start_date': self.end_date + timedelta(days=1),
                'default_new_end_date': self.end_date + timedelta(days=30),
                'default_new_monthly_rent': self.monthly_rent,
            }
        }

    def action_create_invoice(self):
        self.ensure_one()

        # Lock this rental row until the current transaction finishes.
        self.env.cr.execute(
            "SELECT id FROM estate_property_rental WHERE id = %s FOR UPDATE",
            [self.id]
        )

        # Refresh cached values after acquiring the lock.
        self.invalidate_recordset()

        other_invoices = self.env['account.move'].search([
            ('rental_id', '=', self.id),
            ('rental_period_start', '=', self.start_date),
            ('rental_period_end', '=', self.end_date),
            ('move_type', '=', 'out_invoice'),
            ('state', '!=', 'cancel' )
        ])
        if other_invoices:
            raise UserError('Rental invoice already exists')
        if self.state != 'active':
            raise UserError('Rental contact must be rented')
        if not self.tenant_id:
            raise UserError('Rental contact must have tenant id')
        if not self.rent_product_id:
            raise UserError('Rental contact must have rent product id')

        new_invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.tenant_id.id,
            'invoice_line_ids': [(0,0,{
                'name': 'Monthly Rental',
                'quantity': 1,
                'price_unit': self.monthly_rent,
                'product_id':self.rent_product_id.id,
            })],
            'rental_id': self.id,
            'rental_period_start' : self.start_date,
            'rental_period_end' : self.end_date,
        })

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id' : new_invoice.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_view_invoices(self):
        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Rental Invoices',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'context': {
                'default_rental_id': self.id,
             },
            'target': 'current',
        }

    def action_view_payment(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'View Payments',
            'res_model': 'estate.property.rental.payment',
            'view_mode': 'list,form',
            'context': {
                'default_rental_id': self.id,
            },
            'target': 'new',
        }

    def action_register_payment(self):
        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Rental Payment',
            'res_model': 'estate.property.rental.payment.wizard',
            'view_mode': 'form',
            'domain': [('rental_id', '=', self.id)],
            'target': 'new',
        }