from odoo import fields, models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    cms_pallet_length = fields.Float(string="Length (cm)")
    cms_pallet_width = fields.Float(string="Width (cm)")
    cms_pallet_height = fields.Float(string="Height (cm)")
    cms_wood_type = fields.Char(string="Wood Type")
    cms_strength_standard = fields.Char(string="Strength / Customer Standard")
    cms_requires_fumigation = fields.Boolean(string="Requires Fumigation", default=True)
    cms_customer_specification = fields.Text(string="Customer Specification")

    def _prepare_procurement_values(self, group_id=False):
        values = super()._prepare_procurement_values(group_id=group_id)
        self.ensure_one()
        values.update({
            "cms_sale_line_id": self.id,
            "cms_pallet_length": self.cms_pallet_length,
            "cms_pallet_width": self.cms_pallet_width,
            "cms_pallet_height": self.cms_pallet_height,
            "cms_wood_type": self.cms_wood_type,
            "cms_strength_standard": self.cms_strength_standard,
            "cms_requires_fumigation": self.cms_requires_fumigation,
            "cms_customer_specification": self.cms_customer_specification,
        })
        return values
