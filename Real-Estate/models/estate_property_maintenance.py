from odoo import api, fields, models

class EstatePropertyMaintenance(models.Model):
    _name = 'estate.property.maintenance'

    name = fields.Char(required=True)
    property_id = fields.Many2one('estate.property', required=True, string='Property')
    requester_id = fields.Many2one('res.partner', requried= True,string='Requester')
    technician_id = fields.Many2one('res.users',requried= True)
    maintenance_type = fields.Selection([
        ('preventive', 'Preventive'),
        ('Corrective', 'Corrective'),
    ])
    company_id = fields.Many2one(
        'res.company', string='Company',
        default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency',related='company_id.currency_id',string='Currency')
    description = fields.Text(required=True)
    request_date = fields.Date(default= fields.Date.today())
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    priority = fields.Selection([
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ])
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ])
    estimated_cost = fields.Monetary(string='Estimated Cost', currency_field='currency_id')
    actual_cost = fields.Monetary(string='Actual Cost', currency_field='currency_id')
    notes = fields.Text(string='Notes')
    