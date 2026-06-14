{
    "name": "PT CMS Quality Control",
    "version": "17.0.1.0.0",
    "category": "Manufacturing/Quality",
    "summary": "Incoming and pallet production quality checks",
    "license": "LGPL-3",
    "depends": ["cms_pallet_manufacturing", "cms_svlk_tracking"],
    "data": [
        "security/ir.model.access.csv",
        "views/quality_check_views.xml",
        "views/mrp_production_views.xml",
        "views/stock_picking_views.xml",
    ],
    "installable": True,
}
