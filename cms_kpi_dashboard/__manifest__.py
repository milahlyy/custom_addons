{
    "name": "PT CMS KPI Dashboard",
    "version": "17.0.1.0.0",
    "category": "Reporting",
    "summary": "Operational KPI dashboard for PT CMS",
    "license": "LGPL-3",
    "depends": ["cms_quality_control", "account"],
    "data": [
        "security/ir.model.access.csv",
        "data/dashboard_data.xml",
        "views/dashboard_views.xml",
    ],
    "installable": True,
    "application": True,
}
