from odoo import models


class StockRule(models.Model):
    _inherit = "stock.rule"

    def _prepare_mo_vals(self, product_id, product_qty, product_uom, location_dest_id, name, origin, company_id, values, bom):
        vals = super()._prepare_mo_vals(
            product_id, product_qty, product_uom, location_dest_id,
            name, origin, company_id, values, bom,
        )
        sale_line = self.env["sale.order.line"].browse(values.get("cms_sale_line_id"))
        if not sale_line and values.get("move_dest_ids"):
            sale_line = values["move_dest_ids"].mapped("sale_line_id")[:1]
        if sale_line:
            vals.update({
                "cms_sale_line_id": sale_line.id,
                "cms_pallet_length": sale_line.cms_pallet_length,
                "cms_pallet_width": sale_line.cms_pallet_width,
                "cms_pallet_height": sale_line.cms_pallet_height,
                "cms_wood_type": sale_line.cms_wood_type,
                "cms_strength_standard": sale_line.cms_strength_standard,
                "cms_requires_fumigation": sale_line.cms_requires_fumigation,
                "cms_customer_specification": sale_line.cms_customer_specification,
            })
        return vals
