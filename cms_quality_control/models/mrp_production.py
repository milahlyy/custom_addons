from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.tools.float_utils import float_compare


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    cms_quality_check_ids = fields.One2many("cms.quality.check", "production_id", string="Quality Checks")
    cms_quality_check_count = fields.Integer(compute="_compute_cms_quality_summary")
    cms_quality_state = fields.Selection([
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rework", "Rework"),
        ("rejected", "Rejected"),
    ], compute="_compute_cms_quality_summary", string="QC Status")

    @api.depends("cms_quality_check_ids.state")
    def _compute_cms_quality_summary(self):
        for production in self:
            checks = production.cms_quality_check_ids.sorted("check_date", reverse=True)
            production.cms_quality_check_count = len(checks)
            production.cms_quality_state = checks[:1].state if checks and checks[:1].state != "draft" else "pending"

    def action_open_cms_quality_checks(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("cms_quality_control.action_quality_check")
        action["domain"] = [("production_id", "=", self.id)]
        action["context"] = {
            "default_check_type": "production",
            "default_production_id": self.id,
            "default_inspected_qty": self.product_qty,
        }
        return action

    def pre_button_mark_done(self):
        for production in self:
            approved = production.cms_quality_check_ids.filtered(lambda check: check.state == "approved").sorted("check_date", reverse=True)[:1]
            if not approved:
                raise UserError(_("A final approved PT CMS quality check is required before completing this manufacturing order."))
            if float_compare(approved.approved_qty, production.product_qty, precision_rounding=production.product_uom_id.rounding) < 0:
                raise UserError(_("The approved QC quantity must cover the manufacturing quantity."))
        return super().pre_button_mark_done()
