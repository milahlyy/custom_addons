from odoo import Command, api, SUPERUSER_ID


def post_init_hook(env):
    env = api.Environment(env.cr, SUPERUSER_ID, {})
    company = env.company
    indonesia = env.ref("base.id")
    currency = env.ref("base.IDR")
    company.write({
        "name": "PT Citra Megah Sempurna",
        "country_id": indonesia.id,
        "currency_id": currency.id,
    })

    warehouse = env.ref("stock.warehouse0", raise_if_not_found=False)
    if warehouse:
        warehouse.write({"name": "PT CMS Warehouse", "code": "CMS"})

    settings = env["res.config.settings"].create({
        "group_stock_multi_locations": True,
        "group_stock_production_lot": True,
        "group_mrp_routings": True,
        "group_mrp_byproducts": True,
    })
    settings.execute()

    mto_route = env.ref("stock.route_warehouse0_mto", raise_if_not_found=False)
    if mto_route:
        mto_route.active = True

    payment_term = env["account.payment.term"].search([
        ("name", "=", "30 Days"),
        ("company_id", "in", [False, company.id]),
    ], limit=1)
    if not payment_term:
        payment_term = env["account.payment.term"].create({
            "name": "30 Days",
            "company_id": company.id,
            "line_ids": [Command.clear(), Command.create({
                "value": "percent",
                "value_amount": 100.0,
                "nb_days": 30,
            })],
        })
    company.partner_id.property_payment_term_id = payment_term
