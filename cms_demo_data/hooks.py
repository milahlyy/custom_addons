from datetime import date

from odoo import Command, api, SUPERUSER_ID


MODULE = "cms_demo_data"


def _xmlid(env, name, record):
    data = env["ir.model.data"].search([("module", "=", MODULE), ("name", "=", name)], limit=1)
    values = {"module": MODULE, "name": name, "model": record._name, "res_id": record.id, "noupdate": True}
    if data:
        data.write(values)
    else:
        env["ir.model.data"].create(values)
    return record


def _product(env, xmlid, values):
    template = env["product.template"].search([("default_code", "=", values["default_code"])], limit=1)
    if not template:
        template = env["product.template"].create(values)
    _xmlid(env, f"{xmlid}_template", template)
    _xmlid(env, xmlid, template.product_variant_id)
    return template.product_variant_id


def post_init_hook(env):
    env = api.Environment(env.cr, SUPERUSER_ID, {})
    company = env.company
    country = env.ref("base.id")
    payment_term = env["account.payment.term"].search([("name", "=", "30 Days")], limit=1)

    customer = env["res.partner"].search([("name", "=", "PT Indocement Demo")], limit=1)
    if not customer:
        customer = env["res.partner"].create({
            "name": "PT Indocement Demo",
            "is_company": True,
            "customer_rank": 1,
            "country_id": country.id,
            "city": "Bogor",
            "email": "procurement.demo@indocement.example",
            "property_payment_term_id": payment_term.id,
            "comment": "ACADEMIC SAMPLE DATA - replace with verified company data.",
        })
    _xmlid(env, "customer_indocement_demo", customer)

    vendor_values = [
        ("vendor_albasia_demo", "CV Kayu Albasia Demo", "SVLK-DEMO-ALB-001", "Albasia", "Bogor"),
        ("vendor_pinus_demo", "UD Pinus Rakyat Demo", "SVLK-DEMO-PIN-002", "Pinus", "Sukabumi"),
        ("vendor_packaging_demo", "CV Packaging Industri Demo", "SVLK-DEMO-PKG-003", "Packaging", "Bekasi"),
    ]
    vendors = {}
    for xmlid, name, svlk, wood_types, origin in vendor_values:
        vendor = env["res.partner"].search([("name", "=", name)], limit=1)
        if not vendor:
            vendor = env["res.partner"].create({
                "name": name,
                "is_company": True,
                "supplier_rank": 1,
                "country_id": country.id,
                "cms_svlk_number": svlk,
                "cms_svlk_valid_until": date(2028, 12, 31),
                "cms_wood_types": wood_types,
                "cms_wood_origin": origin,
                "comment": "ACADEMIC SAMPLE DATA - replace with verified supplier data.",
            })
        _xmlid(env, xmlid, vendor)
        vendors[xmlid] = vendor

    unit = env.ref("uom.product_uom_unit")
    cubic_meter = env.ref("uom.product_uom_cubic_meter")
    kg = env.ref("uom.product_uom_kgm")
    mto = env.ref("stock.route_warehouse0_mto")
    manufacture = env.ref("mrp.route_warehouse0_manufacture")
    buy = env.ref("purchase_stock.route_warehouse0_buy")

    pallet = _product(env, "product_pallet_custom", {
        "name": "Pallet Kayu Custom [DEMO]",
        "default_code": "FG-PALLET-DEMO",
        "detailed_type": "product",
        "uom_id": unit.id,
        "uom_po_id": unit.id,
        "sale_ok": True,
        "purchase_ok": False,
        "list_price": 150000.0,
        "standard_price": 110000.0,
        "invoice_policy": "delivery",
        "route_ids": [Command.set([mto.id, manufacture.id])],
        "description_sale": "ACADEMIC SAMPLE: custom wooden pallet manufactured after customer order.",
    })
    wood = _product(env, "product_wood_albasia", {
        "name": "Kayu Albasia [DEMO]",
        "default_code": "RM-WOOD-ALB-DEMO",
        "detailed_type": "product",
        "uom_id": cubic_meter.id,
        "uom_po_id": cubic_meter.id,
        "sale_ok": False,
        "purchase_ok": True,
        "tracking": "lot",
        "standard_price": 2500000.0,
        "route_ids": [Command.set([mto.id, buy.id])],
    })
    nails = _product(env, "product_nails", {
        "name": "Paku Pallet [DEMO]",
        "default_code": "RM-NAIL-DEMO",
        "detailed_type": "product",
        "uom_id": kg.id,
        "uom_po_id": kg.id,
        "sale_ok": False,
        "purchase_ok": True,
        "standard_price": 25000.0,
        "route_ids": [Command.set([buy.id])],
    })
    packaging = _product(env, "product_packaging", {
        "name": "Packaging Pallet [DEMO]",
        "default_code": "RM-PACK-DEMO",
        "detailed_type": "product",
        "uom_id": unit.id,
        "uom_po_id": unit.id,
        "sale_ok": False,
        "purchase_ok": True,
        "standard_price": 5000.0,
        "route_ids": [Command.set([buy.id])],
    })
    waste = _product(env, "product_wood_waste", {
        "name": "Limbah Kayu [DEMO]",
        "default_code": "BYP-WOOD-DEMO",
        "detailed_type": "product",
        "uom_id": kg.id,
        "uom_po_id": kg.id,
        "sale_ok": True,
        "purchase_ok": False,
        "list_price": 2000.0,
    })

    supplier_data = [
        (wood, vendors["vendor_albasia_demo"], 2500000.0),
        (nails, vendors["vendor_pinus_demo"], 25000.0),
        (packaging, vendors["vendor_packaging_demo"], 5000.0),
    ]
    for product, vendor, price in supplier_data:
        seller = env["product.supplierinfo"].search([
            ("partner_id", "=", vendor.id),
            ("product_tmpl_id", "=", product.product_tmpl_id.id),
        ], limit=1)
        if not seller:
            env["product.supplierinfo"].create({
                "partner_id": vendor.id,
                "product_tmpl_id": product.product_tmpl_id.id,
                "price": price,
                "min_qty": 0.0,
            })

    bom = env["mrp.bom"].search([("code", "=", "BOM-PALLET-DEMO")], limit=1)
    if not bom:
        bom = env["mrp.bom"].create({
            "code": "BOM-PALLET-DEMO",
            "product_tmpl_id": pallet.product_tmpl_id.id,
            "product_id": pallet.id,
            "product_qty": 1.0,
            "product_uom_id": unit.id,
            "produce_delay": 0.01,
            "consumption": "flexible",
            "bom_line_ids": [
                Command.create({"product_id": wood.id, "product_qty": 0.05, "product_uom_id": cubic_meter.id}),
                Command.create({"product_id": nails.id, "product_qty": 0.35, "product_uom_id": kg.id}),
                Command.create({"product_id": packaging.id, "product_qty": 1.0, "product_uom_id": unit.id}),
            ],
            "byproduct_ids": [Command.create({
                "product_id": waste.id,
                "product_qty": 2.0,
                "product_uom_id": kg.id,
                "cost_share": 0.0,
            })],
        })
    _xmlid(env, "bom_pallet_demo", bom)

    operations = [
        ("operation_cutting", "Cutting", "cms_base_configuration.workcenter_cutting", 10, 5.0),
        ("operation_assembly", "Assembly", "cms_base_configuration.workcenter_assembly", 20, 5.0),
        ("operation_nailing", "Nailing", "cms_base_configuration.workcenter_nailing", 30, 5.0),
        ("operation_quality", "Quality Control", "cms_base_configuration.workcenter_quality", 40, 3.0),
        ("operation_fumigation", "Fumigation & Packaging", "cms_base_configuration.workcenter_fumigation", 50, 5.0),
    ]
    for xmlid, name, workcenter_xmlid, sequence, duration in operations:
        operation = env["mrp.routing.workcenter"].search([("bom_id", "=", bom.id), ("name", "=", name)], limit=1)
        if not operation:
            operation = env["mrp.routing.workcenter"].create({
                "bom_id": bom.id,
                "workcenter_id": env.ref(workcenter_xmlid).id,
                "name": name,
                "sequence": sequence,
                "time_cycle": duration,
            })
        _xmlid(env, xmlid, operation)

    stock_location = env.ref("stock.stock_location_stock")
    for product, minimum, maximum in [(nails, 0.0, 0.0), (packaging, 0.0, 0.0)]:
        orderpoint = env["stock.warehouse.orderpoint"].search([
            ("product_id", "=", product.id),
            ("location_id", "=", stock_location.id),
        ], limit=1)
        if not orderpoint:
            env["stock.warehouse.orderpoint"].create({
                "name": f"CMS Reorder {product.default_code}",
                "product_id": product.id,
                "location_id": stock_location.id,
                "product_min_qty": minimum,
                "product_max_qty": maximum,
                "trigger": "auto",
            })

    quotation = env["sale.order"].search([("client_order_ref", "=", "CMS-DEMO-PO-001")], limit=1)
    if not quotation:
        quotation = env["sale.order"].create({
            "partner_id": customer.id,
            "client_order_ref": "CMS-DEMO-PO-001",
            "payment_term_id": payment_term.id,
            "note": "ACADEMIC SAMPLE. Confirm this quotation to test MTO -> MO -> procurement.",
            "order_line": [Command.create({
                "product_id": pallet.id,
                "product_uom_qty": 100.0,
                "product_uom": unit.id,
                "price_unit": 150000.0,
                "cms_pallet_length": 120.0,
                "cms_pallet_width": 100.0,
                "cms_pallet_height": 15.0,
                "cms_wood_type": "Albasia",
                "cms_strength_standard": "Customer-approved industrial pallet",
                "cms_requires_fumigation": True,
                "cms_customer_specification": "ACADEMIC SAMPLE: dimensions and standards must be replaced with approved customer PO data.",
            })],
        })
    _xmlid(env, "sale_order_demo_100_pallets", quotation)
