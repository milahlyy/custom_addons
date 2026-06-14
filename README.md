# PT CMS Custom Addons

This directory is included in `odoo.conf` and intentionally kept separate
from Odoo core addons.

Installed modules:

- `cms_base_configuration`: core applications, locations, work centers, MTO,
  lots, work orders, by-products, and the 30-day payment term.
- `cms_svlk_tracking`: vendor and timber-lot legality data.
- `cms_pallet_manufacturing`: customer pallet specifications propagated from
  Sales Order lines to Manufacturing Orders.
- `cms_quality_control`: incoming and production quality gates.
- `cms_kpi_dashboard`: operational, warehouse, finance, and SVLK KPIs.
- `cms_demo_data`: clearly-labelled academic sample master data and a draft
  quotation for 100 pallets.

The sample BOM quantities and prices are not verified PT CMS production data.
Replace them with approved company data before operational use.
