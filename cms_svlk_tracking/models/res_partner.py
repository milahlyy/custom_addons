from datetime import timedelta

from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    cms_svlk_number = fields.Char(string="SVLK Number", tracking=True)
    cms_svlk_valid_until = fields.Date(string="SVLK Valid Until", tracking=True)
    cms_wood_types = fields.Char(string="Supplied Wood Types")
    cms_wood_origin = fields.Char(string="Wood Origin")
    cms_svlk_status = fields.Selection([
        ("missing", "Missing"),
        ("valid", "Valid"),
        ("expiring", "Expiring Soon"),
        ("expired", "Expired"),
    ], compute="_compute_cms_svlk_status", string="SVLK Status")

    @api.depends("cms_svlk_number", "cms_svlk_valid_until")
    def _compute_cms_svlk_status(self):
        today = fields.Date.context_today(self)
        warning_date = today + timedelta(days=30)
        for partner in self:
            if not partner.cms_svlk_number or not partner.cms_svlk_valid_until:
                partner.cms_svlk_status = "missing"
            elif partner.cms_svlk_valid_until < today:
                partner.cms_svlk_status = "expired"
            elif partner.cms_svlk_valid_until <= warning_date:
                partner.cms_svlk_status = "expiring"
            else:
                partner.cms_svlk_status = "valid"
