


# from django.contrib import admin

# from .models import (
#     Customer,
#     SalesOrder,
#     SalesOrderItem,
#     StockReservation,
#     DeliveryChallan,
#     DeliveryChallanItem,
#     SalesInvoice,
#     SalesInvoiceItem,
# )


# # ============================================================
# # CUSTOMER MASTER
# # ============================================================

# @admin.register(Customer)
# class CustomerAdmin(admin.ModelAdmin):
#     list_display = (
#         "customer_code",
#         "company_name",
#         "contact_person",
#         "mobile",
#         "gstin",
#         "status",
#     )

#     list_filter = (
#         "status",
#         "billing_state",
#     )

#     search_fields = (
#         "customer_code",
#         "company_name",
#         "contact_person",
#         "mobile",
#         "email",
#         "gstin",
#     )

#     readonly_fields = (
#         "customer_code",
#         "created_at",
#         "updated_at",
#     )

#     ordering = ("company_name",)
#     list_per_page = 25


# # ============================================================
# # SALES ORDER ITEMS INLINE
# # ============================================================

# class SalesOrderItemInline(admin.TabularInline):
#     model = SalesOrderItem
#     extra = 0
#     show_change_link = True

#     fields = (
#         "product",
#         "description",
#         "quantity",
#         "uom",
#         "rate",
#         "discount_percent",
#         "gst_percent",
#     )


# # ============================================================
# # SALES ORDER ADMIN
# # ============================================================

# @admin.register(SalesOrder)
# class SalesOrderAdmin(admin.ModelAdmin):
#     list_display = (
#         "order_number",
#         "order_date",
#         "customer",
#         "warehouse",
#         "status",
#         "display_grand_total",
#         "created_at",
#     )

#     list_filter = (
#         "status",
#         "warehouse",
#         "tax_type",
#         "order_date",
#     )

#     search_fields = (
#         "order_number",
#         "customer__company_name",
#         "customer_reference",
#     )

#     readonly_fields = (
#         "order_number",
#         "approved_at",
#         "created_at",
#         "updated_at",
#         "display_subtotal",
#         "display_total_tax",
#         "display_grand_total",
#         "display_total_quantity",
#         "display_delivered_quantity",
#         "display_pending_quantity",
#     )

#     inlines = [SalesOrderItemInline]

#     fieldsets = (
#         (
#             "Sales Order Details",
#             {
#                 "fields": (
#                     "order_number",
#                     "order_date",
#                     "customer",
#                     "warehouse",
#                     "customer_reference",
#                     "expected_delivery_date",
#                 )
#             },
#         ),
#         (
#             "Tax Details",
#             {
#                 "fields": (
#                     "tax_type",
#                     "display_subtotal",
#                     "display_total_tax",
#                     "display_grand_total",
#                 )
#             },
#         ),
#         (
#             "Order Status",
#             {
#                 "fields": (
#                     "status",
#                     "approved_by",
#                     "approved_at",
#                 )
#             },
#         ),
#         (
#             "Quantity Summary",
#             {
#                 "fields": (
#                     "display_total_quantity",
#                     "display_delivered_quantity",
#                     "display_pending_quantity",
#                 )
#             },
#         ),
#         (
#             "Remarks",
#             {
#                 "fields": (
#                     "remarks",
#                     "internal_notes",
#                 )
#             },
#         ),
#         (
#             "System Information",
#             {
#                 "fields": (
#                     "created_by",
#                     "created_at",
#                     "updated_at",
#                 )
#             },
#         ),
#     )

#     ordering = ("-order_date",)
#     list_per_page = 25

#     @admin.display(description="Subtotal")
#     def display_subtotal(self, obj):
#         return obj.subtotal if obj else "—"

#     @admin.display(description="Total Tax")
#     def display_total_tax(self, obj):
#         return obj.total_tax if obj else "—"

#     @admin.display(description="Grand Total")
#     def display_grand_total(self, obj):
#         return obj.grand_total if obj else "—"

