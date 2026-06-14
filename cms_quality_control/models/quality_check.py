from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class CmsQualityCheck(models.Model):
    _name = "cms.quality.check"
    _description = "PT CMS Quality Check"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "check_date desc, id desc"

    name = fields.Char(default=lambda self: _("New QC"), required=True, copy=False)
    check_type = fields.Selection([
        ("incoming", "Incoming Timber"),
        ("production", "Pallet Production"),
    ], required=True, default="production", tracking=True)
    production_id = fields.Many2one("mrp.production", string="Manufacturing Order", ondelete="cascade", tracking=True)
    picking_id = fields.Many2one("stock.picking", string="Receipt", ondelete="cascade", tracking=True)
    product_id = fields.Many2one("product.product", related="production_id.product_id", store=True)
    lot_id = fields.Many2one("stock.lot", string="Timber Lot")
    check_date = fields.Datetime(default=fields.Datetime.now, required=True, tracking=True)
    inspector_id = fields.Many2one("res.users", default=lambda self: self.env.user, required=True)
    moisture_percent = fields.Float(string="Moisture (%)")
    nailing_pressure = fields.Float(string="Nailing Pressure")
    inspected_qty = fields.Float(string="Inspected Quantity", required=True, default=1.0)
    approved_qty = fields.Float(string="Approved Quantity")
    rework_qty = fields.Float(string="Rework Quantity")
    rejected_qty = fields.Float(string="Rejected Quantity")
    defect_type = fields.Selection([
        ("wood_crack", "Cracked Wood"),
        ("dimension", "Incorrect Dimension"),
        ("loose_joint", "Loose Joint / Nailing"),
        ("fumigation", "Fumigation Failure"),
        ("moisture", "Moisture Out of Range"),
        ("other", "Other"),
    ])
    notes = fields.Text()
    evidence_image = fields.Image(string="Evidence Photo", max_width=1920, max_height=1920)
    state = fields.Selection([
        ("draft", "Draft"),
        ("approved", "Approved"),
        ("rework", "Rework"),
        ("rejected", "Rejected"),
    ], default="draft", required=True, tracking=True)

    @api.constrains("inspected_qty", "approved_qty", "rework_qty", "rejected_qty")
    def _check_quantities(self):
        for check in self:
            values = [check.inspected_qty, check.approved_qty, check.rework_qty, check.rejected_qty]
            if any(value < 0 for value in values):
                raise ValidationError(_("QC quantities cannot be negative."))
            total = check.approved_qty + check.rework_qty + check.rejected_qty
            if total > check.inspected_qty:
                raise ValidationError(_("Approved, rework, and rejected quantities cannot exceed inspected quantity."))

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"].sudo()
        for vals in vals_list:
            if not vals.get("name") or vals["name"] == _("New QC"):
                vals["name"] = sequence.next_by_code("cms.quality.check") or _("New QC")
        return super().create(vals_list)

    def action_approve(self):
        for check in self:
            if check.approved_qty <= 0:
                raise ValidationError(_("Approved quantity must be greater than zero."))
            check.state = "approved"
        return True

    def action_rework(self):
        for check in self:
            if check.rework_qty <= 0:
                raise ValidationError(_("Rework quantity must be greater than zero."))
            check.state = "rework"
            if check.production_id:
                check.production_id.message_post(body=_("QC requires rework: %s", check.notes or check.defect_type or "-"))
        return True

    def action_reject(self):
        for check in self:
            if check.rejected_qty <= 0:
                raise ValidationError(_("Rejected quantity must be greater than zero."))
            check.state = "rejected"
        return True

    def action_reset_draft(self):
        self.write({"state": "draft"})
        return True
