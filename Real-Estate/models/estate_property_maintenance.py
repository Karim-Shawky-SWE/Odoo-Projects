from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class EstatePropertyMaintenance(models.Model):
    _name = 'estate.property.maintenance'

    name = fields.Char(default="New", readonly=True)
    property_id = fields.Many2one('estate.property', required=True, string='Property', index=True)
    requester_id = fields.Many2one('res.partner', required= True,string='Requester')
    technician_id = fields.Many2one('res.users', index=True)
    maintenance_type = fields.Selection([
        ('preventive', 'Preventive'),
        ('corrective', 'Corrective')
    ], required=True)
    company_id = fields.Many2one(
        'res.company', string='Company',
        default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency',related='company_id.currency_id',string='Currency')
    description = fields.Text()
    request_date = fields.Date(default=fields.Date.today, readonly=True)
    scheduled_date = fields.Date(string='Scheduled Date', required=True)
    completion_date = fields.Date()
    priority = fields.Selection([
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], default='draft')
    estimated_cost = fields.Monetary(string='Estimated Cost', currency_field='currency_id')
    actual_cost = fields.Monetary(string='Actual Cost', currency_field='currency_id')
    notes = fields.Text(string='Notes')

    @api.constrains('scheduled_date', 'request_date')
    def check_scheduled_date(self):
        for record in self:
            if record.scheduled_date < record.request_date:
                raise ValidationError('Scheduled date cannot be before request date')

    @api.constrains('completion_date', 'request_date')
    def check_completion_date(self):
        for record in self:
            if record.completion_date:
                if record.completion_date < record.request_date:
                    raise ValidationError('Completion date cannot be before request date')
                if record.completion_date < record.scheduled_date:
                    raise ValidationError('Completion date cannot be after schedule date')

    @api.constrains('estimated_cost')
    def check_estimated_cost(self):
        for record in self:
            if record.estimated_cost < 0:
                raise ValidationError('Estimated cost cannot be negative')

    @api.constrains('actual_cost')
    def check_actual_cost(self):
        for record in self:
            if record.actual_cost < 0:
                raise ValidationError('Actual cost cannot be negative')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('estate.property.maintenance') or 'New'
        return super().create(vals_list)

    def action_confirm(self):
        for record in self:
            if record.state != 'draft':
                raise UserError('Only draft states are allowed to be confirmed')
            record.state = 'confirmed'

    def action_start(self):
        for record in self:
            if record.state != 'confirmed':
                raise ValidationError('Only confirmed states are allowed to be started')
            if not record.technician_id:
                raise UserError('Technician must be assigned to a maintenance request')
            record.state = 'in_progress'

    def action_complete(self):
        for record in self:
            if record.state != 'in_progress':
                raise ValidationError('Only in-progress states are allowed to be completed')
            if record.actual_cost < 0:
                raise ValidationError('Actual cost cannot be negative')
            if record.estimated_cost < 0:
                raise ValidationError('Estimated cost cannot be negative')
            record.state = 'done'
            record.completion_date = fields.Date.today()

    def action_cancel(self):
        for record in self:
            if record.state not in ['draft', 'confirmed']:
                raise ValidationError('Only draft or confirmed requests are allowed to be canceled')
            if record.state == 'done':
                raise ValidationError('Request is already completed')
            record.state = 'cancelled'