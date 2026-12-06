from odoo import fields, models, api
from odoo.exceptions import UserError


class EstateProperty(models.Model):
    _name = 'estate.property'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Estate Property'

    name = fields.Char(string="Name", required=True)
    description = fields.Text(string="Description")
    property_type_id = fields.Many2one('estate.property.type')
    owner_id = fields.Many2one('res.partner', string="Owner")
    salesperson_id = fields.Many2one('res.users', string='Salesperson')
    company_id = fields.Many2one(
        'res.company', string='Company',
        default=lambda self: self.env.company)
    postcode = fields.Char(string="Postcode")
    address = fields.Char(string="Address")
    bedrooms = fields.Integer(string="Bedrooms", required=True)
    bathrooms = fields.Integer(string="Bathrooms")
    living_area = fields.Float(string="Living Area (M²)")
    is_garden = fields.Boolean(default=False)
    garden_area = fields.Integer(string="Garden Area (M²)")
    expected_price = fields.Monetary(string="Expected Price")
    currency_id = fields.Many2one(
        'res.currency', related="company_id.currency_id",
        string="Currency", readonly=True)
    is_available = fields.Boolean(
        compute='_compute_is_available', store=True)
    status = fields.Selection([
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('sold', 'Sold'),
        ('rented', 'Rented'),
    ], default='available', index=True)
    date_listed = fields.Date(string="Date Listed", default=fields.Date.today)

    feature_ids = fields.Many2many('estate.property.feature', string='Features')
    image_ids = fields.One2many(
        'estate.property.image', 'property_id', string='Images')
    total_area = fields.Float(string="Total Area", compute='_compute_total_area')
    owner_phone = fields.Char(related='owner_id.phone', string="Owner Phone")
    property_type_name = fields.Char(
        related='property_type_id.name', string="Property Type Name")

    offer_ids = fields.One2many(
        'estate.property.offer', 'property_id', string="Offers")
    offer_count = fields.Integer(
        string="Offer Count", compute='_compute_offer_count')
    best_offer_id = fields.Many2one(
        'estate.property.offer', string="Best Offer Record",
        compute='_compute_best_offer_id', store=True)
    best_offer = fields.Monetary(
        string="Best Offer", related='best_offer_id.price',
        currency_field='currency_id')

    maintenance_ids = fields.One2many('estate.property.maintenance', 'property_id', string="Maintenance Records")
    maintenance_count = fields.Integer(compute='_compute_maintenance_count', store=True)
    maintenance_cost = fields.Monetary(compute='_compute_maintenance_cost', store=True, currency_field='currency_id')

    tags_ids = fields.Many2many('estate.property.tag', string="Tags")
    

    @api.depends('maintenance_ids')
    def _compute_maintenance_count(self):
        for record in self:
            record.maintenance_count = len(record.maintenance_ids)

    @api.depends('maintenance_ids.actual_cost')
    def _compute_maintenance_cost(self):
        for record in self:
            record.maintenance_cost = sum(record.maintenance_ids.mapped('actual_cost'))

    @api.depends('status')
    def _compute_is_available(self):
        for record in self:
            record.is_available = record.status == 'available'

    @api.depends('garden_area', 'living_area', 'is_garden')
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + (
                record.garden_area if record.is_garden and record.garden_area else 0)

    @api.depends('offer_ids.price')
    def _compute_best_offer_id(self):
        for record in self:
            record.best_offer_id = max(
                record.offer_ids, key=lambda o: (o.price, -o.id), default=False)

    @api.depends('offer_ids')
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)

    def action_accept_best_offer(self):
        for record in self:
            if record.status != 'available':
                raise UserError('Can not accept offers for not available properties')
            if not record.offer_ids:
                raise UserError('No Offers Yet')
            winner = record.best_offer_id
            (record.offer_ids - winner).write({'status': 'refused'})
            winner.status = 'accepted'
            record.status = 'reserved'

    def set_available(self):
        for record in self:
            record.status = 'available'


    def action_view_maintenance(self):
        self.ensure_one()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Maintenance Requests',
            'res_model': 'estate.property.maintenance',
            'view_mode': 'list,form',
            'domain': [('property_id', '=', self.id)],
            'target': 'current',
        }

    def action_open_status_wizard(self):
        self.ensure_one()

        return{
            'type': 'ir.actions.act_window',
            'name': 'Change Current Status',
            'res_model': 'estate.property.status.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_property_id': self.id,
            }
        }