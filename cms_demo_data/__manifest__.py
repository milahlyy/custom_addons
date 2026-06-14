{
    "name": "PT CMS Academic Demo Data",
    "version": "17.0.1.0.0",
    "category": "Manufacturing",
    "summary": "Clearly-labelled academic sample data for PT CMS",
    "license": "LGPL-3",
    "depends": [
        "cms_svlk_tracking",
        "cms_pallet_manufacturing",
        "cms_quality_control",
        "cms_kpi_dashboard",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}