#     @admin.display(description="Total Quantity")
#     def display_total_quantity(self, obj):
#         return obj.total_quantity if obj else "—"

#     @admin.display(description="Delivered Quantity")
#     def display_delivered_quantity(self, obj):
#         return obj.delivered_quantity if obj else "—"

#     @admin.display(description="Pending Quantity")
#     def display_pending_quantity(self, obj):
#         return obj.pending_quantity if obj else "—"


# # ============================================================
# # STOCK RESERVATION ADMIN
# # ============================================================

# @admin.register(StockReservation)
# class StockReservationAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "sales_order_number",
#         "product_name",
#         "warehouse_stock",
#         "reserved_quantity",
#         "dispatched_quantity",
#         "remaining_quantity_display",
#         "status",
#         "created_at",
#     )

#     list_filter = (
#         "status",
#         "warehouse_stock__warehouse",
#     )

#     search_fields = (
#         "sales_order_item__sales_order__order_number",
#         "sales_order_item__product__code",
#         "sales_order_item__product__name",
#     )

#     readonly_fields = (
#         "created_at",
#         "updated_at",
#         "remaining_quantity_display",
#     )

#     list_select_related = (
#         "sales_order_item",
#         "sales_order_item__sales_order",
#         "sales_order_item__product",
#         "warehouse_stock",
#     )

#     @admin.display(description="Sales Order")
#     def sales_order_number(self, obj):
#         return obj.sales_order_item.sales_order.order_number

#     @admin.display(description="Product")
#     def product_name(self, obj):
#         return obj.sales_order_item.product

#     @admin.display(description="Remaining Quantity")
#     def remaining_quantity_display(self, obj):
#         return obj.remaining_quantity


# # ============================================================
# # DELIVERY CHALLAN ITEMS INLINE
# # ============================================================

# class DeliveryChallanItemInline(admin.TabularInline):
#     model = DeliveryChallanItem
#     extra = 0
#     show_change_link = True

#     fields = (
#         "sales_order_item",
#         "product",
#         "quantity",
#         "uom",
#         "batch_lot_number",
#         "remarks",
#     )


# # ============================================================
# # DELIVERY CHALLAN ADMIN
# # ============================================================

# @admin.register(DeliveryChallan)
# class DeliveryChallanAdmin(admin.ModelAdmin):
#     list_display = (
#         "challan_number",
#         "challan_date",
#         "sales_order",
#         "customer",
#         "warehouse",
#         "vehicle_number",
#         "status",
#         "total_quantity_display",
#     )

#     list_filter = (
#         "status",
#         "warehouse",
#         "challan_date",
#     )

#     search_fields = (
#         "challan_number",
#         "sales_order__order_number",
#         "customer__company_name",
#         "vehicle_number",
#         "transporter_name",
#     )

#     readonly_fields = (
#         "challan_number",
#         "dispatched_by",
#         "dispatched_at",
#         "created_at",
#         "updated_at",
#         "total_quantity_display",
#     )

#     inlines = [DeliveryChallanItemInline]

#     fieldsets = (
#         (
#             "Delivery Details",
#             {
#                 "fields": (
#                     "challan_number",
#                     "challan_date",
#                     "sales_order",
#                     "customer",
#                     "warehouse",
#                 )
#             },
#         ),
#         (
#             "Transport Details",
#             {
#                 "fields": (
#                     "vehicle_number",
#                     "transporter_name",
#                     "transport_document_number",
#                     "dispatch_remarks",
#                 )
#             },
#         ),
#         (
#             "Dispatch Status",
#             {
#                 "fields": (
#                     "status",
#                     "dispatched_by",
#                     "dispatched_at",
#                     "total_quantity_display",
#                 )
#             },
#         ),
#         (
#             "System Information",
#             {
#                 "fields": (
#                     "created_by",
#                     "created_at",
#                     "updated_at",
#                 )
#             },
#         ),
#     )

