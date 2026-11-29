from odoo import api, fields, models
from odoo.exceptions import ValidationError
class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Property Tag'

    name = fields.Char(string='Name' , required=True)
    color = fields.Integer(string='Color' , default=0)
    property_ids = fields.Many2one('estate.property')

    @api.constrains('name')
    def _check_name(self):
        for record in self:
            if record.name == ' ' and  self.env['estate.property.tag'].search_count([('name','=ilike', record.name), ('id', '!=' , record.id)]):
                raise ValidationError('this name already exists'.capitalize())

    _sql_constraints = [
        ('name' , 'UNIQUE(LOWER(name))', 'This property tag already exists.'),
    ]

    _order = 'name'

