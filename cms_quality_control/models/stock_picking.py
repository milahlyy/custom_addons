from odoo import fields, models, _
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    cms_quality_check_ids = fields.One2many("cms.quality.check", "picking_id", string="Incoming Quality Checks")
    cms_quality_check_count = fields.Integer(compute="_compute_cms_quality_check_count")

    def _compute_cms_quality_check_count(self):
        for picking in self:
            picking.cms_quality_check_count = len(picking.cms_quality_check_ids)

    def action_open_cms_quality_checks(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("cms_quality_control.action_quality_check")
        action["domain"] = [("picking_id", "=", self.id)]
        action["context"] = {
            "default_check_type": "incoming",
            "default_picking_id": self.id,
            "default_inspected_qty": sum(self.move_ids.mapped("product_uom_qty")),
        }
        return action

    def button_validate(self):
        for picking in self.filtered(lambda p: p.picking_type_code == "incoming"):
            if not picking.cms_quality_check_ids.filtered(lambda check: check.state == "approved"):
                raise UserError(_("An approved incoming quality check is required before validating this receipt."))
        return super().button_validate()
