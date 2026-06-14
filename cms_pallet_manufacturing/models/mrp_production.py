from odoo import fields, models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    cms_sale_line_id = fields.Many2one("sale.order.line", string="Sales Order Line", copy=False)
    cms_pallet_length = fields.Float(string="Length (cm)")
    cms_pallet_width = fields.Float(string="Width (cm)")
    cms_pallet_height = fields.Float(string="Height (cm)")
    cms_wood_type = fields.Char(string="Wood Type")
    cms_strength_standard = fields.Char(string="Strength / Customer Standard")
    cms_requires_fumigation = fields.Boolean(string="Requires Fumigation", default=True)
    cms_customer_specification = fields.Text(string="Customer Specification")
