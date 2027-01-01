# # from django.contrib import admin

# # # Register your models here.











# from django.contrib import admin

# from .models import (
#     Supplier,
#     Department,
#     GoodsReceipt,
#     GoodsReceiptItem,
#     GoodsReceiptInvoice,
#     GoodsReceiptInvoiceAllocation,
#     DepartmentStock,
# )


# @admin.register(Supplier)
# class SupplierAdmin(admin.ModelAdmin):
#     list_display = ("supplier_code", "name", "is_active", "created_at")
#     search_fields = ("supplier_code", "name", "gstin", "phone", "email")
#     list_filter = ("is_active",)


# @admin.register(Department)
# class DepartmentAdmin(admin.ModelAdmin):
#     list_display = ("code", "name", "is_active")
#     search_fields = ("code", "name")
#     list_filter = ("is_active",)


# class GoodsReceiptItemInline(admin.TabularInline):
#     model = GoodsReceiptItem
#     extra = 0
#     fields = (
#         "product", "department", "batch_lot_number",
#         "received_quantity", "accepted_quantity",
#         "rejected_quantity", "deviation_quantity",
#         "material_status", "quality_status",
#     )


# @admin.register(GoodsReceipt)
# class GoodsReceiptAdmin(admin.ModelAdmin):
#     list_display = (
#         "grn_number", "grn_date", "supplier", "warehouse",
#         "status", "posted_at",
#     )
#     search_fields = ("grn_number", "supplier__name", "po_number")
#     list_filter = ("status", "warehouse")
#     inlines = [GoodsReceiptItemInline]


# @admin.register(GoodsReceiptInvoice)
# class GoodsReceiptInvoiceAdmin(admin.ModelAdmin):
#     list_display = (
#         "invoice_number", "invoice_date", "supplier", "receipt",
#     )
#     search_fields = ("invoice_number", "supplier__name")
#     list_filter = ("invoice_date",)


# @admin.register(GoodsReceiptInvoiceAllocation)
# class GoodsReceiptInvoiceAllocationAdmin(admin.ModelAdmin):
#     list_display = ("invoice", "grn_item", "billed_quantity")
#     search_fields = ("invoice__invoice_number",)


# @admin.register(DepartmentStock)
# class DepartmentStockAdmin(admin.ModelAdmin):
#     list_display = (
#         "product", "warehouse", "department",
#         "received_quantity", "qc_hold_quantity",
#         "rejected_quantity", "available_quantity",
#     )
#     list_filter = ("warehouse", "department")
#     search_fields = ("product__code", "product__name")
#     readonly_fields = ("updated_at",)


    













from django.contrib import admin

from .models import (
    Supplier,
    Department,
    GoodsReceipt,
    GoodsReceiptItem,
    GoodsReceiptInvoice,
    GoodsReceiptInvoiceAllocation,
    DepartmentStock,
    PurchaseOrder,
    PurchaseOrderItem,
)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("supplier_code", "name", "is_active", "created_at")
    search_fields = ("supplier_code", "name", "gstin", "phone", "email")
    list_filter = ("is_active",)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "is_active")
    search_fields = ("code", "name")
    list_filter = ("is_active",)


# ==========================================================
# PURCHASE ORDER ADMIN
# ==========================================================

class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 0
    fields = (
        "product", "grade", "quantity", "uom",
        "price", "amount", "received_quantity",
    )
    readonly_fields = ("amount", "received_quantity")


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = (
        "po_number", "po_date", "supplier", "warehouse",
        "status", "expected_delivery_date",
    )
    search_fields = ("po_number", "supplier__name")
    list_filter = ("status", "warehouse")
    inlines = [PurchaseOrderItemInline]


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "purchase_order", "product", "grade",
        "quantity", "uom", "price", "amount",
        "received_quantity",
    )
    search_fields = (
        "purchase_order__po_number",
        "product__code",
        "product__name",
        "grade",
    )
    readonly_fields = ("amount",)


# ==========================================================
# GRN ADMIN
# ==========================================================

class GoodsReceiptItemInline(admin.TabularInline):
    model = GoodsReceiptItem
    extra = 0
    fields = (
        "product", "grade", "batch_lot_number",
        "rate", "amount",
        "received_quantity", "accepted_quantity",
        "rejected_quantity", "deviation_quantity",
        "material_status", "quality_status",
    )
    readonly_fields = ("amount",)


@admin.register(GoodsReceipt)
class GoodsReceiptAdmin(admin.ModelAdmin):
    list_display = (
        "grn_number", "grn_date", "supplier", "warehouse",
        "status", "posted_at",
    )
    search_fields = ("grn_number", "supplier__name", "po_number")
    list_filter = ("status", "warehouse")
    inlines = [GoodsReceiptItemInline]


@admin.register(GoodsReceiptInvoice)
class GoodsReceiptInvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number", "invoice_date", "supplier", "receipt",
    )
    search_fields = ("invoice_number", "supplier__name")
    list_filter = ("invoice_date",)


@admin.register(GoodsReceiptInvoiceAllocation)
class GoodsReceiptInvoiceAllocationAdmin(admin.ModelAdmin):
    list_display = ("invoice", "grn_item", "billed_quantity")
    search_fields = ("invoice__invoice_number",)


@admin.register(DepartmentStock)
class DepartmentStockAdmin(admin.ModelAdmin):
    list_display = (
        "product", "warehouse", "department",
        "received_quantity", "qc_hold_quantity",
        "rejected_quantity", "available_quantity",
    )
    list_filter = ("warehouse", "department")
    search_fields = ("product__code", "product__name")
    readonly_fields = ("updated_at",)