from odoo import api, fields, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    cms_supplier_id = fields.Many2one("res.partner", string="Timber Supplier", domain="[('supplier_rank', '>', 0)]")
    cms_svlk_number = fields.Char(string="SVLK Number")
    cms_svlk_valid_until = fields.Date(string="SVLK Valid Until")
    cms_wood_type = fields.Char(string="Wood Type")
    cms_wood_origin = fields.Char(string="Wood Origin")

    @api.onchange("cms_supplier_id")
    def _onchange_cms_supplier_id(self):
        if self.cms_supplier_id:
            self.cms_svlk_number = self.cms_supplier_id.cms_svlk_number
            self.cms_svlk_valid_until = self.cms_supplier_id.cms_svlk_valid_until
            self.cms_wood_origin = self.cms_supplier_id.cms_wood_origin