#     ordering = ("-challan_date",)
#     list_per_page = 25

#     @admin.display(description="Total Quantity")
#     def total_quantity_display(self, obj):
#         return obj.total_quantity if obj else "—"


# # ============================================================
# # SALES INVOICE ITEMS INLINE
# # ============================================================

# class SalesInvoiceItemInline(admin.TabularInline):
#     model = SalesInvoiceItem
#     extra = 0
#     show_change_link = True

#     fields = (
#         "sales_order_item",
#         "product",
#         "description",
#         "quantity",
#         "uom",
#         "rate",
#         "discount_percent",
#         "gst_percent",
#     )


# # ============================================================
# # SALES INVOICE ADMIN
# # ============================================================

# @admin.register(SalesInvoice)
# class SalesInvoiceAdmin(admin.ModelAdmin):
#     list_display = (
#         "invoice_number",
#         "invoice_date",
#         "customer",
#         "sales_order",
#         "status",
#         "display_grand_total",
#         "amount_received",
#         "display_balance",
#     )

#     list_filter = (
#         "status",
#         "invoice_date",
#     )

#     search_fields = (
#         "invoice_number",
#         "customer__company_name",
#         "sales_order__order_number",
#     )

#     readonly_fields = (
#         "invoice_number",
#         "issued_at",
#         "created_at",
#         "updated_at",
#         "display_subtotal",
#         "display_total_tax",
#         "display_grand_total",
#         "display_balance",
#     )

#     inlines = [SalesInvoiceItemInline]

#     fieldsets = (
#         (
#             "Invoice Details",
#             {
#                 "fields": (
#                     "invoice_number",
#                     "invoice_date",
#                     "due_date",
#                     "customer",
#                     "sales_order",
#                     "delivery_challan",
#                 )
#             },
#         ),
#         (
#             "Invoice Amount",
#             {
#                 "fields": (
#                     "display_subtotal",
#                     "display_total_tax",
#                     "display_grand_total",
#                 )
#             },
#         ),
#         (
#             "Payment Details",
#             {
#                 "fields": (
#                     "status",
#                     "amount_received",
#                     "display_balance",
#                     "payment_remarks",
#                 )
#             },
#         ),
#         (
#             "Remarks",
#             {
#                 "fields": (
#                     "remarks",
#                 )
#             },
#         ),
#         (
#             "System Information",
#             {
#                 "fields": (
#                     "created_by",
#                     "issued_at",
#                     "created_at",
#                     "updated_at",
#                 )
#             },
#         ),
#     )

#     ordering = ("-invoice_date",)
#     list_per_page = 25

#     @admin.display(description="Subtotal")
#     def display_subtotal(self, obj):
#         return obj.subtotal if obj else "—"

#     @admin.display(description="Total Tax")
#     def display_total_tax(self, obj):
#         return obj.total_tax if obj else "—"

#     @admin.display(description="Grand Total")
#     def display_grand_total(self, obj):
#         return obj.grand_total if obj else "—"

#     @admin.display(description="Balance")
#     def display_balance(self, obj):
#         return obj.balance_amount if obj else "—"


# # ============================================================
# # SALES ORDER ITEM ADMIN
# # ============================================================

# @admin.register(SalesOrderItem)
# class SalesOrderItemAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "sales_order",
#         "product",
#         "quantity",
#         "uom",
#         "rate",
#         "discount_percent",
#         "gst_percent",
#     )

#     list_filter = (
#         "sales_order__status",
#         "product__material_type",
#     )

#     search_fields = (
#         "sales_order__order_number",
#         "product__code",
#         "product__name",
#     )

#     list_select_related = (
#         "sales_order",
#         "product",
#     )


# # ============================================================
# # DELIVERY CHALLAN ITEM ADMIN
# # ============================================================

# @admin.register(DeliveryChallanItem)
# class DeliveryChallanItemAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "delivery_challan",
#         "sales_order_item",
#         "product",
#         "quantity",
#         "uom",
#         "batch_lot_number",
#     )

