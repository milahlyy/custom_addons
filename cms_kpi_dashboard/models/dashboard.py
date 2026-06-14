from odoo import api, fields, models


class CmsKpiDashboard(models.Model):
    _name = "cms.kpi.dashboard"
    _description = "PT CMS KPI Dashboard"

    name = fields.Char(default="PT CMS Operational Dashboard", required=True)
    currency_id = fields.Many2one("res.currency", compute="_compute_metrics")
    completed_mo_count = fields.Integer(compute="_compute_metrics", string="Completed MOs")
    average_lead_time_days = fields.Float(compute="_compute_metrics", string="Avg. Production Lead Time (Days)")
    defect_rate = fields.Float(compute="_compute_metrics", string="Defect Rate (%)")
    rework_rate = fields.Float(compute="_compute_metrics", string="Rework Rate (%)")
    on_time_delivery_rate = fields.Float(compute="_compute_metrics", string="On-time Delivery (%)")
    finished_pallet_qty = fields.Float(compute="_compute_metrics", string="Pallets in Internal Stock")
    warehouse_capacity = fields.Float(default=5000.0, string="Warehouse Capacity")
    warehouse_usage_rate = fields.Float(compute="_compute_metrics", string="Warehouse Usage (%)")
    overdue_invoice_count = fields.Integer(compute="_compute_metrics", string="Overdue Invoices")
    overdue_amount = fields.Monetary(compute="_compute_metrics", currency_field="currency_id", string="Overdue Amount")
    svlk_valid_vendor_count = fields.Integer(compute="_compute_metrics", string="Vendors with Valid SVLK")
    svlk_attention_vendor_count = fields.Integer(compute="_compute_metrics", string="SVLK Needs Attention")

    @api.depends("warehouse_capacity")
    def _compute_metrics(self):
        company = self.env.company
        done_mos = self.env["mrp.production"].search([("company_id", "=", company.id), ("state", "=", "done")])
        lead_times = [
            (mo.date_finished - mo.date_start).total_seconds() / 86400
            for mo in done_mos if mo.date_finished and mo.date_start
        ]
        checks = self.env["cms.quality.check"].search([("check_type", "=", "production"), ("state", "in", ["approved", "rework", "rejected"])])
        inspected = sum(checks.mapped("inspected_qty"))
        rejected = sum(checks.mapped("rejected_qty"))
        rework = sum(checks.mapped("rework_qty"))
        deliveries = self.env["stock.picking"].search([
            ("company_id", "=", company.id),
            ("picking_type_code", "=", "outgoing"),
            ("state", "=", "done"),
        ])
        on_time = deliveries.filtered(
            lambda p: p.date_done and p.scheduled_date and p.date_done.date() <= p.scheduled_date.date()
        )
        pallet_products = self.env["product.product"].search([
            "|",
            ("default_code", "like", "FG-PALLET%"),
            ("default_code", "like", "PAL-%"),
        ])
        pallet_qty = sum(self.env["stock.quant"].search([
            ("product_id", "in", pallet_products.ids),
            ("location_id.usage", "=", "internal"),
        ]).mapped("quantity")) if pallet_products else 0.0
        overdue_invoices = self.env["account.move"].search([
            ("company_id", "=", company.id),
            ("move_type", "=", "out_invoice"),
            ("state", "=", "posted"),
            ("payment_state", "not in", ["paid", "reversed"]),
            ("invoice_date_due", "<", fields.Date.context_today(self)),
        ])
        vendors = self.env["res.partner"].search([("supplier_rank", ">", 0)])
        for dashboard in self:
            dashboard.currency_id = company.currency_id
            dashboard.completed_mo_count = len(done_mos)
            dashboard.average_lead_time_days = sum(lead_times) / len(lead_times) if lead_times else 0.0
            dashboard.defect_rate = rejected / inspected * 100 if inspected else 0.0
            dashboard.rework_rate = rework / inspected * 100 if inspected else 0.0
            dashboard.on_time_delivery_rate = len(on_time) / len(deliveries) * 100 if deliveries else 0.0
            dashboard.finished_pallet_qty = pallet_qty
            dashboard.warehouse_usage_rate = pallet_qty / dashboard.warehouse_capacity * 100 if dashboard.warehouse_capacity else 0.0
            dashboard.overdue_invoice_count = len(overdue_invoices)
            dashboard.overdue_amount = sum(overdue_invoices.mapped("amount_residual"))
            dashboard.svlk_valid_vendor_count = len(vendors.filtered(lambda v: v.cms_svlk_status == "valid"))
            dashboard.svlk_attention_vendor_count = len(vendors.filtered(lambda v: v.cms_svlk_status != "valid"))
