{
    "name": "PT CMS Base Configuration",
    "version": "17.0.1.0.0",
    "category": "Manufacturing",
    "summary": "Core Odoo configuration for PT Citra Megah Sempurna",
    "license": "LGPL-3",
    "depends": [
        "sale_management",
        "purchase",
        "stock",
        "mrp",
        "sale_mrp",
        "account",
        "l10n_id",
    ],
    "data": [
        "data/stock_location_data.xml",
        "data/workcenter_data.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}