#     list_filter = (
#         "delivery_challan__status",
#         "delivery_challan__warehouse",
#     )

#     search_fields = (
#         "delivery_challan__challan_number",
#         "product__code",
#         "product__name",
#         "batch_lot_number",
#     )

#     list_select_related = (
#         "delivery_challan",
#         "sales_order_item",
#         "product",
#     )


# # ============================================================
# # SALES INVOICE ITEM ADMIN
# # ============================================================

# @admin.register(SalesInvoiceItem)
# class SalesInvoiceItemAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "sales_invoice",
#         "sales_order_item",
#         "product",
#         "quantity",
#         "uom",
#         "rate",
#         "gst_percent",
#     )

#     list_filter = (
#         "sales_invoice__status",
#     )

#     search_fields = (
#         "sales_invoice__invoice_number",
#         "product__code",
#         "product__name",
#     )

#     list_select_related = (
#         "sales_invoice",
#         "sales_order_item",
#         "product",
#     )













# sales/admin.py

from django.contrib import admin

from .models import (
    Customer,
    SalesOrder,
    SalesOrderItem,
    StockReservation,
    DeliveryChallan,
    DeliveryChallanItem,
    SalesInvoice,
    SalesInvoiceItem,
    DeliveryOrder,
    DeliveryOrderItem,
)


# ============================================================
# CUSTOMER
# ============================================================

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("customer_code", "company_name", "contact_person", "mobile", "gstin", "status")
    list_filter = ("status", "billing_state")
    search_fields = ("customer_code", "company_name", "contact_person", "mobile", "email", "gstin")
    readonly_fields = ("customer_code", "created_at", "updated_at")
    ordering = ("company_name",)
    list_per_page = 25


# ============================================================
# SALES ORDER
# ============================================================

class SalesOrderItemInline(admin.TabularInline):
    model = SalesOrderItem
    extra = 0
    show_change_link = True
    fields = ("product", "description", "quantity", "uom", "rate", "discount_percent", "gst_percent")


@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "order_date", "customer", "warehouse", "status", "created_at")
    list_filter = ("status", "warehouse", "tax_type", "order_date")
    search_fields = ("order_number", "customer__company_name", "customer_reference")
    readonly_fields = ("order_number", "approved_at", "created_at", "updated_at")
    inlines = [SalesOrderItemInline]
    ordering = ("-order_date",)
    list_per_page = 25


@admin.register(SalesOrderItem)
class SalesOrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "sales_order", "product", "quantity", "uom", "rate", "gst_percent")
    list_filter = ("sales_order__status",)
    search_fields = ("sales_order__order_number", "product__code", "product__name")
    list_select_related = ("sales_order", "product")


# ============================================================
# STOCK RESERVATION
# ============================================================

@admin.register(StockReservation)
class StockReservationAdmin(admin.ModelAdmin):
    list_display = ("id", "sales_order_item", "warehouse_stock", "reserved_quantity", "dispatched_quantity", "status")
    list_filter = ("status", "warehouse_stock__warehouse")
    search_fields = ("sales_order_item__sales_order__order_number", "sales_order_item__product__code")
    readonly_fields = ("created_at", "updated_at")


# ============================================================
# DELIVERY CHALLAN
# ============================================================

class DeliveryChallanItemInline(admin.TabularInline):
    model = DeliveryChallanItem
    extra = 0
    show_change_link = True
    fields = ("sales_order_item", "product", "quantity", "uom", "batch_lot_number", "remarks")


@admin.register(DeliveryChallan)
class DeliveryChallanAdmin(admin.ModelAdmin):
    list_display = ("challan_number", "challan_date", "sales_order", "customer", "warehouse", "status")
    list_filter = ("status", "warehouse", "challan_date")
    search_fields = ("challan_number", "sales_order__order_number", "customer__company_name", "vehicle_number")
    readonly_fields = ("challan_number", "dispatched_by", "dispatched_at", "created_at", "updated_at")
    inlines = [DeliveryChallanItemInline]
    ordering = ("-challan_date",)
    list_per_page = 25


@admin.register(DeliveryChallanItem)
class DeliveryChallanItemAdmin(admin.ModelAdmin):
    list_display = ("id", "delivery_challan", "sales_order_item", "product", "quantity", "uom", "batch_lot_number")
    list_filter = ("delivery_challan__status", "delivery_challan__warehouse")
    search_fields = ("delivery_challan__challan_number", "product__code", "product__name")
    list_select_related = ("delivery_challan", "sales_order_item", "product")


# ============================================================
# SALES INVOICE
# ============================================================

class SalesInvoiceItemInline(admin.TabularInline):
    model = SalesInvoiceItem
    extra = 0
    show_change_link = True
    fields = ("sales_order_item", "product", "description", "quantity", "uom", "rate", "discount_percent", "gst_percent")


@admin.register(SalesInvoice)
class SalesInvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "invoice_date", "customer", "sales_order", "status", "amount_received")
    list_filter = ("status", "invoice_date")
    search_fields = ("invoice_number", "customer__company_name", "sales_order__order_number")
    readonly_fields = ("invoice_number", "issued_at", "created_at", "updated_at")
    inlines = [SalesInvoiceItemInline]
    ordering = ("-invoice_date",)
    list_per_page = 25


@admin.register(SalesInvoiceItem)
class SalesInvoiceItemAdmin(admin.ModelAdmin):
    list_display = ("id", "sales_invoice", "sales_order_item", "product", "quantity", "uom", "rate", "gst_percent")
    list_filter = ("sales_invoice__status",)
    search_fields = ("sales_invoice__invoice_number", "product__code", "product__name")
    list_select_related = ("sales_invoice", "sales_order_item", "product")


# ============================================================
# DELIVERY ORDER (DO) — new standalone
# ============================================================

class DeliveryOrderItemInline(admin.TabularInline):
    model = DeliveryOrderItem
    extra = 0
    show_change_link = True
    fields = ("product", "description", "quantity", "uom", "rate", "discount_percent", "gst_percent", "batch_lot_number", "remarks")


@admin.register(DeliveryOrder)
class DeliveryOrderAdmin(admin.ModelAdmin):
    list_display = ("do_number", "do_date", "customer", "warehouse", "status", "vehicle_number", "dispatched_at")
    list_filter = ("status", "warehouse", "do_date")
    search_fields = ("do_number", "customer__company_name", "customer_reference", "vehicle_number", "invoice_number", "eway_bill_number")
    readonly_fields = ("do_number", "created_by", "created_at", "updated_at", "dispatched_by", "dispatched_at")
    inlines = [DeliveryOrderItemInline]

    fieldsets = (
        ("Basic Details", {
            "fields": ("do_number", "do_date", "customer", "warehouse", "status")
        }),
        ("References", {
            "fields": ("customer_reference", "expected_delivery_date", "tax_type")
        }),
        ("Warehouse Dispatch Details", {
            "fields": ("batch_lot_number", "vehicle_number", "transporter_name", "gr_number",
                       "freight_charges", "invoice_number", "eway_bill_number")
        }),
        ("Notes", {
            "fields": ("remarks", "internal_notes", "dispatch_remarks")
        }),
        ("Audit", {
            "fields": ("created_by", "created_at", "updated_at", "dispatched_by", "dispatched_at")
        }),
    )


@admin.register(DeliveryOrderItem)
class DeliveryOrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "delivery_order", "product", "quantity", "uom", "rate", "gst_percent", "batch_lot_number")
    list_filter = ("delivery_order__status", "delivery_order__warehouse")
    search_fields = ("delivery_order__do_number", "product__code", "product__name", "batch_lot_number")
    list_select_related = ("delivery_order", "product")