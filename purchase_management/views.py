



# # # # # import logging
# # # # # from decimal import Decimal
# # # # # from uuid import uuid4

# # # # # from django.contrib import messages
# # # # # from django.contrib.auth.decorators import login_required
# # # # # from django.core.exceptions import ValidationError
# # # # # from django.db import IntegrityError, transaction
# # # # # from django.db.models import Q
# # # # # from django.shortcuts import get_object_or_404, redirect, render
# # # # # from django.utils import timezone
# # # # # from django.views.decorators.http import require_POST

# # # # # from products.models import WarehouseStock, StockMovement



# # # # # from accounts.permissions import (
# # # # #     role_required,
# # # # #     CAN_MANAGE_SUPPLIERS, CAN_MANAGE_PO, CAN_CREATE_GRN,
# # # # #     CAN_POST_GRN, CAN_UPDATE_QUALITY, CAN_UPDATE_BILLING,
# # # # #     CAN_VIEW_BILLING, CAN_VIEW_DASHBOARD, warehouse_access_required,
# # # # # )





# # # # # from .models import (
# # # # #     Supplier,
# # # # #     GoodsReceipt,
# # # # #     GoodsReceiptItem,
# # # # #     GoodsReceiptInvoice,
# # # # #     GoodsReceiptInvoiceAllocation,
# # # # #     DepartmentStock,
# # # # #     PurchaseOrder,
# # # # #     PurchaseOrderItem,
# # # # # )

# # # # # from .forms import (
# # # # #     SupplierForm,
# # # # #     GoodsReceiptForm,
# # # # #     GoodsReceiptItemFormSet,
# # # # #     BillingUpdateForm,
# # # # #     PurchaseOrderForm,
# # # # #     PurchaseOrderItemFormSet,
# # # # #     GoodsReceiptTransportForm,
# # # # # )


# # # # # logger = logging.getLogger(__name__)

# # # # # ZERO = Decimal("0.000")

# # # # # BILLING_CHOICES = {"BILL", "UNBILLED"}
# # # # # QUALITY_CHOICES = {"ACCEPTED", "REJECTED", "DEVIATION"}


# # # # # # ============================================================
# # # # # # COMMON HELPERS
# # # # # # ============================================================

# # # # # def generate_grn_number():
# # # # #     return (
# # # # #         f"AVG-GRN-{timezone.localdate():%Y%m}-"
# # # # #         f"{uuid4().hex[:8].upper()}"
# # # # #     )


# # # # # def generate_po_number():
# # # # #     return (
# # # # #         f"AVG-PO-{timezone.localdate():%Y%m}-"
# # # # #         f"{uuid4().hex[:8].upper()}"
# # # # #     )


# # # # # def generate_supplier_code():
# # # # #     for _ in range(10):
# # # # #         code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# # # # #         if not Supplier.objects.filter(supplier_code=code).exists():
# # # # #             return code

# # # # #     raise ValidationError(
# # # # #         "Unable to generate a unique supplier code. Please try again."
# # # # #     )


# # # # # def validation_error_text(exc):
# # # # #     if hasattr(exc, "messages"):
# # # # #         return "; ".join(str(message) for message in exc.messages)
# # # # #     return str(exc)


# # # # # def get_grn_queryset():
# # # # #     return (
# # # # #         GoodsReceipt.objects
# # # # #         .select_related("supplier")
# # # # #         .prefetch_related("items", "items__product")
# # # # #     )


# # # # # def get_quality_pending_items(grn):
# # # # #     return (
# # # # #         grn.items
# # # # #         .filter(deviation_quantity__gt=ZERO)
# # # # #         .filter(
# # # # #             Q(quality_updated_at__isnull=True)
# # # # #             | Q(quality_status__in=["PENDING", "DEVIATION"])
# # # # #         )
# # # # #         .select_related("product")
# # # # #         .order_by("id")
# # # # #     )


# # # # # def get_quality_summary(items):
# # # # #     summary = {
# # # # #         "has_deviation": False,
# # # # #         "pending_count": 0,
# # # # #         "pending_quantity": ZERO,
# # # # #         "accepted_quantity": ZERO,
# # # # #         "rejected_quantity": ZERO,
# # # # #         "deviation_quantity": ZERO,
# # # # #         "quality_label": "Not Required",
# # # # #     }

# # # # #     for item in items:
# # # # #         quantity = item.deviation_quantity or ZERO

# # # # #         if quantity <= ZERO:
# # # # #             continue

# # # # #         summary["has_deviation"] = True

# # # # #         if (
# # # # #             item.quality_updated_at is None
# # # # #             or item.quality_status in {"PENDING", "DEVIATION"}
# # # # #         ):
# # # # #             summary["pending_count"] += 1
# # # # #             summary["pending_quantity"] += quantity
# # # # #         elif item.quality_status == "ACCEPTED":
# # # # #             summary["accepted_quantity"] += quantity
# # # # #         elif item.quality_status == "REJECTED":
# # # # #             summary["rejected_quantity"] += quantity

# # # # #     if summary["pending_count"]:
# # # # #         summary["quality_label"] = "Pending"
# # # # #     elif summary["has_deviation"]:
# # # # #         summary["quality_label"] = "Completed"

# # # # #     return summary


# # # # # def get_item_quality_display(item):
# # # # #     deviation = item.deviation_quantity or ZERO

# # # # #     if deviation <= ZERO:
# # # # #         return "Not Required", "NOT_REQUIRED"

# # # # #     if (
# # # # #         item.quality_updated_at is None
# # # # #         or item.quality_status in {"PENDING", "DEVIATION"}
# # # # #     ):
# # # # #         return "Pending", "PENDING"

# # # # #     labels = {"ACCEPTED": "Accepted", "REJECTED": "Rejected"}

# # # # #     return (
# # # # #         labels.get(item.quality_status, "Pending"),
# # # # #         item.quality_status,
# # # # #     )


# # # # # def calculate_grn_totals(items):
# # # # #     totals = {
# # # # #         "received": ZERO,
# # # # #         "accepted": ZERO,
# # # # #         "rejected": ZERO,
# # # # #         "deviation": ZERO,
# # # # #         "billed": ZERO,
# # # # #         "unbilled": ZERO,
# # # # #     }

# # # # #     for item in items:
# # # # #         totals["received"] += item.received_quantity or ZERO
# # # # #         totals["accepted"] += item.accepted_quantity or ZERO
# # # # #         totals["rejected"] += item.rejected_quantity or ZERO
# # # # #         totals["deviation"] += item.deviation_quantity or ZERO
# # # # #         totals["billed"] += item.billed_quantity or ZERO

# # # # #     totals["unbilled"] = max(
# # # # #         ZERO,
# # # # #         totals["received"] - totals["billed"],
# # # # #     )

# # # # #     return totals


# # # # # def calculate_billing_status(received, billed):
# # # # #     if received <= ZERO or billed <= ZERO:
# # # # #         return "UNBILLED"

# # # # #     if billed >= received:
# # # # #         return "FULLY_BILLED"

# # # # #     return "PARTIALLY_BILLED"


# # # # # # ============================================================
# # # # # # GLOBAL GRN BILLING
# # # # # # ============================================================

# # # # # def get_global_billing_data(request, grn=None):
# # # # #     if request.method == "POST":
# # # # #         billing_option = request.POST.get(
# # # # #             "billing_option", "UNBILLED"
# # # # #         ).strip().upper()

# # # # #         invoice_number = request.POST.get(
# # # # #             "invoice_number", ""
# # # # #         ).strip()

# # # # #         invoice_date = request.POST.get(
# # # # #             "invoice_date", ""
# # # # #         ).strip()

# # # # #         return {
# # # # #             "billing_option": billing_option,
# # # # #             "invoice_number": invoice_number,
# # # # #             "invoice_date": invoice_date,
# # # # #         }

# # # # #     data = {
# # # # #         "billing_option": "UNBILLED",
# # # # #         "invoice_number": "",
# # # # #         "invoice_date": "",
# # # # #     }

# # # # #     if grn is None:
# # # # #         return data

# # # # #     items = list(grn.items.all())

# # # # #     if not items:
# # # # #         return data

# # # # #     options = {item.billing_option for item in items}

# # # # #     if options == {"BILL"}:
# # # # #         data["billing_option"] = "BILL"
# # # # #     elif options == {"UNBILLED"}:
# # # # #         data["billing_option"] = "UNBILLED"
# # # # #     else:
# # # # #         data["billing_option"] = "UNBILLED"

# # # # #     invoice = (
# # # # #         grn.invoices
# # # # #         .order_by("-invoice_date", "-id")
# # # # #         .first()
# # # # #     )

# # # # #     if invoice:
# # # # #         data["invoice_number"] = invoice.invoice_number
# # # # #         data["invoice_date"] = invoice.invoice_date.isoformat()

# # # # #     return data


# # # # # def parse_global_billing_data(data):
# # # # #     option = data.get("billing_option", "UNBILLED")
# # # # #     invoice_number = data.get("invoice_number", "").strip()
# # # # #     invoice_date_raw = data.get("invoice_date", "").strip()

# # # # #     if option not in BILLING_CHOICES:
# # # # #         raise ValidationError(
# # # # #             "Please select a valid Bill / Unbilled option."
# # # # #         )

# # # # #     if option == "UNBILLED":
# # # # #         return {
# # # # #             "billing_option": "UNBILLED",
# # # # #             "invoice_number": "",
# # # # #             "invoice_date": None,
# # # # #         }

# # # # #     if not invoice_number:
# # # # #         raise ValidationError(
# # # # #             "Invoice number is required when Bill is selected."
# # # # #         )

# # # # #     if not invoice_date_raw:
# # # # #         raise ValidationError(
# # # # #             "Invoice date is required when Bill is selected."
# # # # #         )

# # # # #     try:
# # # # #         invoice_date = timezone.datetime.strptime(
# # # # #             invoice_date_raw, "%Y-%m-%d"
# # # # #         ).date()
# # # # #     except (ValueError, TypeError):
# # # # #         raise ValidationError("Please enter a valid invoice date.")

# # # # #     if len(invoice_number) > 100:
# # # # #         raise ValidationError(
# # # # #             "Invoice number cannot exceed 100 characters."
# # # # #         )

# # # # #     return {
# # # # #         "billing_option": "BILL",
# # # # #         "invoice_number": invoice_number,
# # # # #         "invoice_date": invoice_date,
# # # # #     }


# # # # # def apply_global_grn_billing(grn, billing_data, user=None):
# # # # #     data = parse_global_billing_data(billing_data)

# # # # #     items = list(
# # # # #         grn.items.select_related("product").order_by("id")
# # # # #     )

# # # # #     if not items:
# # # # #         raise ValidationError(
# # # # #             "Add at least one material before saving billing details."
# # # # #         )

# # # # #     if data["billing_option"] == "UNBILLED":

# # # # #         item_ids = [item.pk for item in items]

# # # # #         GoodsReceiptInvoiceAllocation.objects.filter(
# # # # #             grn_item_id__in=item_ids,
# # # # #         ).delete()

# # # # #         for item in items:
# # # # #             item.billing_option = "UNBILLED"
# # # # #             item.billed_quantity = ZERO
# # # # #             item.invoice_number = ""
# # # # #             item.invoice_date = None

# # # # #             item.save(update_fields=[
# # # # #                 "billing_option",
# # # # #                 "billed_quantity",
# # # # #                 "invoice_number",
# # # # #                 "invoice_date",
# # # # #             ])

# # # # #         return

# # # # #     invoice, created = (
# # # # #         GoodsReceiptInvoice.objects
# # # # #         .select_for_update()
# # # # #         .get_or_create(
# # # # #             supplier=grn.supplier,
# # # # #             invoice_number=data["invoice_number"],
# # # # #             defaults={
# # # # #                 "receipt": grn,
# # # # #                 "invoice_date": data["invoice_date"],
# # # # #                 "created_by": (
# # # # #                     user if user and user.is_authenticated else None
# # # # #                 ),
# # # # #             },
# # # # #         )
# # # # #     )

# # # # #     if invoice.receipt_id != grn.pk:
# # # # #         raise ValidationError(
# # # # #             "This supplier invoice number is already linked "
# # # # #             "to another GRN. Please use the correct invoice number."
# # # # #         )

# # # # #     if not created:
# # # # #         invoice.invoice_date = data["invoice_date"]
# # # # #         invoice.save(update_fields=["invoice_date"])

# # # # #     item_ids = [item.pk for item in items]

# # # # #     GoodsReceiptInvoiceAllocation.objects.filter(
# # # # #         grn_item_id__in=item_ids,
# # # # #     ).exclude(invoice=invoice).delete()

# # # # #     for item in items:
# # # # #         billed_quantity = item.received_quantity or ZERO

# # # # #         if billed_quantity <= ZERO:
# # # # #             continue

# # # # #         item.billing_option = "BILL"
# # # # #         item.billed_quantity = billed_quantity
# # # # #         item.invoice_number = invoice.invoice_number
# # # # #         item.invoice_date = invoice.invoice_date

# # # # #         item.save(update_fields=[
# # # # #             "billing_option",
# # # # #             "billed_quantity",
# # # # #             "invoice_number",
# # # # #             "invoice_date",
# # # # #         ])

# # # # #         GoodsReceiptInvoiceAllocation.objects.update_or_create(
# # # # #             invoice=invoice,
# # # # #             grn_item=item,
# # # # #             defaults={
# # # # #                 "billed_quantity": billed_quantity,
# # # # #                 "remarks": "Global GRN invoice allocation",
# # # # #             },
# # # # #         )


# # # # # def sync_posted_item_invoice_allocation(item):
# # # # #     item = (
# # # # #         GoodsReceiptItem.objects
# # # # #         .select_related("receipt", "receipt__supplier")
# # # # #         .get(pk=item.pk)
# # # # #     )

# # # # #     if item.receipt.status != "POSTED":
# # # # #         raise ValidationError(
# # # # #             "Invoice allocation is available only for posted GRNs."
# # # # #         )

# # # # #     allocations = GoodsReceiptInvoiceAllocation.objects.filter(
# # # # #         grn_item=item,
# # # # #     )

# # # # #     if item.billing_option == "UNBILLED" or item.billed_quantity <= ZERO:
# # # # #         allocations.delete()
# # # # #         return

# # # # #     if not item.invoice_number or not item.invoice_date:
# # # # #         raise ValidationError(
# # # # #             "Invoice number and date are required for billed materials."
# # # # #         )

# # # # #     invoice, created = (
# # # # #         GoodsReceiptInvoice.objects
# # # # #         .select_for_update()
# # # # #         .get_or_create(
# # # # #             supplier=item.receipt.supplier,
# # # # #             invoice_number=item.invoice_number,
# # # # #             defaults={
# # # # #                 "receipt": item.receipt,
# # # # #                 "invoice_date": item.invoice_date,
# # # # #             },
# # # # #         )
# # # # #     )

# # # # #     if invoice.receipt_id != item.receipt_id:
# # # # #         raise ValidationError(
# # # # #             "This supplier invoice is already linked to another GRN."
# # # # #         )

# # # # #     if not created and invoice.invoice_date != item.invoice_date:
# # # # #         invoice.invoice_date = item.invoice_date
# # # # #         invoice.save(update_fields=["invoice_date"])

# # # # #     allocations.exclude(invoice=invoice).delete()

# # # # #     GoodsReceiptInvoiceAllocation.objects.update_or_create(
# # # # #         invoice=invoice,
# # # # #         grn_item=item,
# # # # #         defaults={
# # # # #             "billed_quantity": item.billed_quantity,
# # # # #             "remarks": "Billing register allocation",
# # # # #         },
# # # # #     )


# # # # # # ============================================================
# # # # # # STOCK / QUALITY HELPERS
# # # # # # ============================================================

# # # # # def update_stock_after_quality_decision(grn, item, quality_status):
# # # # #     quantity = item.deviation_quantity or ZERO

# # # # #     if quantity <= ZERO:
# # # # #         raise ValidationError(
# # # # #             "This material has no deviation quantity."
# # # # #         )

# # # # #     if quality_status not in QUALITY_CHOICES:
# # # # #         raise ValidationError("Invalid quality decision.")

# # # # #     if quality_status == "DEVIATION":
# # # # #         return

# # # # #     stock = (
# # # # #         WarehouseStock.objects
# # # # #         .select_for_update()
# # # # #         .filter(
# # # # #             product_id=item.product_id,
# # # # #             warehouse=grn.warehouse,
# # # # #         )
# # # # #         .first()
# # # # #     )

# # # # #     if stock is None:
# # # # #         raise ValidationError(
# # # # #             "Warehouse stock record was not found."
# # # # #         )

# # # # #     if stock.qc_hold_quantity < quantity:
# # # # #         raise ValidationError(
# # # # #             "QC hold quantity is less than the GRN deviation quantity. "
# # # # #             "Please reconcile the stock ledger."
# # # # #         )

# # # # #     stock.qc_hold_quantity -= quantity
# # # # #     stock.save(update_fields=["qc_hold_quantity", "updated_at"])

# # # # #     if quality_status == "REJECTED":
# # # # #         StockMovement.objects.create(
# # # # #             warehouse_stock=stock,
# # # # #             movement_type="ADJUSTMENT_OUT",
# # # # #             quantity=quantity,
# # # # #             reference=grn.grn_number,
# # # # #             notes=(
# # # # #                 f"Rejected deviation material; GRN {grn.grn_number}; "
# # # # #                 f"Product {item.product.code}"
# # # # #             )[:250],
# # # # #         )


# # # # # # ============================================================
# # # # # # PURCHASE DASHBOARD
# # # # # # ============================================================

# # # # # @login_required
# # # # # def dashboard(request):
# # # # #     context = {
# # # # #         "active_suppliers": Supplier.objects.filter(is_active=True).count(),
# # # # #         "total_supplier_count": Supplier.objects.count(),
# # # # #         "total_grns": GoodsReceipt.objects.count(),
# # # # #         "draft_grns": GoodsReceipt.objects.filter(status="DRAFT").count(),
# # # # #         "posted_grns": GoodsReceipt.objects.filter(status="POSTED").count(),
# # # # #         "cancelled_grns": GoodsReceipt.objects.filter(status="CANCELLED").count(),
# # # # #         "recent_grns": (
# # # # #             GoodsReceipt.objects
# # # # #             .select_related("supplier")
# # # # #             .order_by("-grn_date", "-id")[:10]
# # # # #         ),
# # # # #         "total_pos": PurchaseOrder.objects.count(),
# # # # #         "open_pos": PurchaseOrder.objects.filter(status="OPEN").count(),
# # # # #         "recent_pos": (
# # # # #             PurchaseOrder.objects
# # # # #             .select_related("supplier")
# # # # #             .order_by("-po_date", "-id")[:10]
# # # # #         ),
# # # # #         "can_create_grn": True,
# # # # #         "can_add_supplier": True,
# # # # #         "can_create_po": True,
# # # # #     }

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/dashboard.html",
# # # # #         context,
# # # # #     )


# # # # # # ============================================================
# # # # # # SUPPLIER REGISTER
# # # # # # ============================================================

# # # # # @login_required
# # # # # def supplier_list(request):
# # # # #     search = request.GET.get("q", "").strip()

# # # # #     suppliers = Supplier.objects.all().order_by("name")

# # # # #     if search:
# # # # #         suppliers = suppliers.filter(
# # # # #             Q(supplier_code__icontains=search)
# # # # #             | Q(name__icontains=search)
# # # # #             | Q(gstin__icontains=search)
# # # # #             | Q(phone__icontains=search)
# # # # #             | Q(email__icontains=search)
# # # # #             | Q(city__icontains=search)
# # # # #         )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/supplier_list.html",
# # # # #         {"suppliers": suppliers, "search": search},
# # # # #     )


# # # # # # ============================================================
# # # # # # ADD SUPPLIER
# # # # # # ============================================================

# # # # # @login_required
# # # # # def supplier_create(request):
# # # # #     form = SupplierForm(request.POST or None)

# # # # #     if request.method == "POST" and form.is_valid():
# # # # #         try:
# # # # #             with transaction.atomic():
# # # # #                 supplier = form.save(commit=False)

# # # # #                 if not supplier.supplier_code:
# # # # #                     supplier.supplier_code = generate_supplier_code()

# # # # #                 supplier.is_active = True
# # # # #                 supplier.full_clean()
# # # # #                 supplier.save()

# # # # #             messages.success(
# # # # #                 request,
# # # # #                 (
# # # # #                     f"Supplier {supplier.name} created successfully. "
# # # # #                     f"Supplier Code: {supplier.supplier_code}"
# # # # #                 ),
# # # # #             )

# # # # #             return redirect("purchase_management:supplier_list")

# # # # #         except IntegrityError:
# # # # #             logger.exception("Supplier creation integrity error")
# # # # #             messages.error(
# # # # #                 request,
# # # # #                 "Supplier code already exists. Please try again.",
# # # # #             )

# # # # #         except ValidationError as exc:
# # # # #             messages.error(request, validation_error_text(exc))

# # # # #         except Exception:
# # # # #             logger.exception("Supplier creation failed")
# # # # #             messages.error(
# # # # #                 request,
# # # # #                 "Unable to create supplier. Please try again.",
# # # # #             )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/supplier_form.html",
# # # # #         {
# # # # #             "form": form,
# # # # #             "title": "Add Supplier",
# # # # #             "supplier": None,
# # # # #         },
# # # # #     )


# # # # # # ============================================================
# # # # # # PO REGISTER (Head Office)
# # # # # # ============================================================

# # # # # @login_required
# # # # # def po_list(request):
# # # # #     pos = (
# # # # #         PurchaseOrder.objects
# # # # #         .select_related("supplier")
# # # # #         .prefetch_related("items", "items__product")
# # # # #         .order_by("-po_date", "-id")
# # # # #     )

# # # # #     search = request.GET.get("q", "").strip()
# # # # #     status = request.GET.get("status", "").strip()

# # # # #     if search:
# # # # #         pos = pos.filter(
# # # # #             Q(po_number__icontains=search)
# # # # #             | Q(supplier__name__icontains=search)
# # # # #             | Q(supplier__supplier_code__icontains=search)
# # # # #             | Q(items__product__code__icontains=search)
# # # # #             | Q(items__product__name__icontains=search)
# # # # #             | Q(items__grade__icontains=search)
# # # # #         ).distinct()

# # # # #     if status in {"DRAFT", "OPEN", "PARTIAL", "COMPLETED", "CANCELLED"}:
# # # # #         pos = pos.filter(status=status)

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/po_list.html",
# # # # #         {
# # # # #             "pos": pos,
# # # # #             "search": search,
# # # # #             "selected_status": status,
# # # # #         },
# # # # #     )


# # # # # @login_required
# # # # # def po_create(request):
# # # # #     po = PurchaseOrder()

# # # # #     form = PurchaseOrderForm(request.POST or None, instance=po)
# # # # #     formset = PurchaseOrderItemFormSet(
# # # # #         request.POST or None, instance=po, prefix="items",
# # # # #     )

# # # # #     if request.method == "POST":
# # # # #         if form.is_valid() and formset.is_valid():
# # # # #             try:
# # # # #                 with transaction.atomic():
# # # # #                     po = form.save(commit=False)

# # # # #                     if not po.po_number:
# # # # #                         po.po_number = generate_po_number()

# # # # #                     if not po.created_by_id:
# # # # #                         po.created_by = request.user

# # # # #                     if po.status == "DRAFT":
# # # # #                         po.status = "OPEN"

# # # # #                     po.full_clean()
# # # # #                     po.save()

# # # # #                     formset.instance = po
# # # # #                     formset.save()

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     f"Purchase Order {po.po_number} saved successfully.",
# # # # #                 )
# # # # #                 return redirect("purchase_management:po_list")

# # # # #             except ValidationError as exc:
# # # # #                 messages.error(request, validation_error_text(exc))
# # # # #             except IntegrityError:
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "PO number already exists. Please try again.",
# # # # #                 )
# # # # #             except Exception:
# # # # #                 logger.exception("PO creation failed")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Unable to save Purchase Order. Please try again.",
# # # # #                 )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/po_form.html",
# # # # #         {
# # # # #             "form": form,
# # # # #             "formset": formset,
# # # # #             "po": po,
# # # # #             "is_edit": False,
# # # # #             "title": "New Purchase Order",
# # # # #         },
# # # # #     )


# # # # # @login_required
# # # # # def po_edit(request, pk):
# # # # #     po = get_object_or_404(
# # # # #         PurchaseOrder.objects.select_related("supplier"), pk=pk,
# # # # #     )

# # # # #     if po.status in {"COMPLETED", "CANCELLED"}:
# # # # #         messages.error(request, "Completed or cancelled POs cannot be edited.")
# # # # #         return redirect("purchase_management:po_list")

# # # # #     form = PurchaseOrderForm(request.POST or None, instance=po)
# # # # #     formset = PurchaseOrderItemFormSet(
# # # # #         request.POST or None, instance=po, prefix="items",
# # # # #     )

# # # # #     if request.method == "POST":
# # # # #         if form.is_valid() and formset.is_valid():
# # # # #             try:
# # # # #                 with transaction.atomic():
# # # # #                     locked = (
# # # # #                         PurchaseOrder.objects
# # # # #                         .select_for_update()
# # # # #                         .get(pk=pk)
# # # # #                     )

# # # # #                     if locked.status in {"COMPLETED", "CANCELLED"}:
# # # # #                         raise ValidationError(
# # # # #                             "This PO is no longer editable."
# # # # #                         )

# # # # #                     updated = form.save(commit=False)
# # # # #                     updated.pk = locked.pk
# # # # #                     updated.po_number = locked.po_number
# # # # #                     updated.created_by_id = locked.created_by_id
# # # # #                     updated.full_clean()
# # # # #                     updated.save()

# # # # #                     formset.instance = updated
# # # # #                     formset.save()

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     f"Purchase Order {po.po_number} updated.",
# # # # #                 )
# # # # #                 return redirect("purchase_management:po_list")

# # # # #             except ValidationError as exc:
# # # # #                 messages.error(request, validation_error_text(exc))
# # # # #             except Exception:
# # # # #                 logger.exception("PO update failed")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Unable to update Purchase Order. Please try again.",
# # # # #                 )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/po_form.html",
# # # # #         {
# # # # #             "form": form,
# # # # #             "formset": formset,
# # # # #             "po": po,
# # # # #             "is_edit": True,
# # # # #             "title": "Edit Purchase Order",
# # # # #         },
# # # # #     )


# # # # # @login_required
# # # # # def po_detail(request, pk):
# # # # #     po = get_object_or_404(
# # # # #         PurchaseOrder.objects
# # # # #         .select_related("supplier")
# # # # #         .prefetch_related("items__product", "goods_receipts"),
# # # # #         pk=pk,
# # # # #     )
# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/po_detail.html",
# # # # #         {"po": po},
# # # # #     )


# # # # # # ============================================================
# # # # # # GRN REGISTER
# # # # # # ============================================================

# # # # # @login_required
# # # # # def grn_list(request):
# # # # #     grns = get_grn_queryset().order_by("-grn_date", "-id")

# # # # #     search = request.GET.get("q", "").strip()
# # # # #     status = request.GET.get("status", "").strip()

# # # # #     if search:
# # # # #         grns = grns.filter(
# # # # #             Q(grn_number__icontains=search)
# # # # #             | Q(supplier__name__icontains=search)
# # # # #             | Q(supplier__supplier_code__icontains=search)
# # # # #             | Q(po_number__icontains=search)
# # # # #             | Q(items__product__code__icontains=search)
# # # # #             | Q(items__product__name__icontains=search)
# # # # #             | Q(items__batch_lot_number__icontains=search)
# # # # #         ).distinct()

# # # # #     if status in {"DRAFT", "POSTED", "CANCELLED"}:
# # # # #         grns = grns.filter(status=status)

# # # # #     for grn in grns:
# # # # #         items = list(grn.items.all())
# # # # #         totals = calculate_grn_totals(items)

# # # # #         grn.list_received_quantity = totals["received"]
# # # # #         grn.list_accepted_quantity = totals["accepted"]
# # # # #         grn.list_rejected_quantity = totals["rejected"]
# # # # #         grn.list_deviation_quantity = totals["deviation"]
# # # # #         grn.list_billed_quantity = totals["billed"]
# # # # #         grn.list_unbilled_quantity = totals["unbilled"]

# # # # #         grn.list_billing_status = calculate_billing_status(
# # # # #             totals["received"], totals["billed"],
# # # # #         )

# # # # #         quality = get_quality_summary(items)

# # # # #         grn.has_deviation = quality["has_deviation"]
# # # # #         grn.pending_quality_count = quality["pending_count"]
# # # # #         grn.pending_quality_quantity = quality["pending_quantity"]
# # # # #         grn.quality_label = quality["quality_label"]

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/grn_list.html",
# # # # #         {
# # # # #             "grns": grns,
# # # # #             "search": search,
# # # # #             "selected_status": status,
# # # # #             "can_create_grn": True,
# # # # #             "can_edit_grn": True,
# # # # #             "can_post_grn": True,
# # # # #             "can_update_quality": True,
# # # # #             "can_update_billing": True,
# # # # #         },
# # # # #     )


# # # # # # ============================================================
# # # # # # CREATE GRN (standalone — no PO)
# # # # # # ============================================================

# # # # # @login_required
# # # # # def grn_create(request):
# # # # #     grn = GoodsReceipt()

# # # # #     product_q = request.GET.get("product_q", "").strip()

# # # # #     form = GoodsReceiptForm(
# # # # #         request.POST or None,
# # # # #         instance=grn,
# # # # #         user=request.user,
# # # # #     )

# # # # #     formset = GoodsReceiptItemFormSet(
# # # # #         request.POST or None,
# # # # #         instance=grn,
# # # # #         prefix="items",
# # # # #         form_kwargs={"product_q": product_q},
# # # # #     )

# # # # #     billing_data = get_global_billing_data(request)

# # # # #     if request.method == "POST":
# # # # #         form_valid = form.is_valid()
# # # # #         formset_valid = formset.is_valid()

# # # # #         try:
# # # # #             parse_global_billing_data(billing_data)
# # # # #             billing_valid = True
# # # # #         except ValidationError as exc:
# # # # #             billing_valid = False
# # # # #             messages.error(request, validation_error_text(exc))

# # # # #         if form_valid and formset_valid and billing_valid:
# # # # #             try:
# # # # #                 with transaction.atomic():
# # # # #                     grn = form.save(commit=False)

# # # # #                     grn.grn_number = generate_grn_number()
# # # # #                     grn.status = "DRAFT"
# # # # #                     grn.posted_at = None

# # # # #                     grn.full_clean()
# # # # #                     grn.save()
# # # # #                     form.save_m2m()

# # # # #                     formset.instance = grn
# # # # #                     formset.save()

# # # # #                     apply_global_grn_billing(
# # # # #                         grn, billing_data, request.user,
# # # # #                     )

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     f"GRN {grn.grn_number} saved successfully as Draft.",
# # # # #                 )

# # # # #                 return redirect("purchase_management:grn_list")

# # # # #             except ValidationError as exc:
# # # # #                 messages.error(request, validation_error_text(exc))

# # # # #             except IntegrityError:
# # # # #                 logger.exception("GRN creation integrity error")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "GRN could not be saved because of a duplicate "
# # # # #                     "or database constraint.",
# # # # #                 )

# # # # #             except Exception:
# # # # #                 logger.exception("GRN creation failed")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Unable to save GRN. Please check the entered details.",
# # # # #                 )

# # # # #     context = {
# # # # #         "form": form,
# # # # #         "formset": formset,
# # # # #         "title": "New Goods Receipt Note",
# # # # #         "grn": grn,
# # # # #         "is_edit": False,
# # # # #         "product_q": product_q,
# # # # #         **billing_data,
# # # # #     }

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/grn_form.html",
# # # # #         context,
# # # # #     )


# # # # # # ============================================================
# # # # # # GRN CREATE FROM PO (Warehouse Incharge)
# # # # # # ============================================================

# # # # # @login_required
# # # # # def grn_create_from_po(request, po_pk):
# # # # #     po = get_object_or_404(
# # # # #         PurchaseOrder.objects
# # # # #         .select_related("supplier")
# # # # #         .prefetch_related("items__product"),
# # # # #         pk=po_pk,
# # # # #     )

# # # # #     if po.status in {"CANCELLED", "COMPLETED"}:
# # # # #         messages.error(
# # # # #             request,
# # # # #             "This PO is closed. No further GRN can be created.",
# # # # #         )
# # # # #         return redirect("purchase_management:po_detail", pk=po.pk)

# # # # #     grn = GoodsReceipt(
# # # # #         supplier=po.supplier,
# # # # #         warehouse=po.warehouse,
# # # # #         purchase_order=po,
# # # # #         po_number=po.po_number,
# # # # #         po_date=po.po_date,
# # # # #         grn_date=timezone.localdate(),
# # # # #     )

# # # # #     transport_form = GoodsReceiptTransportForm(
# # # # #         request.POST or None, instance=grn,
# # # # #     )
# # # # #     item_formset = GoodsReceiptItemFormSet(
# # # # #         request.POST or None, instance=grn, prefix="items",
# # # # #     )

# # # # #     if request.method == "GET":
# # # # #         initial = []
# # # # #         for poi in po.items.select_related("product"):
# # # # #             if poi.pending_quantity <= ZERO:
# # # # #                 continue
# # # # #             initial.append({
# # # # #                 "po_item": poi.pk,
# # # # #                 "product": poi.product_id,
# # # # #                 "grade": poi.grade,
# # # # #                 "received_quantity": poi.pending_quantity,
# # # # #                 "accepted_quantity": poi.pending_quantity,
# # # # #                 "rejected_quantity": ZERO,
# # # # #                 "deviation_quantity": ZERO,
# # # # #                 "rate": poi.price,
# # # # #             })
# # # # #         item_formset.initial = initial

# # # # #     if request.method == "POST":
# # # # #         if transport_form.is_valid() and item_formset.is_valid():
# # # # #             try:
# # # # #                 with transaction.atomic():
# # # # #                     locked_po = (
# # # # #                         PurchaseOrder.objects
# # # # #                         .select_for_update()
# # # # #                         .get(pk=po.pk)
# # # # #                     )

# # # # #                     if locked_po.status in {"CANCELLED", "COMPLETED"}:
# # # # #                         raise ValidationError(
# # # # #                             "This PO is closed. No further GRN can be created."
# # # # #                         )

# # # # #                     grn = transport_form.save(commit=False)
# # # # #                     grn.supplier = locked_po.supplier
# # # # #                     grn.warehouse = locked_po.warehouse
# # # # #                     grn.purchase_order = locked_po
# # # # #                     grn.po_number = locked_po.po_number
# # # # #                     grn.po_date = locked_po.po_date
# # # # #                     grn.grn_number = generate_grn_number()
# # # # #                     grn.status = "DRAFT"
# # # # #                     grn.posted_at = None
# # # # #                     grn.full_clean()
# # # # #                     grn.save()

# # # # #                     item_formset.instance = grn
# # # # #                     item_formset.save()

# # # # #                     for item in grn.items.select_related("po_item"):
# # # # #                         if item.po_item_id:
# # # # #                             poi = (
# # # # #                                 PurchaseOrderItem.objects
# # # # #                                 .select_for_update()
# # # # #                                 .get(pk=item.po_item_id)
# # # # #                             )
# # # # #                             poi.received_quantity += (
# # # # #                                 item.received_quantity or ZERO
# # # # #                             )
# # # # #                             poi.save(update_fields=["received_quantity"])

# # # # #                     locked_po.refresh_status()

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     f"GRN {grn.grn_number} created against PO {po.po_number}.",
# # # # #                 )
# # # # #                 return redirect("purchase_management:grn_list")

# # # # #             except ValidationError as exc:
# # # # #                 messages.error(request, validation_error_text(exc))
# # # # #             except IntegrityError:
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "GRN could not be saved due to a duplicate or constraint.",
# # # # #                 )
# # # # #             except Exception:
# # # # #                 logger.exception("GRN creation from PO failed")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Unable to save GRN. Please check the entered details.",
# # # # #                 )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/grn_from_po_form.html",
# # # # #         {
# # # # #             "form": transport_form,
# # # # #             "formset": item_formset,
# # # # #             "grn": grn,
# # # # #             "po": po,
# # # # #             "is_edit": False,
# # # # #             "title": f"GRN against PO {po.po_number}",
# # # # #         },
# # # # #     )


# # # # # # ============================================================
# # # # # # EDIT DRAFT GRN
# # # # # # ============================================================

# # # # # @login_required
# # # # # def grn_edit(request, pk):
# # # # #     grn = get_object_or_404(
# # # # #         GoodsReceipt.objects.select_related("supplier"),
# # # # #         pk=pk,
# # # # #     )

# # # # #     if grn.status != "DRAFT":
# # # # #         messages.error(request, "Only draft GRNs can be edited.")
# # # # #         return redirect("purchase_management:grn_list")

# # # # #     product_q = request.GET.get("product_q", "").strip()

# # # # #     form = GoodsReceiptForm(
# # # # #         request.POST or None,
# # # # #         instance=grn,
# # # # #         user=request.user,
# # # # #     )

# # # # #     formset = GoodsReceiptItemFormSet(
# # # # #         request.POST or None,
# # # # #         instance=grn,
# # # # #         prefix="items",
# # # # #         form_kwargs={"product_q": product_q},
# # # # #     )

# # # # #     billing_data = get_global_billing_data(request, grn)

# # # # #     if request.method == "POST":
# # # # #         form_valid = form.is_valid()
# # # # #         formset_valid = formset.is_valid()

# # # # #         try:
# # # # #             parse_global_billing_data(billing_data)
# # # # #             billing_valid = True
# # # # #         except ValidationError as exc:
# # # # #             billing_valid = False
# # # # #             messages.error(request, validation_error_text(exc))

# # # # #         if form_valid and formset_valid and billing_valid:
# # # # #             try:
# # # # #                 with transaction.atomic():
# # # # #                     locked_grn = (
# # # # #                         GoodsReceipt.objects
# # # # #                         .select_for_update()
# # # # #                         .get(pk=pk)
# # # # #                     )

# # # # #                     if locked_grn.status != "DRAFT":
# # # # #                         raise ValidationError(
# # # # #                             "This GRN is no longer editable."
# # # # #                         )

# # # # #                     updated_grn = form.save(commit=False)
# # # # #                     updated_grn.pk = locked_grn.pk
# # # # #                     updated_grn.grn_number = locked_grn.grn_number
# # # # #                     updated_grn.status = "DRAFT"
# # # # #                     updated_grn.posted_at = None

# # # # #                     updated_grn.full_clean()
# # # # #                     updated_grn.save()
# # # # #                     form.save_m2m()

# # # # #                     formset.instance = updated_grn
# # # # #                     formset.save()

# # # # #                     apply_global_grn_billing(
# # # # #                         updated_grn, billing_data, request.user,
# # # # #                     )

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     f"GRN {grn.grn_number} updated successfully.",
# # # # #                 )

# # # # #                 return redirect("purchase_management:grn_list")

# # # # #             except ValidationError as exc:
# # # # #                 messages.error(request, validation_error_text(exc))

# # # # #             except IntegrityError:
# # # # #                 logger.exception("GRN update integrity error")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Unable to update GRN because of a database constraint.",
# # # # #                 )

# # # # #             except Exception:
# # # # #                 logger.exception("GRN update failed")
# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Unable to update GRN. Please try again.",
# # # # #                 )

# # # # #     context = {
# # # # #         "form": form,
# # # # #         "formset": formset,
# # # # #         "title": "Edit Goods Receipt Note",
# # # # #         "grn": grn,
# # # # #         "is_edit": True,
# # # # #         "product_q": product_q,
# # # # #         **billing_data,
# # # # #     }

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/grn_form.html",
# # # # #         context,
# # # # #     )


# # # # # # ============================================================
# # # # # # POST GRN
# # # # # # ============================================================

# # # # # @login_required
# # # # # @require_POST
# # # # # def grn_post(request, pk):
# # # # #     grn = get_object_or_404(GoodsReceipt, pk=pk)

# # # # #     try:
# # # # #         with transaction.atomic():
# # # # #             locked_grn = (
# # # # #                 GoodsReceipt.objects
# # # # #                 .select_for_update()
# # # # #                 .get(pk=pk)
# # # # #             )

# # # # #             if locked_grn.status != "DRAFT":
# # # # #                 raise ValidationError(
# # # # #                     "Only draft GRNs can be posted."
# # # # #                 )

# # # # #             locked_grn.post()

# # # # #         messages.success(
# # # # #             request,
# # # # #             (
# # # # #                 f"{grn.grn_number} posted successfully. "
# # # # #                 "Warehouse stock ledger updated."
# # # # #             ),
# # # # #         )

# # # # #     except ValidationError as exc:
# # # # #         messages.error(request, validation_error_text(exc))

# # # # #     except Exception:
# # # # #         logger.exception("GRN posting failed")
# # # # #         messages.error(
# # # # #             request,
# # # # #             "Unable to post GRN. Please check the details and stock ledger.",
# # # # #         )

# # # # #     return redirect("purchase_management:grn_list")


# # # # # # ============================================================
# # # # # # PRINT GRN
# # # # # # ============================================================

# # # # # @login_required
# # # # # def grn_print(request, pk):
# # # # #     grn = get_object_or_404(
# # # # #         GoodsReceipt.objects
# # # # #         .select_related("supplier")
# # # # #         .prefetch_related("items__product", "invoices"),
# # # # #         pk=pk,
# # # # #     )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/grn_print.html",
# # # # #         {"grn": grn},
# # # # #     )


# # # # # # ============================================================
# # # # # # GRN QUALITY UPDATE
# # # # # # ============================================================

# # # # # @login_required
# # # # # def grn_quality_update(request, pk):
# # # # #     grn = get_object_or_404(
# # # # #         GoodsReceipt.objects
# # # # #         .select_related("supplier")
# # # # #         .prefetch_related("items__product"),
# # # # #         pk=pk,
# # # # #     )

# # # # #     if grn.status != "POSTED":
# # # # #         messages.error(
# # # # #             request,
# # # # #             "Quality updates are available only for posted GRNs.",
# # # # #         )
# # # # #         return redirect("purchase_management:grn_list")

# # # # #     if request.method == "POST":
# # # # #         item_id = request.POST.get("item_id", "").strip()
# # # # #         quality_status = request.POST.get(
# # # # #             "quality_status", ""
# # # # #         ).strip().upper()
# # # # #         quality_remarks = request.POST.get(
# # # # #             "quality_remarks", ""
# # # # #         ).strip()

# # # # #         try:
# # # # #             if not item_id:
# # # # #                 raise ValidationError("Select a GRN material.")

# # # # #             if quality_status not in QUALITY_CHOICES:
# # # # #                 raise ValidationError("Select a valid quality result.")

# # # # #             if len(quality_remarks) > 250:
# # # # #                 raise ValidationError(
# # # # #                     "Quality remarks cannot exceed 250 characters."
# # # # #                 )

# # # # #             with transaction.atomic():
# # # # #                 locked_grn = (
# # # # #                     GoodsReceipt.objects
# # # # #                     .select_for_update()
# # # # #                     .get(pk=pk)
# # # # #                 )

# # # # #                 if locked_grn.status != "POSTED":
# # # # #                     raise ValidationError(
# # # # #                         "Only posted GRNs can receive quality updates."
# # # # #                     )

# # # # #                 item = (
# # # # #                     GoodsReceiptItem.objects
# # # # #                     .select_for_update()
# # # # #                     .select_related("product")
# # # # #                     .filter(pk=item_id, receipt=locked_grn)
# # # # #                     .first()
# # # # #                 )

# # # # #                 if item is None:
# # # # #                     raise ValidationError(
# # # # #                         "The selected material does not belong to this GRN."
# # # # #                     )

# # # # #                 if (item.deviation_quantity or ZERO) <= ZERO:
# # # # #                     raise ValidationError(
# # # # #                         "This material has no deviation quantity."
# # # # #                     )

# # # # #                 if (
# # # # #                     item.quality_updated_at is not None
# # # # #                     and item.quality_status in {"ACCEPTED", "REJECTED"}
# # # # #                 ):
# # # # #                     raise ValidationError(
# # # # #                         "A final quality decision has already been recorded."
# # # # #                     )

# # # # #                 update_stock_after_quality_decision(
# # # # #                     locked_grn, item, quality_status,
# # # # #                 )

# # # # #                 GoodsReceiptItem.objects.filter(
# # # # #                     pk=item.pk, receipt=locked_grn,
# # # # #                 ).update(
# # # # #                     quality_status=quality_status,
# # # # #                     quality_remarks=quality_remarks,
# # # # #                     quality_updated_at=timezone.now(),
# # # # #                 )

# # # # #             messages.success(
# # # # #                 request,
# # # # #                 (
# # # # #                     f"Quality status for {item.product.code} "
# # # # #                     f"updated to {quality_status}."
# # # # #                 ),
# # # # #             )

# # # # #             refreshed_grn = get_object_or_404(GoodsReceipt, pk=pk)

# # # # #             if not get_quality_pending_items(refreshed_grn).exists():
# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     "All deviation materials have received final quality decisions.",
# # # # #                 )
# # # # #                 return redirect("purchase_management:grn_list")

# # # # #             return redirect(
# # # # #                 "purchase_management:grn_quality_update", pk=pk,
# # # # #             )

# # # # #         except ValidationError as exc:
# # # # #             messages.error(request, validation_error_text(exc))

# # # # #         except Exception:
# # # # #             logger.exception("GRN quality update failed")
# # # # #             messages.error(
# # # # #                 request,
# # # # #                 "Unable to update quality status. Please try again.",
# # # # #             )

# # # # #     grn.refresh_from_db()

# # # # #     quality_items = get_quality_pending_items(grn)

# # # # #     completed_quality_items = (
# # # # #         grn.items
# # # # #         .filter(
# # # # #             deviation_quantity__gt=ZERO,
# # # # #             quality_updated_at__isnull=False,
# # # # #             quality_status__in=["ACCEPTED", "REJECTED"],
# # # # #         )
# # # # #         .select_related("product")
# # # # #         .order_by("id")
# # # # #     )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/grn_quality_update.html",
# # # # #         {
# # # # #             "grn": grn,
# # # # #             "quality_items": quality_items,
# # # # #             "completed_quality_items": completed_quality_items,
# # # # #         },
# # # # #     )


# # # # # # ============================================================
# # # # # # MATERIAL BILLING REGISTER
# # # # # # ============================================================

# # # # # @login_required
# # # # # def material_billing(request):
# # # # #     grn_items = (
# # # # #         GoodsReceiptItem.objects
# # # # #         .filter(receipt__status="POSTED")
# # # # #         .select_related("receipt", "receipt__supplier", "product")
# # # # #         .order_by("-receipt__grn_date", "-receipt_id", "id")
# # # # #     )

# # # # #     search = request.GET.get("q", "").strip()
# # # # #     status = request.GET.get("status", "").strip().upper()

# # # # #     if search:
# # # # #         grn_items = grn_items.filter(
# # # # #             Q(receipt__grn_number__icontains=search)
# # # # #             | Q(receipt__supplier__name__icontains=search)
# # # # #             | Q(receipt__supplier__supplier_code__icontains=search)
# # # # #             | Q(product__code__icontains=search)
# # # # #             | Q(product__name__icontains=search)
# # # # #             | Q(batch_lot_number__icontains=search)
# # # # #             | Q(invoice_number__icontains=search)
# # # # #         )

# # # # #     if status not in {
# # # # #         "UNBILLED", "PARTIALLY_BILLED", "FULLY_BILLED",
# # # # #     }:
# # # # #         status = ""

# # # # #     rows = []
# # # # #     total_received = ZERO
# # # # #     total_billed = ZERO
# # # # #     total_unbilled = ZERO

# # # # #     for item in grn_items:
# # # # #         received_quantity = item.received_quantity or ZERO
# # # # #         billed_quantity = item.billed_quantity or ZERO
# # # # #         unbilled_quantity = item.unbilled_quantity
# # # # #         billing_status = item.billing_status

# # # # #         if status and billing_status != status:
# # # # #             continue

# # # # #         quality_label, quality_code = get_item_quality_display(item)

# # # # #         rows.append({
# # # # #             "item": item,
# # # # #             "received_quantity": received_quantity,
# # # # #             "billed_quantity": billed_quantity,
# # # # #             "unbilled_quantity": unbilled_quantity,
# # # # #             "billing_status": billing_status,
# # # # #             "quality_label": quality_label,
# # # # #             "quality_code": quality_code,
# # # # #             "quality_remarks": item.quality_remarks,
# # # # #             "quality_updated_at": item.quality_updated_at,
# # # # #         })

# # # # #         total_received += received_quantity
# # # # #         total_billed += billed_quantity
# # # # #         total_unbilled += unbilled_quantity

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/material_billing.html",
# # # # #         {
# # # # #             "rows": rows,
# # # # #             "search": search,
# # # # #             "selected_status": status,
# # # # #             "total_received": total_received,
# # # # #             "total_billed": total_billed,
# # # # #             "total_unbilled": total_unbilled,
# # # # #         },
# # # # #     )


# # # # # # ============================================================
# # # # # # UPDATE BILLING FROM BILLING REGISTER
# # # # # # ============================================================

# # # # # @login_required
# # # # # def billing_update(request, pk):
# # # # #     item = get_object_or_404(
# # # # #         GoodsReceiptItem.objects.select_related(
# # # # #             "receipt", "receipt__supplier", "product",
# # # # #         ),
# # # # #         pk=pk,
# # # # #         receipt__status="POSTED",
# # # # #     )

# # # # #     if request.method == "POST":
# # # # #         try:
# # # # #             with transaction.atomic():
# # # # #                 locked_item = (
# # # # #                     GoodsReceiptItem.objects
# # # # #                     .select_for_update()
# # # # #                     .select_related(
# # # # #                         "receipt", "receipt__supplier", "product",
# # # # #                     )
# # # # #                     .get(pk=pk, receipt__status="POSTED")
# # # # #                 )

# # # # #                 form = BillingUpdateForm(
# # # # #                     request.POST, instance=locked_item,
# # # # #                 )

# # # # #                 if form.is_valid():
# # # # #                     updated_item = form.save()

# # # # #                     sync_posted_item_invoice_allocation(updated_item)

# # # # #                     messages.success(
# # # # #                         request,
# # # # #                         (
# # # # #                             "Billing updated successfully for "
# # # # #                             f"{locked_item.product.code}."
# # # # #                         ),
# # # # #                     )

# # # # #                     return redirect(
# # # # #                         "purchase_management:material_billing"
# # # # #                     )

# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Please correct the billing information.",
# # # # #                 )

# # # # #                 item = locked_item

# # # # #         except ValidationError as exc:
# # # # #             messages.error(request, validation_error_text(exc))

# # # # #         except Exception:
# # # # #             logger.exception("Billing update failed")
# # # # #             messages.error(
# # # # #                 request,
# # # # #                 "Unable to update billing. Please try again.",
# # # # #             )

# # # # #         form = BillingUpdateForm(request.POST, instance=item)

# # # # #     else:
# # # # #         form = BillingUpdateForm(instance=item)

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/billing_update_form.html",
# # # # #         {"form": form, "item": item},
# # # # #     )


# # # # # # ============================================================
# # # # # # UPDATE BILLING DIRECTLY FROM GRN
# # # # # # ============================================================

# # # # # @login_required
# # # # # @require_POST
# # # # # def grn_billing_update(request, pk):
# # # # #     grn = get_object_or_404(GoodsReceipt, pk=pk)

# # # # #     if grn.status != "POSTED":
# # # # #         messages.error(
# # # # #             request,
# # # # #             "Billing can only be updated for posted GRNs.",
# # # # #         )
# # # # #         return redirect("purchase_management:grn_list")

# # # # #     item_id = request.POST.get("item_id", "").strip()

# # # # #     if not item_id:
# # # # #         messages.error(request, "No material selected.")
# # # # #         return redirect("purchase_management:grn_list")

# # # # #     try:
# # # # #         with transaction.atomic():
# # # # #             locked_grn = (
# # # # #                 GoodsReceipt.objects
# # # # #                 .select_for_update()
# # # # #                 .get(pk=pk)
# # # # #             )

# # # # #             if locked_grn.status != "POSTED":
# # # # #                 raise ValidationError(
# # # # #                     "Billing is available only for posted GRNs."
# # # # #                 )

# # # # #             item = (
# # # # #                 GoodsReceiptItem.objects
# # # # #                 .select_for_update()
# # # # #                 .select_related(
# # # # #                     "receipt", "receipt__supplier", "product",
# # # # #                 )
# # # # #                 .filter(pk=item_id, receipt=locked_grn)
# # # # #                 .first()
# # # # #             )

# # # # #             if item is None:
# # # # #                 raise ValidationError(
# # # # #                     "The selected material does not belong to this GRN."
# # # # #                 )

# # # # #             form = BillingUpdateForm(request.POST, instance=item)

# # # # #             if not form.is_valid():
# # # # #                 raise ValidationError(form.errors)

# # # # #             updated_item = form.save()

# # # # #             sync_posted_item_invoice_allocation(updated_item)

# # # # #             messages.success(
# # # # #                 request,
# # # # #                 (
# # # # #                     f"Billing updated for {item.product.code}. "
# # # # #                     f"Billed: {item.billed_quantity}, "
# # # # #                     f"Unbilled: {item.unbilled_quantity}"
# # # # #                 ),
# # # # #             )

# # # # #     except ValidationError as exc:
# # # # #         messages.error(request, validation_error_text(exc))

# # # # #     except Exception:
# # # # #         logger.exception("Direct GRN billing update failed")
# # # # #         messages.error(
# # # # #             request,
# # # # #             "Unable to update billing. Please try again.",
# # # # #         )

# # # # #     return redirect("purchase_management:grn_list")


# # # # # # ============================================================
# # # # # # DEPARTMENT STOCK LEDGER
# # # # # # ============================================================

# # # # # @login_required
# # # # # def department_stock(request):
# # # # #     rows = (
# # # # #         DepartmentStock.objects
# # # # #         .select_related("product", "department")
# # # # #         .order_by("warehouse", "department__name", "product__code")
# # # # #     )

# # # # #     return render(
# # # # #         request,
# # # # #         "purchase_management/department_stock.html",
# # # # #         {"rows": rows},
# # # # #     )


    














# # # # import logging
# # # # from decimal import Decimal
# # # # from uuid import uuid4

# # # # from django.contrib import messages
# # # # from django.contrib.auth.decorators import login_required
# # # # from django.core.exceptions import ValidationError
# # # # from django.db import IntegrityError, transaction
# # # # from django.db.models import Q
# # # # from django.shortcuts import get_object_or_404, redirect, render
# # # # from django.utils import timezone
# # # # from django.views.decorators.http import require_POST

# # # # from products.models import WarehouseStock, StockMovement

# # # # from accounts.permissions import role_required, warehouse_access_required

# # # # from .models import (
# # # #     Supplier, GoodsReceipt, GoodsReceiptItem,
# # # #     GoodsReceiptInvoice, GoodsReceiptInvoiceAllocation,
# # # #     DepartmentStock, PurchaseOrder, PurchaseOrderItem,
# # # # )
# # # # from .forms import (
# # # #     SupplierForm, GoodsReceiptForm, GoodsReceiptItemFormSet,
# # # #     BillingUpdateForm, PurchaseOrderForm, PurchaseOrderItemFormSet,
# # # #     GoodsReceiptTransportForm,
# # # # )

# # # # logger = logging.getLogger(__name__)
# # # # ZERO = Decimal("0.000")
# # # # BILLING_CHOICES = {"BILL", "UNBILLED"}
# # # # QUALITY_CHOICES = {"ACCEPTED", "REJECTED", "DEVIATION"}


# # # # # ============================================================
# # # # # HELPERS
# # # # # ============================================================

# # # # def generate_grn_number():
# # # #     """GRN references are system-controlled — always auto-generated."""
# # # #     return f"AVG-GRN-{timezone.localdate():%Y%m}-{uuid4().hex[:8].upper()}"


# # # # def generate_supplier_code():
# # # #     for _ in range(10):
# # # #         code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# # # #         if not Supplier.objects.filter(supplier_code=code).exists():
# # # #             return code
# # # #     raise ValidationError("Unable to generate a unique supplier code.")


# # # # def validation_error_text(exc):
# # # #     if hasattr(exc, "messages"):
# # # #         return "; ".join(str(m) for m in exc.messages)
# # # #     return str(exc)


# # # # def _profile(user):
# # # #     return getattr(user, "profile", None)


# # # # def get_grn_queryset():
# # # #     return (GoodsReceipt.objects.select_related("supplier")
# # # #             .prefetch_related("items", "items__product"))


# # # # def get_quality_pending_items(grn):
# # # #     return (grn.items.filter(deviation_quantity__gt=ZERO)
# # # #             .filter(Q(quality_updated_at__isnull=True)
# # # #                     | Q(quality_status__in=["PENDING", "DEVIATION"]))
# # # #             .select_related("product").order_by("id"))


# # # # def get_quality_summary(items):
# # # #     summary = {
# # # #         "has_deviation": False, "pending_count": 0,
# # # #         "pending_quantity": ZERO, "accepted_quantity": ZERO,
# # # #         "rejected_quantity": ZERO, "deviation_quantity": ZERO,
# # # #         "quality_label": "Not Required",
# # # #     }
# # # #     for item in items:
# # # #         qty = item.deviation_quantity or ZERO
# # # #         if qty <= ZERO:
# # # #             continue
# # # #         summary["has_deviation"] = True
# # # #         if (item.quality_updated_at is None
# # # #                 or item.quality_status in {"PENDING", "DEVIATION"}):
# # # #             summary["pending_count"] += 1
# # # #             summary["pending_quantity"] += qty
# # # #         elif item.quality_status == "ACCEPTED":
# # # #             summary["accepted_quantity"] += qty
# # # #         elif item.quality_status == "REJECTED":
# # # #             summary["rejected_quantity"] += qty
# # # #     if summary["pending_count"]:
# # # #         summary["quality_label"] = "Pending"
# # # #     elif summary["has_deviation"]:
# # # #         summary["quality_label"] = "Completed"
# # # #     return summary


# # # # def get_item_quality_display(item):
# # # #     dev = item.deviation_quantity or ZERO
# # # #     if dev <= ZERO:
# # # #         return "Not Required", "NOT_REQUIRED"
# # # #     if (item.quality_updated_at is None
# # # #             or item.quality_status in {"PENDING", "DEVIATION"}):
# # # #         return "Pending", "PENDING"
# # # #     labels = {"ACCEPTED": "Accepted", "REJECTED": "Rejected"}
# # # #     return labels.get(item.quality_status, "Pending"), item.quality_status


# # # # def calculate_grn_totals(items):
# # # #     t = {"received": ZERO, "accepted": ZERO, "rejected": ZERO,
# # # #          "deviation": ZERO, "billed": ZERO, "unbilled": ZERO}
# # # #     for item in items:
# # # #         t["received"] += item.received_quantity or ZERO
# # # #         t["accepted"] += item.accepted_quantity or ZERO
# # # #         t["rejected"] += item.rejected_quantity or ZERO
# # # #         t["deviation"] += item.deviation_quantity or ZERO
# # # #         t["billed"] += item.billed_quantity or ZERO
# # # #     t["unbilled"] = max(ZERO, t["received"] - t["billed"])
# # # #     return t


# # # # def calculate_billing_status(received, billed):
# # # #     if received <= ZERO or billed <= ZERO:
# # # #         return "UNBILLED"
# # # #     if billed >= received:
# # # #         return "FULLY_BILLED"
# # # #     return "PARTIALLY_BILLED"


# # # # # ============================================================
# # # # # GLOBAL GRN BILLING
# # # # # ============================================================

# # # # def get_global_billing_data(request, grn=None):
# # # #     if request.method == "POST":
# # # #         return {
# # # #             "billing_option": request.POST.get("billing_option", "UNBILLED").strip().upper(),
# # # #             "invoice_number": request.POST.get("invoice_number", "").strip(),
# # # #             "invoice_date": request.POST.get("invoice_date", "").strip(),
# # # #         }
# # # #     data = {"billing_option": "UNBILLED", "invoice_number": "", "invoice_date": ""}
# # # #     if grn is None:
# # # #         return data
# # # #     items = list(grn.items.all())
# # # #     if not items:
# # # #         return data
# # # #     options = {item.billing_option for item in items}
# # # #     data["billing_option"] = "BILL" if options == {"BILL"} else "UNBILLED"
# # # #     invoice = grn.invoices.order_by("-invoice_date", "-id").first()
# # # #     if invoice:
# # # #         data["invoice_number"] = invoice.invoice_number
# # # #         data["invoice_date"] = invoice.invoice_date.isoformat()
# # # #     return data


# # # # def parse_global_billing_data(data):
# # # #     option = data.get("billing_option", "UNBILLED")
# # # #     invoice_number = data.get("invoice_number", "").strip()
# # # #     invoice_date_raw = data.get("invoice_date", "").strip()

# # # #     if option not in BILLING_CHOICES:
# # # #         raise ValidationError("Please select a valid Bill / Unbilled option.")
# # # #     if option == "UNBILLED":
# # # #         return {"billing_option": "UNBILLED", "invoice_number": "", "invoice_date": None}
# # # #     if not invoice_number:
# # # #         raise ValidationError("Invoice number is required when Bill is selected.")
# # # #     if not invoice_date_raw:
# # # #         raise ValidationError("Invoice date is required when Bill is selected.")
# # # #     try:
# # # #         invoice_date = timezone.datetime.strptime(invoice_date_raw, "%Y-%m-%d").date()
# # # #     except (ValueError, TypeError):
# # # #         raise ValidationError("Please enter a valid invoice date.")
# # # #     if len(invoice_number) > 100:
# # # #         raise ValidationError("Invoice number cannot exceed 100 characters.")
# # # #     return {"billing_option": "BILL", "invoice_number": invoice_number,
# # # #             "invoice_date": invoice_date}


# # # # def apply_global_grn_billing(grn, billing_data, user=None):
# # # #     data = parse_global_billing_data(billing_data)
# # # #     items = list(grn.items.select_related("product").order_by("id"))
# # # #     if not items:
# # # #         raise ValidationError("Add at least one material before saving billing details.")

# # # #     if data["billing_option"] == "UNBILLED":
# # # #         item_ids = [item.pk for item in items]
# # # #         GoodsReceiptInvoiceAllocation.objects.filter(grn_item_id__in=item_ids).delete()
# # # #         for item in items:
# # # #             item.billing_option = "UNBILLED"
# # # #             item.billed_quantity = ZERO
# # # #             item.invoice_number = ""
# # # #             item.invoice_date = None
# # # #             item.save(update_fields=[
# # # #                 "billing_option", "billed_quantity",
# # # #                 "invoice_number", "invoice_date",
# # # #             ])
# # # #         return

# # # #     invoice, created = (GoodsReceiptInvoice.objects.select_for_update()
# # # #                         .get_or_create(
# # # #         supplier=grn.supplier,
# # # #         invoice_number=data["invoice_number"],
# # # #         defaults={
# # # #             "receipt": grn,
# # # #             "invoice_date": data["invoice_date"],
# # # #             "created_by": (user if user and user.is_authenticated else None),
# # # #         },
# # # #     ))
# # # #     if invoice.receipt_id != grn.pk:
# # # #         raise ValidationError(
# # # #             "This supplier invoice number is already linked to another GRN."
# # # #         )
# # # #     if not created:
# # # #         invoice.invoice_date = data["invoice_date"]
# # # #         invoice.save(update_fields=["invoice_date"])

# # # #     item_ids = [item.pk for item in items]
# # # #     GoodsReceiptInvoiceAllocation.objects.filter(
# # # #         grn_item_id__in=item_ids).exclude(invoice=invoice).delete()

# # # #     for item in items:
# # # #         billed_quantity = item.received_quantity or ZERO
# # # #         if billed_quantity <= ZERO:
# # # #             continue
# # # #         item.billing_option = "BILL"
# # # #         item.billed_quantity = billed_quantity
# # # #         item.invoice_number = invoice.invoice_number
# # # #         item.invoice_date = invoice.invoice_date
# # # #         item.save(update_fields=[
# # # #             "billing_option", "billed_quantity",
# # # #             "invoice_number", "invoice_date",
# # # #         ])
# # # #         GoodsReceiptInvoiceAllocation.objects.update_or_create(
# # # #             invoice=invoice, grn_item=item,
# # # #             defaults={"billed_quantity": billed_quantity,
# # # #                       "remarks": "Global GRN invoice allocation"},
# # # #         )


# # # # def sync_posted_item_invoice_allocation(item):
# # # #     item = (GoodsReceiptItem.objects
# # # #             .select_related("receipt", "receipt__supplier")
# # # #             .get(pk=item.pk))
# # # #     if item.receipt.status != "COMPLETED":
# # # #         raise ValidationError("Invoice allocation is available only for completed GRNs.")
# # # #     allocations = GoodsReceiptInvoiceAllocation.objects.filter(grn_item=item)
# # # #     if item.billing_option == "UNBILLED" or item.billed_quantity <= ZERO:
# # # #         allocations.delete()
# # # #         return
# # # #     if not item.invoice_number or not item.invoice_date:
# # # #         raise ValidationError("Invoice number and date are required for billed materials.")

# # # #     invoice, created = (GoodsReceiptInvoice.objects.select_for_update()
# # # #                         .get_or_create(
# # # #         supplier=item.receipt.supplier,
# # # #         invoice_number=item.invoice_number,
# # # #         defaults={"receipt": item.receipt, "invoice_date": item.invoice_date},
# # # #     ))
# # # #     if invoice.receipt_id != item.receipt_id:
# # # #         raise ValidationError("This supplier invoice is already linked to another GRN.")
# # # #     if not created and invoice.invoice_date != item.invoice_date:
# # # #         invoice.invoice_date = item.invoice_date
# # # #         invoice.save(update_fields=["invoice_date"])
# # # #     allocations.exclude(invoice=invoice).delete()
# # # #     GoodsReceiptInvoiceAllocation.objects.update_or_create(
# # # #         invoice=invoice, grn_item=item,
# # # #         defaults={"billed_quantity": item.billed_quantity,
# # # #                   "remarks": "Billing register allocation"},
# # # #     )


# # # # # ============================================================
# # # # # STOCK / QUALITY HELPERS
# # # # # ============================================================

# # # # def update_stock_after_quality_decision(grn, item, quality_status):
# # # #     quantity = item.deviation_quantity or ZERO
# # # #     if quantity <= ZERO:
# # # #         raise ValidationError("This material has no deviation quantity.")
# # # #     if quality_status not in QUALITY_CHOICES:
# # # #         raise ValidationError("Invalid quality decision.")
# # # #     if quality_status == "DEVIATION":
# # # #         return
# # # #     stock = (WarehouseStock.objects.select_for_update()
# # # #              .filter(product_id=item.product_id, warehouse=grn.warehouse).first())
# # # #     if stock is None:
# # # #         raise ValidationError("Warehouse stock record was not found.")
# # # #     if stock.qc_hold_quantity < quantity:
# # # #         raise ValidationError("QC hold quantity is less than GRN deviation quantity.")
# # # #     stock.qc_hold_quantity -= quantity
# # # #     stock.save(update_fields=["qc_hold_quantity", "updated_at"])
# # # #     if quality_status == "REJECTED":
# # # #         StockMovement.objects.create(
# # # #             warehouse_stock=stock,
# # # #             movement_type="ADJUSTMENT_OUT",
# # # #             quantity=quantity,
# # # #             reference=grn.grn_number,
# # # #             notes=(f"Rejected deviation material; GRN {grn.grn_number}; "
# # # #                    f"Product {item.product.code}")[:250],
# # # #         )


# # # # # ============================================================
# # # # # ROLE-AWARE DASHBOARD
# # # # # ============================================================

# # # # @login_required
# # # # def dashboard(request):
# # # #     profile = _profile(request.user)

# # # #     if profile and profile.is_warehouse_role and not profile.is_ho_admin:
# # # #         qs = (GoodsReceipt.objects
# # # #               .select_related("supplier", "purchase_order")
# # # #               .order_by("-grn_date", "-id"))
# # # #         if not profile.can_view_all_warehouses:
# # # #             qs = qs.filter(warehouse=profile.location)

# # # #         return render(request, "purchase_management/dashboard.html", {
# # # #             "warehouse_mode": True,
# # # #             "pending_count": qs.filter(
# # # #                 status__in=["PENDING", "RECEIVING"]
# # # #             ).count(),
# # # #             "completed_count": qs.filter(status="COMPLETED").count(),
# # # #             "recent_grns": qs[:50],
# # # #         })

# # # #     context = {
# # # #         "warehouse_mode": False,
# # # #         "active_suppliers": Supplier.objects.filter(is_active=True).count(),
# # # #         "total_supplier_count": Supplier.objects.count(),
# # # #         "total_grns": GoodsReceipt.objects.count(),
# # # #         "pending_grns": GoodsReceipt.objects.filter(
# # # #             status__in=["PENDING", "RECEIVING"]
# # # #         ).count(),
# # # #         "completed_grns": GoodsReceipt.objects.filter(status="COMPLETED").count(),
# # # #         "cancelled_grns": GoodsReceipt.objects.filter(status="CANCELLED").count(),
# # # #         "recent_grns": (GoodsReceipt.objects.select_related("supplier")
# # # #                         .order_by("-grn_date", "-id")[:10]),
# # # #         "total_pos": PurchaseOrder.objects.count(),
# # # #         "open_pos": PurchaseOrder.objects.filter(status="OPEN").count(),
# # # #         "recent_pos": (PurchaseOrder.objects.select_related("supplier")
# # # #                        .order_by("-po_date", "-id")[:10]),
# # # #         "can_create_po": True,
# # # #     }
# # # #     return render(request, "purchase_management/dashboard.html", context)


# # # # # ============================================================
# # # # # SUPPLIER
# # # # # ============================================================

# # # # @login_required
# # # # def supplier_list(request):
# # # #     search = request.GET.get("q", "").strip()
# # # #     suppliers = Supplier.objects.all().order_by("name")
# # # #     if search:
# # # #         suppliers = suppliers.filter(
# # # #             Q(supplier_code__icontains=search) | Q(name__icontains=search)
# # # #             | Q(gstin__icontains=search) | Q(phone__icontains=search)
# # # #             | Q(email__icontains=search) | Q(city__icontains=search)
# # # #         )
# # # #     return render(request, "purchase_management/supplier_list.html",
# # # #                   {"suppliers": suppliers, "search": search})


# # # # @login_required
# # # # def supplier_create(request):
# # # #     form = SupplierForm(request.POST or None)
# # # #     if request.method == "POST" and form.is_valid():
# # # #         try:
# # # #             with transaction.atomic():
# # # #                 supplier = form.save(commit=False)
# # # #                 if not supplier.supplier_code:
# # # #                     supplier.supplier_code = generate_supplier_code()
# # # #                 supplier.is_active = True
# # # #                 supplier.full_clean()
# # # #                 supplier.save()
# # # #             messages.success(
# # # #                 request,
# # # #                 f"Supplier {supplier.name} created. Code: {supplier.supplier_code}",
# # # #             )
# # # #             return redirect("purchase_management:supplier_list")
# # # #         except IntegrityError:
# # # #             messages.error(request, "Supplier code already exists.")
# # # #         except ValidationError as exc:
# # # #             messages.error(request, validation_error_text(exc))
# # # #         except Exception:
# # # #             logger.exception("Supplier create failed")
# # # #             messages.error(request, "Unable to create supplier.")
# # # #     return render(request, "purchase_management/supplier_form.html",
# # # #                   {"form": form, "title": "Add Supplier", "supplier": None})


# # # # # ============================================================
# # # # # PO (Head Office) — PO number entered manually by user
# # # # # ============================================================

# # # # @login_required
# # # # def po_list(request):
# # # #     pos = (PurchaseOrder.objects.select_related("supplier")
# # # #            .prefetch_related("items", "items__product")
# # # #            .order_by("-po_date", "-id"))
# # # #     search = request.GET.get("q", "").strip()
# # # #     status = request.GET.get("status", "").strip()

# # # #     if search:
# # # #         pos = pos.filter(
# # # #             Q(po_number__icontains=search)
# # # #             | Q(supplier__name__icontains=search)
# # # #             | Q(supplier__supplier_code__icontains=search)
# # # #             | Q(items__product__code__icontains=search)
# # # #             | Q(items__product__name__icontains=search)
# # # #             | Q(items__grade__icontains=search)
# # # #         ).distinct()
# # # #     if status in {"DRAFT", "OPEN", "PARTIAL", "COMPLETED", "CANCELLED"}:
# # # #         pos = pos.filter(status=status)

# # # #     return render(request, "purchase_management/po_list.html",
# # # #                   {"pos": pos, "search": search, "selected_status": status})


# # # # @login_required
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def po_create(request):
# # # #     po = PurchaseOrder()
# # # #     form = PurchaseOrderForm(request.POST or None, instance=po)
# # # #     formset = PurchaseOrderItemFormSet(request.POST or None, instance=po, prefix="items")

# # # #     if request.method == "POST":
# # # #         if form.is_valid() and formset.is_valid():
# # # #             try:
# # # #                 with transaction.atomic():
# # # #                     po = form.save(commit=False)

# # # #                     # po_number comes from the form — user enters it.
# # # #                     # clean_po_number() already validated it's not blank & unique.
# # # #                     # NO auto-generation here.

# # # #                     if not po.created_by_id:
# # # #                         po.created_by = request.user
# # # #                     if po.status == "DRAFT":
# # # #                         po.status = "OPEN"

# # # #                     po.full_clean()
# # # #                     po.save()

# # # #                     formset.instance = po
# # # #                     formset.save()

# # # #                     # AUTO-CREATE ONE GRN REFERENCE PER PO
# # # #                     # (GRN number is auto-generated — system reference)
# # # #                     GoodsReceipt.objects.create(
# # # #                         supplier=po.supplier,
# # # #                         warehouse=po.warehouse,
# # # #                         purchase_order=po,
# # # #                         po_number=po.po_number,
# # # #                         po_date=po.po_date,
# # # #                         grn_number=generate_grn_number(),
# # # #                         grn_date=timezone.localdate(),
# # # #                         status="PENDING",
# # # #                     )

# # # #                 messages.success(
# # # #                     request,
# # # #                     f"PO {po.po_number} created. GRN reference auto-generated.",
# # # #                 )
# # # #                 return redirect("purchase_management:po_list")

# # # #             except ValidationError as exc:
# # # #                 messages.error(request, validation_error_text(exc))
# # # #             except IntegrityError as exc:
# # # #                 logger.exception("PO create IntegrityError: %s", exc)
# # # #                 messages.error(
# # # #                     request,
# # # #                     "PO could not be saved. The PO number may already exist — "
# # # #                     "please check and try a different one."
# # # #                 )
# # # #             except Exception:
# # # #                 logger.exception("PO create failed")
# # # #                 messages.error(request, "Unable to save Purchase Order.")

# # # #     return render(request, "purchase_management/po_form.html", {
# # # #         "form": form, "formset": formset, "po": po,
# # # #         "is_edit": False, "title": "New Purchase Order",
# # # #     })


# # # # @login_required
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def po_edit(request, pk):
# # # #     po = get_object_or_404(PurchaseOrder.objects.select_related("supplier"), pk=pk)
# # # #     if po.status in {"COMPLETED", "CANCELLED"}:
# # # #         messages.error(request, "Completed or cancelled POs cannot be edited.")
# # # #         return redirect("purchase_management:po_list")

# # # #     form = PurchaseOrderForm(request.POST or None, instance=po)
# # # #     formset = PurchaseOrderItemFormSet(request.POST or None, instance=po, prefix="items")

# # # #     if request.method == "POST":
# # # #         if form.is_valid() and formset.is_valid():
# # # #             try:
# # # #                 with transaction.atomic():
# # # #                     locked = PurchaseOrder.objects.select_for_update().get(pk=pk)
# # # #                     if locked.status in {"COMPLETED", "CANCELLED"}:
# # # #                         raise ValidationError("This PO is no longer editable.")

# # # #                     updated = form.save(commit=False)
# # # #                     updated.pk = locked.pk
# # # #                     # Note: po_number CAN be changed here — clean_po_number
# # # #                     # validated uniqueness against existing rows
# # # #                     updated.created_by_id = locked.created_by_id
# # # #                     updated.full_clean()
# # # #                     updated.save()

# # # #                     formset.instance = updated
# # # #                     formset.save()

# # # #                     # Sync PENDING GRN header when PO changes
# # # #                     GoodsReceipt.objects.filter(
# # # #                         purchase_order=updated, status="PENDING",
# # # #                     ).update(
# # # #                         supplier=updated.supplier,
# # # #                         warehouse=updated.warehouse,
# # # #                         po_number=updated.po_number,
# # # #                         po_date=updated.po_date,
# # # #                     )

# # # #                 messages.success(request, f"PO {po.po_number} updated.")
# # # #                 return redirect("purchase_management:po_list")

# # # #             except ValidationError as exc:
# # # #                 messages.error(request, validation_error_text(exc))
# # # #             except IntegrityError as exc:
# # # #                 logger.exception("PO update IntegrityError: %s", exc)
# # # #                 messages.error(
# # # #                     request,
# # # #                     "PO could not be updated. The PO number may already exist — "
# # # #                     "please try a different one."
# # # #                 )
# # # #             except Exception:
# # # #                 logger.exception("PO update failed")
# # # #                 messages.error(request, "Unable to update Purchase Order.")

# # # #     return render(request, "purchase_management/po_form.html", {
# # # #         "form": form, "formset": formset, "po": po,
# # # #         "is_edit": True, "title": "Edit Purchase Order",
# # # #     })


# # # # @login_required
# # # # def po_detail(request, pk):
# # # #     po = get_object_or_404(
# # # #         PurchaseOrder.objects.select_related("supplier")
# # # #         .prefetch_related("items__product", "goods_receipts"),
# # # #         pk=pk,
# # # #     )
# # # #     return render(request, "purchase_management/po_detail.html", {"po": po})


# # # # # ============================================================
# # # # # WAREHOUSE GRN RECEIVE (the second form)
# # # # # ============================================================

# # # # @login_required
# # # # @warehouse_access_required
# # # # def grn_receive(request, grn_pk):
# # # #     grn = get_object_or_404(
# # # #         GoodsReceipt.objects.select_related("purchase_order", "supplier")
# # # #         .prefetch_related("purchase_order__items__product"),
# # # #         pk=grn_pk,
# # # #     )

# # # #     if grn.status not in {"PENDING", "RECEIVING"}:
# # # #         messages.error(request, "This GRN is not open for receiving.")
# # # #         return redirect("purchase_management:dashboard")

# # # #     profile = _profile(request.user)
# # # #     if (profile and not profile.can_view_all_warehouses
# # # #             and grn.warehouse != profile.location):
# # # #         messages.error(request, "This GRN is not assigned to your warehouse.")
# # # #         return redirect("purchase_management:dashboard")

# # # #     transport_form = GoodsReceiptTransportForm(
# # # #         request.POST or None, instance=grn, user=request.user,
# # # #     )
# # # #     item_formset = GoodsReceiptItemFormSet(
# # # #         request.POST or None, instance=grn, prefix="items",
# # # #         form_kwargs={"purchase_order": grn.purchase_order},
# # # #     )

# # # #     if request.method == "GET" and not grn.items.exists() and grn.purchase_order:
# # # #         initial = []
# # # #         for poi in grn.purchase_order.items.select_related("product"):
# # # #             if poi.pending_quantity <= ZERO:
# # # #                 continue
# # # #             initial.append({
# # # #                 "po_item": poi.pk,
# # # #                 "product": poi.product_id,
# # # #                 "grade": poi.grade,
# # # #                 "received_quantity": poi.pending_quantity,
# # # #                 "accepted_quantity": poi.pending_quantity,
# # # #                 "rejected_quantity": ZERO,
# # # #                 "deviation_quantity": ZERO,
# # # #                 "rate": poi.price,
# # # #             })
# # # #         item_formset.initial = initial

# # # #     if request.method == "POST":
# # # #         action = request.POST.get("action", "save")
# # # #         if transport_form.is_valid() and item_formset.is_valid():
# # # #             try:
# # # #                 with transaction.atomic():
# # # #                     locked = (GoodsReceipt.objects.select_for_update()
# # # #                               .select_related("purchase_order")
# # # #                               .get(pk=grn.pk))
# # # #                     if locked.status not in {"PENDING", "RECEIVING"}:
# # # #                         raise ValidationError("This GRN is no longer open.")

# # # #                     updated = transport_form.save(commit=False)
# # # #                     updated.pk = locked.pk
# # # #                     updated.supplier = locked.supplier
# # # #                     updated.warehouse = locked.warehouse
# # # #                     updated.purchase_order = locked.purchase_order
# # # #                     updated.po_number = locked.po_number
# # # #                     updated.po_date = locked.po_date
# # # #                     updated.grn_number = locked.grn_number
# # # #                     updated.full_clean()
# # # #                     updated.save()

# # # #                     item_formset.instance = updated
# # # #                     item_formset.save()

# # # #                     if action == "submit":
# # # #                         # Increment PO item received_quantity
# # # #                         for item in updated.items.select_related("po_item"):
# # # #                             if item.po_item_id:
# # # #                                 poi = (PurchaseOrderItem.objects
# # # #                                        .select_for_update()
# # # #                                        .get(pk=item.po_item_id))
# # # #                                 poi.received_quantity += (
# # # #                                     item.received_quantity or ZERO
# # # #                                 )
# # # #                                 poi.save(update_fields=["received_quantity"])

# # # #                         # Submit AND post immediately → status = COMPLETED
# # # #                         updated.submit_and_post(request.user)
# # # #                         locked.purchase_order.refresh_status()
# # # #                         messages.success(
# # # #                             request,
# # # #                             f"GRN {updated.grn_number} received. "
# # # #                             "Stock updated.",
# # # #                         )
# # # #                         return redirect("purchase_management:dashboard")
# # # #                     else:
# # # #                         updated.start_receiving(request.user)
# # # #                         messages.success(
# # # #                             request,
# # # #                             f"GRN {updated.grn_number} saved as receiving draft.",
# # # #                         )
# # # #                         return redirect(
# # # #                             "purchase_management:grn_receive", grn_pk=updated.pk,
# # # #                         )

# # # #             except ValidationError as exc:
# # # #                 messages.error(request, validation_error_text(exc))
# # # #             except IntegrityError:
# # # #                 messages.error(request, "Duplicate or constraint error.")
# # # #             except Exception:
# # # #                 logger.exception("GRN receive failed")
# # # #                 messages.error(request, "Unable to save GRN.")

# # # #     return render(request, "purchase_management/grn_from_po_form.html", {
# # # #         "form": transport_form,
# # # #         "formset": item_formset,
# # # #         "grn": grn,
# # # #         "po": grn.purchase_order,
# # # #         "is_edit": True,
# # # #         "title": f"Receive GRN {grn.grn_number} (PO {grn.po_number})",
# # # #     })


# # # # # ============================================================
# # # # # GRN REGISTER
# # # # # ============================================================

# # # # @login_required
# # # # def grn_list(request):
# # # #     grns = get_grn_queryset().order_by("-grn_date", "-id")
# # # #     search = request.GET.get("q", "").strip()
# # # #     status = request.GET.get("status", "").strip()

# # # #     if search:
# # # #         grns = grns.filter(
# # # #             Q(grn_number__icontains=search)
# # # #             | Q(supplier__name__icontains=search)
# # # #             | Q(supplier__supplier_code__icontains=search)
# # # #             | Q(po_number__icontains=search)
# # # #             | Q(items__product__code__icontains=search)
# # # #             | Q(items__product__name__icontains=search)
# # # #             | Q(items__batch_lot_number__icontains=search)
# # # #         ).distinct()

# # # #     valid_statuses = {"PENDING", "RECEIVING", "COMPLETED", "CANCELLED"}
# # # #     if status in valid_statuses:
# # # #         grns = grns.filter(status=status)

# # # #     for grn in grns:
# # # #         items = list(grn.items.all())
# # # #         totals = calculate_grn_totals(items)
# # # #         grn.list_received_quantity = totals["received"]
# # # #         grn.list_accepted_quantity = totals["accepted"]
# # # #         grn.list_rejected_quantity = totals["rejected"]
# # # #         grn.list_deviation_quantity = totals["deviation"]
# # # #         grn.list_billed_quantity = totals["billed"]
# # # #         grn.list_unbilled_quantity = totals["unbilled"]
# # # #         grn.list_billing_status = calculate_billing_status(
# # # #             totals["received"], totals["billed"],
# # # #         )
# # # #         quality = get_quality_summary(items)
# # # #         grn.has_deviation = quality["has_deviation"]
# # # #         grn.pending_quality_count = quality["pending_count"]
# # # #         grn.pending_quality_quantity = quality["pending_quantity"]
# # # #         grn.quality_label = quality["quality_label"]

# # # #     return render(request, "purchase_management/grn_list.html", {
# # # #         "grns": grns,
# # # #         "search": search,
# # # #         "selected_status": status,
# # # #         "can_create_grn": False,
# # # #         "can_edit_grn": False,
# # # #         "can_post_grn": True,
# # # #         "can_update_quality": True,
# # # #         "can_update_billing": True,
# # # #     })


# # # # # ============================================================
# # # # # GRN PRINT
# # # # # ============================================================

# # # # @login_required
# # # # def grn_print(request, pk):
# # # #     grn = get_object_or_404(
# # # #         GoodsReceipt.objects.select_related("supplier")
# # # #         .prefetch_related("items__product", "invoices"),
# # # #         pk=pk,
# # # #     )
# # # #     return render(request, "purchase_management/grn_print.html", {"grn": grn})


# # # # # ============================================================
# # # # # GRN POST (manual safety valve)
# # # # # ============================================================

# # # # @login_required
# # # # @require_POST
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def grn_post(request, pk):
# # # #     grn = get_object_or_404(GoodsReceipt, pk=pk)
# # # #     try:
# # # #         with transaction.atomic():
# # # #             locked = GoodsReceipt.objects.select_for_update().get(pk=pk)
# # # #             locked.post()
# # # #         messages.success(request, f"{grn.grn_number} posted to stock.")
# # # #     except ValidationError as exc:
# # # #         messages.error(request, validation_error_text(exc))
# # # #     except Exception:
# # # #         logger.exception("GRN post failed")
# # # #         messages.error(request, "Unable to post GRN.")
# # # #     return redirect("purchase_management:grn_list")


# # # # # ============================================================
# # # # # QUALITY UPDATE
# # # # # ============================================================

# # # # @login_required
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def grn_quality_update(request, pk):
# # # #     grn = get_object_or_404(
# # # #         GoodsReceipt.objects.select_related("supplier")
# # # #         .prefetch_related("items__product"),
# # # #         pk=pk,
# # # #     )
# # # #     if grn.status != "COMPLETED":
# # # #         messages.error(request, "Quality updates are available only for completed GRNs.")
# # # #         return redirect("purchase_management:grn_list")

# # # #     if request.method == "POST":
# # # #         item_id = request.POST.get("item_id", "").strip()
# # # #         quality_status = request.POST.get("quality_status", "").strip().upper()
# # # #         quality_remarks = request.POST.get("quality_remarks", "").strip()
# # # #         try:
# # # #             if not item_id:
# # # #                 raise ValidationError("Select a GRN material.")
# # # #             if quality_status not in QUALITY_CHOICES:
# # # #                 raise ValidationError("Select a valid quality result.")
# # # #             if len(quality_remarks) > 250:
# # # #                 raise ValidationError("Quality remarks cannot exceed 250 characters.")

# # # #             with transaction.atomic():
# # # #                 locked_grn = GoodsReceipt.objects.select_for_update().get(pk=pk)
# # # #                 if locked_grn.status != "COMPLETED":
# # # #                     raise ValidationError("Only completed GRNs can receive quality updates.")

# # # #                 item = (GoodsReceiptItem.objects.select_for_update()
# # # #                         .select_related("product")
# # # #                         .filter(pk=item_id, receipt=locked_grn).first())
# # # #                 if item is None:
# # # #                     raise ValidationError("The selected material does not belong to this GRN.")
# # # #                 if (item.deviation_quantity or ZERO) <= ZERO:
# # # #                     raise ValidationError("This material has no deviation quantity.")
# # # #                 if (item.quality_updated_at is not None
# # # #                         and item.quality_status in {"ACCEPTED", "REJECTED"}):
# # # #                     raise ValidationError("A final quality decision has already been recorded.")

# # # #                 update_stock_after_quality_decision(locked_grn, item, quality_status)
# # # #                 GoodsReceiptItem.objects.filter(
# # # #                     pk=item.pk, receipt=locked_grn,
# # # #                 ).update(
# # # #                     quality_status=quality_status,
# # # #                     quality_remarks=quality_remarks,
# # # #                     quality_updated_at=timezone.now(),
# # # #                 )

# # # #             messages.success(
# # # #                 request,
# # # #                 f"Quality status for {item.product.code} updated to {quality_status}.",
# # # #             )
# # # #             refreshed = get_object_or_404(GoodsReceipt, pk=pk)
# # # #             if not get_quality_pending_items(refreshed).exists():
# # # #                 messages.success(
# # # #                     request,
# # # #                     "All deviation materials have received final quality decisions.",
# # # #                 )
# # # #                 return redirect("purchase_management:grn_list")
# # # #             return redirect("purchase_management:grn_quality_update", pk=pk)

# # # #         except ValidationError as exc:
# # # #             messages.error(request, validation_error_text(exc))
# # # #         except Exception:
# # # #             logger.exception("GRN quality update failed")
# # # #             messages.error(request, "Unable to update quality status.")

# # # #     grn.refresh_from_db()
# # # #     quality_items = get_quality_pending_items(grn)
# # # #     completed_quality_items = (
# # # #         grn.items
# # # #         .filter(deviation_quantity__gt=ZERO,
# # # #                 quality_updated_at__isnull=False,
# # # #                 quality_status__in=["ACCEPTED", "REJECTED"])
# # # #         .select_related("product").order_by("id")
# # # #     )
# # # #     return render(request, "purchase_management/grn_quality_update.html", {
# # # #         "grn": grn,
# # # #         "quality_items": quality_items,
# # # #         "completed_quality_items": completed_quality_items,
# # # #     })


# # # # # ============================================================
# # # # # BILLING REGISTER
# # # # # ============================================================

# # # # @login_required
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def material_billing(request):
# # # #     grn_items = (GoodsReceiptItem.objects
# # # #                  .filter(receipt__status="COMPLETED")
# # # #                  .select_related("receipt", "receipt__supplier", "product")
# # # #                  .order_by("-receipt__grn_date", "-receipt_id", "id"))
# # # #     search = request.GET.get("q", "").strip()
# # # #     status = request.GET.get("status", "").strip().upper()

# # # #     if search:
# # # #         grn_items = grn_items.filter(
# # # #             Q(receipt__grn_number__icontains=search)
# # # #             | Q(receipt__supplier__name__icontains=search)
# # # #             | Q(receipt__supplier__supplier_code__icontains=search)
# # # #             | Q(product__code__icontains=search)
# # # #             | Q(product__name__icontains=search)
# # # #             | Q(batch_lot_number__icontains=search)
# # # #             | Q(invoice_number__icontains=search)
# # # #         )
# # # #     if status not in {"UNBILLED", "PARTIALLY_BILLED", "FULLY_BILLED"}:
# # # #         status = ""

# # # #     rows = []
# # # #     total_received = total_billed = total_unbilled = ZERO
# # # #     for item in grn_items:
# # # #         received = item.received_quantity or ZERO
# # # #         billed = item.billed_quantity or ZERO
# # # #         unbilled = item.unbilled_quantity
# # # #         bstatus = item.billing_status
# # # #         if status and bstatus != status:
# # # #             continue
# # # #         qlabel, qcode = get_item_quality_display(item)
# # # #         rows.append({
# # # #             "item": item,
# # # #             "received_quantity": received,
# # # #             "billed_quantity": billed,
# # # #             "unbilled_quantity": unbilled,
# # # #             "billing_status": bstatus,
# # # #             "quality_label": qlabel,
# # # #             "quality_code": qcode,
# # # #             "quality_remarks": item.quality_remarks,
# # # #             "quality_updated_at": item.quality_updated_at,
# # # #         })
# # # #         total_received += received
# # # #         total_billed += billed
# # # #         total_unbilled += unbilled

# # # #     return render(request, "purchase_management/material_billing.html", {
# # # #         "rows": rows, "search": search, "selected_status": status,
# # # #         "total_received": total_received,
# # # #         "total_billed": total_billed,
# # # #         "total_unbilled": total_unbilled,
# # # #     })


# # # # @login_required
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def billing_update(request, pk):
# # # #     item = get_object_or_404(
# # # #         GoodsReceiptItem.objects.select_related("receipt", "receipt__supplier", "product"),
# # # #         pk=pk, receipt__status="COMPLETED",
# # # #     )
# # # #     if request.method == "POST":
# # # #         try:
# # # #             with transaction.atomic():
# # # #                 locked_item = (GoodsReceiptItem.objects.select_for_update()
# # # #                                .select_related("receipt", "receipt__supplier", "product")
# # # #                                .get(pk=pk, receipt__status="COMPLETED"))
# # # #                 form = BillingUpdateForm(request.POST, instance=locked_item)
# # # #                 if form.is_valid():
# # # #                     updated_item = form.save()
# # # #                     sync_posted_item_invoice_allocation(updated_item)
# # # #                     messages.success(
# # # #                         request,
# # # #                         f"Billing updated for {locked_item.product.code}.",
# # # #                     )
# # # #                     return redirect("purchase_management:material_billing")
# # # #                 messages.error(request, "Please correct the billing information.")
# # # #                 item = locked_item
# # # #         except ValidationError as exc:
# # # #             messages.error(request, validation_error_text(exc))
# # # #         except Exception:
# # # #             logger.exception("Billing update failed")
# # # #             messages.error(request, "Unable to update billing.")
# # # #         form = BillingUpdateForm(request.POST, instance=item)
# # # #     else:
# # # #         form = BillingUpdateForm(instance=item)
# # # #     return render(request, "purchase_management/billing_update_form.html",
# # # #                   {"form": form, "item": item})


# # # # @login_required
# # # # @require_POST
# # # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # # def grn_billing_update(request, pk):
# # # #     grn = get_object_or_404(GoodsReceipt, pk=pk)
# # # #     if grn.status != "COMPLETED":
# # # #         messages.error(request, "Billing is only available for completed GRNs.")
# # # #         return redirect("purchase_management:grn_list")
# # # #     item_id = request.POST.get("item_id", "").strip()
# # # #     if not item_id:
# # # #         messages.error(request, "No material selected.")
# # # #         return redirect("purchase_management:grn_list")
# # # #     try:
# # # #         with transaction.atomic():
# # # #             locked_grn = GoodsReceipt.objects.select_for_update().get(pk=pk)
# # # #             if locked_grn.status != "COMPLETED":
# # # #                 raise ValidationError("Billing is only available for completed GRNs.")
# # # #             item = (GoodsReceiptItem.objects.select_for_update()
# # # #                     .select_related("receipt", "receipt__supplier", "product")
# # # #                     .filter(pk=item_id, receipt=locked_grn).first())
# # # #             if item is None:
# # # #                 raise ValidationError("The selected material does not belong to this GRN.")
# # # #             form = BillingUpdateForm(request.POST, instance=item)
# # # #             if not form.is_valid():
# # # #                 raise ValidationError(form.errors)
# # # #             updated_item = form.save()
# # # #             sync_posted_item_invoice_allocation(updated_item)
# # # #             messages.success(
# # # #                 request,
# # # #                 f"Billing updated for {item.product.code}.",
# # # #             )
# # # #     except ValidationError as exc:
# # # #         messages.error(request, validation_error_text(exc))
# # # #     except Exception:
# # # #         logger.exception("Direct GRN billing update failed")
# # # #         messages.error(request, "Unable to update billing.")
# # # #     return redirect("purchase_management:grn_list")


# # # # @login_required
# # # # def department_stock(request):
# # # #     rows = (DepartmentStock.objects.select_related("product", "department")
# # # #             .order_by("warehouse", "department__name", "product__code"))
# # # #     return render(request, "purchase_management/department_stock.html",
# # # #                   {"rows": rows})


















# # # import logging
# # # from decimal import Decimal
# # # from uuid import uuid4

# # # from django.contrib import messages
# # # from django.contrib.auth.decorators import login_required
# # # from django.core.exceptions import ValidationError
# # # from django.db import IntegrityError, transaction
# # # from django.db.models import Q, Sum
# # # from django.shortcuts import get_object_or_404, redirect, render
# # # from django.utils import timezone
# # # from django.views.decorators.http import require_POST

# # # from products.models import WarehouseStock, StockMovement

# # # from accounts.permissions import role_required, warehouse_access_required

# # # from .models import (
# # #     Supplier, GoodsReceipt, GoodsReceiptItem,
# # #     GoodsReceiptInvoice, GoodsReceiptInvoiceAllocation,
# # #     DepartmentStock, PurchaseOrder, PurchaseOrderItem,
# # # )
# # # from .forms import (
# # #     SupplierForm, GoodsReceiptForm, GoodsReceiptItemFormSet,
# # #     BillingUpdateForm, PurchaseOrderForm, PurchaseOrderItemFormSet,
# # #     GoodsReceiptTransportForm,
# # #     GoodsReceiptBatchForm, make_batch_formset,
# # # )

# # # logger = logging.getLogger(__name__)
# # # ZERO = Decimal("0.000")
# # # BILLING_CHOICES = {"BILL", "UNBILLED"}
# # # QUALITY_CHOICES = {"ACCEPTED", "REJECTED", "DEVIATION"}


# # # # ============================================================
# # # # HELPERS
# # # # ============================================================

# # # def generate_grn_number():
# # #     """GRN references are system-controlled — always auto-generated."""
# # #     return f"AVG-GRN-{timezone.localdate():%Y%m}-{uuid4().hex[:8].upper()}"


# # # def generate_supplier_code():
# # #     for _ in range(10):
# # #         code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# # #         if not Supplier.objects.filter(supplier_code=code).exists():
# # #             return code
# # #     raise ValidationError("Unable to generate a unique supplier code.")


# # # def validation_error_text(exc):
# # #     if hasattr(exc, "messages"):
# # #         return "; ".join(str(m) for m in exc.messages)
# # #     return str(exc)


# # # def _profile(user):
# # #     return getattr(user, "profile", None)


# # # def get_grn_queryset():
# # #     return (GoodsReceipt.objects.select_related("supplier")
# # #             .prefetch_related("items", "items__product"))


# # # def get_quality_pending_items(grn):
# # #     return (grn.items.filter(deviation_quantity__gt=ZERO)
# # #             .filter(Q(quality_updated_at__isnull=True)
# # #                     | Q(quality_status__in=["PENDING", "DEVIATION"]))
# # #             .select_related("product").order_by("id"))


# # # def get_quality_summary(items):
# # #     summary = {
# # #         "has_deviation": False, "pending_count": 0,
# # #         "pending_quantity": ZERO, "accepted_quantity": ZERO,
# # #         "rejected_quantity": ZERO, "deviation_quantity": ZERO,
# # #         "quality_label": "Not Required",
# # #     }
# # #     for item in items:
# # #         qty = item.deviation_quantity or ZERO
# # #         if qty <= ZERO:
# # #             continue
# # #         summary["has_deviation"] = True
# # #         if (item.quality_updated_at is None
# # #                 or item.quality_status in {"PENDING", "DEVIATION"}):
# # #             summary["pending_count"] += 1
# # #             summary["pending_quantity"] += qty
# # #         elif item.quality_status == "ACCEPTED":
# # #             summary["accepted_quantity"] += qty
# # #         elif item.quality_status == "REJECTED":
# # #             summary["rejected_quantity"] += qty
# # #     if summary["pending_count"]:
# # #         summary["quality_label"] = "Pending"
# # #     elif summary["has_deviation"]:
# # #         summary["quality_label"] = "Completed"
# # #     return summary


# # # def get_item_quality_display(item):
# # #     dev = item.deviation_quantity or ZERO
# # #     if dev <= ZERO:
# # #         return "Not Required", "NOT_REQUIRED"
# # #     if (item.quality_updated_at is None
# # #             or item.quality_status in {"PENDING", "DEVIATION"}):
# # #         return "Pending", "PENDING"
# # #     labels = {"ACCEPTED": "Accepted", "REJECTED": "Rejected"}
# # #     return labels.get(item.quality_status, "Pending"), item.quality_status


# # # def calculate_grn_totals(items):
# # #     t = {"received": ZERO, "accepted": ZERO, "rejected": ZERO,
# # #          "deviation": ZERO, "billed": ZERO, "unbilled": ZERO}
# # #     for item in items:
# # #         t["received"] += item.received_quantity or ZERO
# # #         t["accepted"] += item.accepted_quantity or ZERO
# # #         t["rejected"] += item.rejected_quantity or ZERO
# # #         t["deviation"] += item.deviation_quantity or ZERO
# # #         t["billed"] += item.billed_quantity or ZERO
# # #     t["unbilled"] = max(ZERO, t["received"] - t["billed"])
# # #     return t


# # # def calculate_billing_status(received, billed):
# # #     if received <= ZERO or billed <= ZERO:
# # #         return "UNBILLED"
# # #     if billed >= received:
# # #         return "FULLY_BILLED"
# # #     return "PARTIALLY_BILLED"


# # # # ============================================================
# # # # GLOBAL GRN BILLING
# # # # ============================================================

# # # def get_global_billing_data(request, grn=None):
# # #     if request.method == "POST":
# # #         return {
# # #             "billing_option": request.POST.get(
# # #                 "billing_option", "UNBILLED"
# # #             ).strip().upper(),
# # #             "invoice_number": request.POST.get("invoice_number", "").strip(),
# # #             "invoice_date": request.POST.get("invoice_date", "").strip(),
# # #         }
# # #     data = {"billing_option": "UNBILLED", "invoice_number": "", "invoice_date": ""}
# # #     if grn is None:
# # #         return data
# # #     items = list(grn.items.all())
# # #     if not items:
# # #         return data
# # #     options = {item.billing_option for item in items}
# # #     data["billing_option"] = "BILL" if options == {"BILL"} else "UNBILLED"
# # #     invoice = grn.invoices.order_by("-invoice_date", "-id").first()
# # #     if invoice:
# # #         data["invoice_number"] = invoice.invoice_number
# # #         data["invoice_date"] = invoice.invoice_date.isoformat()
# # #     return data


# # # def parse_global_billing_data(data):
# # #     option = data.get("billing_option", "UNBILLED")
# # #     invoice_number = data.get("invoice_number", "").strip()
# # #     invoice_date_raw = data.get("invoice_date", "").strip()

# # #     if option not in BILLING_CHOICES:
# # #         raise ValidationError("Please select a valid Bill / Unbilled option.")
# # #     if option == "UNBILLED":
# # #         return {"billing_option": "UNBILLED", "invoice_number": "",
# # #                 "invoice_date": None}
# # #     if not invoice_number:
# # #         raise ValidationError(
# # #             "Invoice number is required when Bill is selected."
# # #         )
# # #     if not invoice_date_raw:
# # #         raise ValidationError(
# # #             "Invoice date is required when Bill is selected."
# # #         )
# # #     try:
# # #         invoice_date = timezone.datetime.strptime(
# # #             invoice_date_raw, "%Y-%m-%d"
# # #         ).date()
# # #     except (ValueError, TypeError):
# # #         raise ValidationError("Please enter a valid invoice date.")
# # #     if len(invoice_number) > 100:
# # #         raise ValidationError("Invoice number cannot exceed 100 characters.")
# # #     return {"billing_option": "BILL", "invoice_number": invoice_number,
# # #             "invoice_date": invoice_date}


# # # def apply_global_grn_billing(grn, billing_data, user=None):
# # #     data = parse_global_billing_data(billing_data)
# # #     items = list(grn.items.select_related("product").order_by("id"))
# # #     if not items:
# # #         raise ValidationError(
# # #             "Add at least one material before saving billing details."
# # #         )

# # #     if data["billing_option"] == "UNBILLED":
# # #         item_ids = [item.pk for item in items]
# # #         GoodsReceiptInvoiceAllocation.objects.filter(
# # #             grn_item_id__in=item_ids).delete()
# # #         for item in items:
# # #             item.billing_option = "UNBILLED"
# # #             item.billed_quantity = ZERO
# # #             item.invoice_number = ""
# # #             item.invoice_date = None
# # #             item.save(update_fields=[
# # #                 "billing_option", "billed_quantity",
# # #                 "invoice_number", "invoice_date",
# # #             ])
# # #         return

# # #     invoice, created = (
# # #         GoodsReceiptInvoice.objects.select_for_update().get_or_create(
# # #             supplier=grn.supplier,
# # #             invoice_number=data["invoice_number"],
# # #             defaults={
# # #                 "receipt": grn,
# # #                 "invoice_date": data["invoice_date"],
# # #                 "created_by": (user if user and user.is_authenticated else None),
# # #             },
# # #         )
# # #     )
# # #     if invoice.receipt_id != grn.pk:
# # #         raise ValidationError(
# # #             "This supplier invoice number is already linked to another GRN."
# # #         )
# # #     if not created:
# # #         invoice.invoice_date = data["invoice_date"]
# # #         invoice.save(update_fields=["invoice_date"])

# # #     item_ids = [item.pk for item in items]
# # #     GoodsReceiptInvoiceAllocation.objects.filter(
# # #         grn_item_id__in=item_ids).exclude(invoice=invoice).delete()

# # #     for item in items:
# # #         billed_quantity = item.received_quantity or ZERO
# # #         if billed_quantity <= ZERO:
# # #             continue
# # #         item.billing_option = "BILL"
# # #         item.billed_quantity = billed_quantity
# # #         item.invoice_number = invoice.invoice_number
# # #         item.invoice_date = invoice.invoice_date
# # #         item.save(update_fields=[
# # #             "billing_option", "billed_quantity",
# # #             "invoice_number", "invoice_date",
# # #         ])
# # #         GoodsReceiptInvoiceAllocation.objects.update_or_create(
# # #             invoice=invoice, grn_item=item,
# # #             defaults={"billed_quantity": billed_quantity,
# # #                       "remarks": "Global GRN invoice allocation"},
# # #         )


# # # def sync_posted_item_invoice_allocation(item):
# # #     item = (GoodsReceiptItem.objects
# # #             .select_related("receipt", "receipt__supplier")
# # #             .get(pk=item.pk))
# # #     if item.receipt.status != "COMPLETED":
# # #         raise ValidationError(
# # #             "Invoice allocation is available only for completed GRNs."
# # #         )
# # #     allocations = GoodsReceiptInvoiceAllocation.objects.filter(grn_item=item)
# # #     if item.billing_option == "UNBILLED" or item.billed_quantity <= ZERO:
# # #         allocations.delete()
# # #         return
# # #     if not item.invoice_number or not item.invoice_date:
# # #         raise ValidationError(
# # #             "Invoice number and date are required for billed materials."
# # #         )

# # #     invoice, created = (
# # #         GoodsReceiptInvoice.objects.select_for_update().get_or_create(
# # #             supplier=item.receipt.supplier,
# # #             invoice_number=item.invoice_number,
# # #             defaults={"receipt": item.receipt,
# # #                       "invoice_date": item.invoice_date},
# # #         )
# # #     )
# # #     if invoice.receipt_id != item.receipt_id:
# # #         raise ValidationError(
# # #             "This supplier invoice is already linked to another GRN."
# # #         )
# # #     if not created and invoice.invoice_date != item.invoice_date:
# # #         invoice.invoice_date = item.invoice_date
# # #         invoice.save(update_fields=["invoice_date"])
# # #     allocations.exclude(invoice=invoice).delete()
# # #     GoodsReceiptInvoiceAllocation.objects.update_or_create(
# # #         invoice=invoice, grn_item=item,
# # #         defaults={"billed_quantity": item.billed_quantity,
# # #                   "remarks": "Billing register allocation"},
# # #     )


# # # # ============================================================
# # # # STOCK / QUALITY HELPERS
# # # # ============================================================

# # # def update_stock_after_quality_decision(grn, item, quality_status):
# # #     quantity = item.deviation_quantity or ZERO
# # #     if quantity <= ZERO:
# # #         raise ValidationError("This material has no deviation quantity.")
# # #     if quality_status not in QUALITY_CHOICES:
# # #         raise ValidationError("Invalid quality decision.")
# # #     if quality_status == "DEVIATION":
# # #         return
# # #     stock = (WarehouseStock.objects.select_for_update()
# # #              .filter(product_id=item.product_id,
# # #                      warehouse=grn.warehouse).first())
# # #     if stock is None:
# # #         raise ValidationError("Warehouse stock record was not found.")
# # #     if stock.qc_hold_quantity < quantity:
# # #         raise ValidationError(
# # #             "QC hold quantity is less than GRN deviation quantity."
# # #         )
# # #     stock.qc_hold_quantity -= quantity
# # #     stock.save(update_fields=["qc_hold_quantity", "updated_at"])
# # #     if quality_status == "REJECTED":
# # #         StockMovement.objects.create(
# # #             warehouse_stock=stock,
# # #             movement_type="ADJUSTMENT_OUT",
# # #             quantity=quantity,
# # #             reference=grn.grn_number,
# # #             notes=(f"Rejected deviation material; GRN {grn.grn_number}; "
# # #                    f"Product {item.product.code}")[:250],
# # #         )


# # # # ============================================================
# # # # ROLE-AWARE DASHBOARD
# # # # ============================================================

# # # @login_required
# # # def dashboard(request):
# # #     profile = _profile(request.user)

# # #     if profile and profile.is_warehouse_role and not profile.is_ho_admin:
# # #         qs = (GoodsReceipt.objects
# # #               .select_related("supplier", "purchase_order")
# # #               .order_by("-grn_date", "-id"))
# # #         if not profile.can_view_all_warehouses:
# # #             qs = qs.filter(warehouse=profile.location)

# # #         return render(request, "purchase_management/dashboard.html", {
# # #             "warehouse_mode": True,
# # #             "pending_count": qs.filter(
# # #                 status__in=["PENDING", "RECEIVING"]
# # #             ).count(),
# # #             "completed_count": qs.filter(status="COMPLETED").count(),
# # #             "recent_grns": qs[:50],
# # #         })

# # #     context = {
# # #         "warehouse_mode": False,
# # #         "active_suppliers": Supplier.objects.filter(is_active=True).count(),
# # #         "total_supplier_count": Supplier.objects.count(),
# # #         "total_grns": GoodsReceipt.objects.count(),
# # #         "pending_grns": GoodsReceipt.objects.filter(
# # #             status__in=["PENDING", "RECEIVING"]
# # #         ).count(),
# # #         "completed_grns": GoodsReceipt.objects.filter(status="COMPLETED").count(),
# # #         "cancelled_grns": GoodsReceipt.objects.filter(status="CANCELLED").count(),
# # #         "recent_grns": (GoodsReceipt.objects.select_related("supplier")
# # #                         .order_by("-grn_date", "-id")[:10]),
# # #         "total_pos": PurchaseOrder.objects.count(),
# # #         "open_pos": PurchaseOrder.objects.filter(status="OPEN").count(),
# # #         "recent_pos": (PurchaseOrder.objects.select_related("supplier")
# # #                        .order_by("-po_date", "-id")[:10]),
# # #         "can_create_po": True,
# # #     }
# # #     return render(request, "purchase_management/dashboard.html", context)


# # # # ============================================================
# # # # SUPPLIER
# # # # ============================================================

# # # @login_required
# # # def supplier_list(request):
# # #     search = request.GET.get("q", "").strip()
# # #     suppliers = Supplier.objects.all().order_by("name")
# # #     if search:
# # #         suppliers = suppliers.filter(
# # #             Q(supplier_code__icontains=search) | Q(name__icontains=search)
# # #             | Q(gstin__icontains=search) | Q(phone__icontains=search)
# # #             | Q(email__icontains=search) | Q(city__icontains=search)
# # #         )
# # #     return render(request, "purchase_management/supplier_list.html",
# # #                   {"suppliers": suppliers, "search": search})


# # # @login_required
# # # def supplier_create(request):
# # #     form = SupplierForm(request.POST or None)
# # #     if request.method == "POST" and form.is_valid():
# # #         try:
# # #             with transaction.atomic():
# # #                 supplier = form.save(commit=False)
# # #                 if not supplier.supplier_code:
# # #                     supplier.supplier_code = generate_supplier_code()
# # #                 supplier.is_active = True
# # #                 supplier.full_clean()
# # #                 supplier.save()
# # #             messages.success(
# # #                 request,
# # #                 f"Supplier {supplier.name} created. "
# # #                 f"Code: {supplier.supplier_code}",
# # #             )
# # #             return redirect("purchase_management:supplier_list")
# # #         except IntegrityError:
# # #             messages.error(request, "Supplier code already exists.")
# # #         except ValidationError as exc:
# # #             messages.error(request, validation_error_text(exc))
# # #         except Exception:
# # #             logger.exception("Supplier create failed")
# # #             messages.error(request, "Unable to create supplier.")
# # #     return render(request, "purchase_management/supplier_form.html",
# # #                   {"form": form, "title": "Add Supplier", "supplier": None})


# # # # ============================================================
# # # # PO (Head Office) — PO number entered manually by user
# # # # ============================================================

# # # @login_required
# # # def po_list(request):
# # #     pos = (PurchaseOrder.objects.select_related("supplier")
# # #            .prefetch_related("items", "items__product")
# # #            .order_by("-po_date", "-id"))
# # #     search = request.GET.get("q", "").strip()
# # #     status = request.GET.get("status", "").strip()

# # #     if search:
# # #         pos = pos.filter(
# # #             Q(po_number__icontains=search)
# # #             | Q(supplier__name__icontains=search)
# # #             | Q(supplier__supplier_code__icontains=search)
# # #             | Q(items__product__code__icontains=search)
# # #             | Q(items__product__name__icontains=search)
# # #             | Q(items__grade__icontains=search)
# # #         ).distinct()
# # #     if status in {"DRAFT", "OPEN", "PARTIAL", "COMPLETED", "CANCELLED"}:
# # #         pos = pos.filter(status=status)

# # #     return render(request, "purchase_management/po_list.html",
# # #                   {"pos": pos, "search": search, "selected_status": status})


# # # @login_required
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def po_create(request):
# # #     po = PurchaseOrder()
# # #     form = PurchaseOrderForm(request.POST or None, instance=po)
# # #     formset = PurchaseOrderItemFormSet(
# # #         request.POST or None, instance=po, prefix="items",
# # #     )

# # #     if request.method == "POST":
# # #         if form.is_valid() and formset.is_valid():
# # #             try:
# # #                 with transaction.atomic():
# # #                     po = form.save(commit=False)

# # #                     # po_number comes from the form — user enters it.
# # #                     # clean_po_number() validated non-blank + uniqueness.

# # #                     if not po.created_by_id:
# # #                         po.created_by = request.user
# # #                     if po.status == "DRAFT":
# # #                         po.status = "OPEN"

# # #                     po.full_clean()
# # #                     po.save()

# # #                     formset.instance = po
# # #                     formset.save()

# # #                     # AUTO-CREATE ONE GRN REFERENCE PER PO
# # #                     GoodsReceipt.objects.create(
# # #                         supplier=po.supplier,
# # #                         warehouse=po.warehouse,
# # #                         purchase_order=po,
# # #                         po_number=po.po_number,
# # #                         po_date=po.po_date,
# # #                         grn_number=generate_grn_number(),
# # #                         grn_date=timezone.localdate(),
# # #                         status="PENDING",
# # #                     )

# # #                 messages.success(
# # #                     request,
# # #                     f"PO {po.po_number} created. "
# # #                     "GRN reference auto-generated.",
# # #                 )
# # #                 return redirect("purchase_management:po_list")

# # #             except ValidationError as exc:
# # #                 messages.error(request, validation_error_text(exc))
# # #             except IntegrityError as exc:
# # #                 logger.exception("PO create IntegrityError: %s", exc)
# # #                 messages.error(
# # #                     request,
# # #                     f"PO could not be saved: {exc}. "
# # #                     "The PO number may already exist — try a different one.",
# # #                 )
# # #             except Exception:
# # #                 logger.exception("PO create failed")
# # #                 messages.error(request, "Unable to save Purchase Order.")

# # #     return render(request, "purchase_management/po_form.html", {
# # #         "form": form, "formset": formset, "po": po,
# # #         "is_edit": False, "title": "New Purchase Order",
# # #     })


# # # @login_required
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def po_edit(request, pk):
# # #     po = get_object_or_404(
# # #         PurchaseOrder.objects.select_related("supplier"), pk=pk,
# # #     )
# # #     if po.status in {"COMPLETED", "CANCELLED"}:
# # #         messages.error(request, "Completed or cancelled POs cannot be edited.")
# # #         return redirect("purchase_management:po_list")

# # #     form = PurchaseOrderForm(request.POST or None, instance=po)
# # #     formset = PurchaseOrderItemFormSet(
# # #         request.POST or None, instance=po, prefix="items",
# # #     )

# # #     if request.method == "POST":
# # #         if form.is_valid() and formset.is_valid():
# # #             try:
# # #                 with transaction.atomic():
# # #                     locked = (PurchaseOrder.objects.select_for_update()
# # #                               .get(pk=pk))
# # #                     if locked.status in {"COMPLETED", "CANCELLED"}:
# # #                         raise ValidationError("This PO is no longer editable.")

# # #                     updated = form.save(commit=False)
# # #                     updated.pk = locked.pk
# # #                     updated.created_by_id = locked.created_by_id
# # #                     updated.full_clean()
# # #                     updated.save()

# # #                     formset.instance = updated
# # #                     formset.save()

# # #                     # Sync PENDING GRN header when PO changes
# # #                     GoodsReceipt.objects.filter(
# # #                         purchase_order=updated, status="PENDING",
# # #                     ).update(
# # #                         supplier=updated.supplier,
# # #                         warehouse=updated.warehouse,
# # #                         po_number=updated.po_number,
# # #                         po_date=updated.po_date,
# # #                     )

# # #                 messages.success(request, f"PO {po.po_number} updated.")
# # #                 return redirect("purchase_management:po_list")

# # #             except ValidationError as exc:
# # #                 messages.error(request, validation_error_text(exc))
# # #             except IntegrityError as exc:
# # #                 logger.exception("PO update IntegrityError: %s", exc)
# # #                 messages.error(
# # #                     request,
# # #                     f"PO could not be updated: {exc}. "
# # #                     "The PO number may already exist — try a different one.",
# # #                 )
# # #             except Exception:
# # #                 logger.exception("PO update failed")
# # #                 messages.error(request, "Unable to update Purchase Order.")

# # #     return render(request, "purchase_management/po_form.html", {
# # #         "form": form, "formset": formset, "po": po,
# # #         "is_edit": True, "title": "Edit Purchase Order",
# # #     })


# # # @login_required
# # # def po_detail(request, pk):
# # #     po = get_object_or_404(
# # #         PurchaseOrder.objects.select_related("supplier")
# # #         .prefetch_related("items__product", "goods_receipts"),
# # #         pk=pk,
# # #     )
# # #     return render(request, "purchase_management/po_detail.html", {"po": po})


# # # # ============================================================
# # # # WAREHOUSE GRN RECEIVE — multi-batch per product
# # # # ============================================================

# # # @login_required
# # # @warehouse_access_required
# # # def grn_receive(request, grn_pk):
# # #     grn = get_object_or_404(
# # #         GoodsReceipt.objects
# # #         .select_related("purchase_order", "supplier")
# # #         .prefetch_related("purchase_order__items__product"),
# # #         pk=grn_pk,
# # #     )

# # #     if grn.status not in {"PENDING", "RECEIVING"}:
# # #         messages.error(request, "This GRN is not open for receiving.")
# # #         return redirect("purchase_management:dashboard")

# # #     profile = _profile(request.user)
# # #     if (profile and not profile.can_view_all_warehouses
# # #             and grn.warehouse != profile.location):
# # #         messages.error(request, "This GRN is not assigned to your warehouse.")
# # #         return redirect("purchase_management:dashboard")

# # #     po = grn.purchase_order
# # #     if po is None:
# # #         messages.error(request, "This GRN is not linked to a PO.")
# # #         return redirect("purchase_management:dashboard")

# # #     # Header form (transport details)
# # #     transport_form = GoodsReceiptTransportForm(
# # #         request.POST or None, instance=grn, user=request.user,
# # #     )

# # #     po_items = list(po.items.select_related("product").order_by("id"))

# # #     # Build one formset per PO item
# # #     batch_formsets = []
# # #     for poi in po_items:
# # #         fs = make_batch_formset(
# # #             grn, poi,
# # #             data=(request.POST if request.method == "POST" else None),
# # #         )
# # #         batch_formsets.append((poi, fs))

# # #     # ---- Handle POST ----
# # #     if request.method == "POST":
# # #         action = request.POST.get("action", "save")

# # #         formsets_valid = all(fs.is_valid() for _, fs in batch_formsets)

# # #         if transport_form.is_valid() and formsets_valid:
# # #             try:
# # #                 with transaction.atomic():
# # #                     locked = (GoodsReceipt.objects.select_for_update()
# # #                               .select_related("purchase_order")
# # #                               .get(pk=grn.pk))
# # #                     if locked.status not in {"PENDING", "RECEIVING"}:
# # #                         raise ValidationError("This GRN is no longer open.")

# # #                     # Save header
# # #                     updated = transport_form.save(commit=False)
# # #                     updated.pk = locked.pk
# # #                     updated.supplier = locked.supplier
# # #                     updated.warehouse = locked.warehouse
# # #                     updated.purchase_order = locked.purchase_order
# # #                     updated.po_number = locked.po_number
# # #                     updated.po_date = locked.po_date
# # #                     updated.grn_number = locked.grn_number
# # #                     updated.full_clean()
# # #                     updated.save()

# # #                     # Save each product's formset
# # #                     for poi, fs in batch_formsets:
# # #                         fs.instance = updated
# # #                         for form in fs.forms:
# # #                             if (hasattr(form, "cleaned_data")
# # #                                     and form.cleaned_data
# # #                                     and not form.cleaned_data.get("DELETE")):
# # #                                 form.instance.product = poi.product
# # #                                 form.instance.po_item = poi
# # #                         fs.save()

# # #                     # If submit: increment PO item received_quantity + post stock
# # #                     if action == "submit":
# # #                         for poi in po_items:
# # #                             total_received = (
# # #                                 updated.items.filter(po_item=poi)
# # #                                 .aggregate(t=Sum("received_quantity"))["t"]
# # #                                 or ZERO
# # #                             )
# # #                             if total_received > ZERO:
# # #                                 poi_lock = (PurchaseOrderItem.objects
# # #                                             .select_for_update()
# # #                                             .get(pk=poi.pk))
# # #                                 poi_lock.received_quantity = total_received
# # #                                 poi_lock.save(
# # #                                     update_fields=["received_quantity"],
# # #                                 )

# # #                         updated.submit_and_post(request.user)
# # #                         locked.purchase_order.refresh_status()
# # #                         messages.success(
# # #                             request,
# # #                             f"GRN {updated.grn_number} received. "
# # #                             "Stock updated.",
# # #                         )
# # #                         return redirect("purchase_management:dashboard")
# # #                     else:
# # #                         updated.start_receiving(request.user)
# # #                         messages.success(
# # #                             request,
# # #                             f"GRN {updated.grn_number} saved as receiving draft.",
# # #                         )
# # #                         return redirect(
# # #                             "purchase_management:grn_receive",
# # #                             grn_pk=updated.pk,
# # #                         )

# # #             except ValidationError as exc:
# # #                 messages.error(request, validation_error_text(exc))
# # #             except IntegrityError as exc:
# # #                 logger.exception("GRN receive IntegrityError: %s", exc)
# # #                 messages.error(request, f"Save failed: {exc}")
# # #             except Exception:
# # #                 logger.exception("GRN receive failed")
# # #                 messages.error(request, "Unable to save GRN.")

# # #     return render(request, "purchase_management/grn_from_po_form.html", {
# # #         "grn": grn,
# # #         "po": po,
# # #         "transport_form": transport_form,
# # #         "batch_formsets": batch_formsets,
# # #         "po_items": po_items,
# # #         "title": f"Receive GRN {grn.grn_number} (PO {grn.po_number})",
# # #     })


# # # # ============================================================
# # # # GRN REGISTER
# # # # ============================================================

# # # @login_required
# # # def grn_list(request):
# # #     grns = get_grn_queryset().order_by("-grn_date", "-id")
# # #     search = request.GET.get("q", "").strip()
# # #     status = request.GET.get("status", "").strip()

# # #     if search:
# # #         grns = grns.filter(
# # #             Q(grn_number__icontains=search)
# # #             | Q(supplier__name__icontains=search)
# # #             | Q(supplier__supplier_code__icontains=search)
# # #             | Q(po_number__icontains=search)
# # #             | Q(items__product__code__icontains=search)
# # #             | Q(items__product__name__icontains=search)
# # #             | Q(items__batch_lot_number__icontains=search)
# # #         ).distinct()

# # #     valid_statuses = {"PENDING", "RECEIVING", "COMPLETED", "CANCELLED"}
# # #     if status in valid_statuses:
# # #         grns = grns.filter(status=status)

# # #     for grn in grns:
# # #         items = list(grn.items.all())
# # #         totals = calculate_grn_totals(items)
# # #         grn.list_received_quantity = totals["received"]
# # #         grn.list_accepted_quantity = totals["accepted"]
# # #         grn.list_rejected_quantity = totals["rejected"]
# # #         grn.list_deviation_quantity = totals["deviation"]
# # #         grn.list_billed_quantity = totals["billed"]
# # #         grn.list_unbilled_quantity = totals["unbilled"]
# # #         grn.list_billing_status = calculate_billing_status(
# # #             totals["received"], totals["billed"],
# # #         )
# # #         quality = get_quality_summary(items)
# # #         grn.has_deviation = quality["has_deviation"]
# # #         grn.pending_quality_count = quality["pending_count"]
# # #         grn.pending_quality_quantity = quality["pending_quantity"]
# # #         grn.quality_label = quality["quality_label"]

# # #     return render(request, "purchase_management/grn_list.html", {
# # #         "grns": grns,
# # #         "search": search,
# # #         "selected_status": status,
# # #         "can_create_grn": False,
# # #         "can_edit_grn": False,
# # #         "can_post_grn": True,
# # #         "can_update_quality": True,
# # #         "can_update_billing": True,
# # #     })


# # # # ============================================================
# # # # GRN PRINT
# # # # ============================================================

# # # @login_required
# # # def grn_print(request, pk):
# # #     grn = get_object_or_404(
# # #         GoodsReceipt.objects.select_related("supplier")
# # #         .prefetch_related("items__product", "invoices"),
# # #         pk=pk,
# # #     )
# # #     return render(request, "purchase_management/grn_print.html", {"grn": grn})


# # # # ============================================================
# # # # GRN POST (manual safety valve)
# # # # ============================================================

# # # @login_required
# # # @require_POST
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def grn_post(request, pk):
# # #     grn = get_object_or_404(GoodsReceipt, pk=pk)
# # #     try:
# # #         with transaction.atomic():
# # #             locked = GoodsReceipt.objects.select_for_update().get(pk=pk)
# # #             locked.post()
# # #         messages.success(request, f"{grn.grn_number} posted to stock.")
# # #     except ValidationError as exc:
# # #         messages.error(request, validation_error_text(exc))
# # #     except Exception:
# # #         logger.exception("GRN post failed")
# # #         messages.error(request, "Unable to post GRN.")
# # #     return redirect("purchase_management:grn_list")


# # # # ============================================================
# # # # QUALITY UPDATE
# # # # ============================================================

# # # @login_required
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def grn_quality_update(request, pk):
# # #     grn = get_object_or_404(
# # #         GoodsReceipt.objects.select_related("supplier")
# # #         .prefetch_related("items__product"),
# # #         pk=pk,
# # #     )
# # #     if grn.status != "COMPLETED":
# # #         messages.error(
# # #             request,
# # #             "Quality updates are available only for completed GRNs.",
# # #         )
# # #         return redirect("purchase_management:grn_list")

# # #     if request.method == "POST":
# # #         item_id = request.POST.get("item_id", "").strip()
# # #         quality_status = request.POST.get("quality_status", "").strip().upper()
# # #         quality_remarks = request.POST.get("quality_remarks", "").strip()
# # #         try:
# # #             if not item_id:
# # #                 raise ValidationError("Select a GRN material.")
# # #             if quality_status not in QUALITY_CHOICES:
# # #                 raise ValidationError("Select a valid quality result.")
# # #             if len(quality_remarks) > 250:
# # #                 raise ValidationError(
# # #                     "Quality remarks cannot exceed 250 characters."
# # #                 )

# # #             with transaction.atomic():
# # #                 locked_grn = (GoodsReceipt.objects.select_for_update()
# # #                               .get(pk=pk))
# # #                 if locked_grn.status != "COMPLETED":
# # #                     raise ValidationError(
# # #                         "Only completed GRNs can receive quality updates."
# # #                     )

# # #                 item = (GoodsReceiptItem.objects.select_for_update()
# # #                         .select_related("product")
# # #                         .filter(pk=item_id, receipt=locked_grn).first())
# # #                 if item is None:
# # #                     raise ValidationError(
# # #                         "The selected material does not belong to this GRN."
# # #                     )
# # #                 if (item.deviation_quantity or ZERO) <= ZERO:
# # #                     raise ValidationError(
# # #                         "This material has no deviation quantity."
# # #                     )
# # #                 if (item.quality_updated_at is not None
# # #                         and item.quality_status in {"ACCEPTED", "REJECTED"}):
# # #                     raise ValidationError(
# # #                         "A final quality decision has already been recorded."
# # #                     )

# # #                 update_stock_after_quality_decision(
# # #                     locked_grn, item, quality_status,
# # #                 )
# # #                 GoodsReceiptItem.objects.filter(
# # #                     pk=item.pk, receipt=locked_grn,
# # #                 ).update(
# # #                     quality_status=quality_status,
# # #                     quality_remarks=quality_remarks,
# # #                     quality_updated_at=timezone.now(),
# # #                 )

# # #             messages.success(
# # #                 request,
# # #                 f"Quality status for {item.product.code} "
# # #                 f"updated to {quality_status}.",
# # #             )
# # #             refreshed = get_object_or_404(GoodsReceipt, pk=pk)
# # #             if not get_quality_pending_items(refreshed).exists():
# # #                 messages.success(
# # #                     request,
# # #                     "All deviation materials have received final "
# # #                     "quality decisions.",
# # #                 )
# # #                 return redirect("purchase_management:grn_list")
# # #             return redirect("purchase_management:grn_quality_update", pk=pk)

# # #         except ValidationError as exc:
# # #             messages.error(request, validation_error_text(exc))
# # #         except Exception:
# # #             logger.exception("GRN quality update failed")
# # #             messages.error(request, "Unable to update quality status.")

# # #     grn.refresh_from_db()
# # #     quality_items = get_quality_pending_items(grn)
# # #     completed_quality_items = (
# # #         grn.items
# # #         .filter(deviation_quantity__gt=ZERO,
# # #                 quality_updated_at__isnull=False,
# # #                 quality_status__in=["ACCEPTED", "REJECTED"])
# # #         .select_related("product").order_by("id")
# # #     )
# # #     return render(request, "purchase_management/grn_quality_update.html", {
# # #         "grn": grn,
# # #         "quality_items": quality_items,
# # #         "completed_quality_items": completed_quality_items,
# # #     })


# # # # ============================================================
# # # # BILLING REGISTER
# # # # ============================================================

# # # @login_required
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def material_billing(request):
# # #     grn_items = (GoodsReceiptItem.objects
# # #                  .filter(receipt__status="COMPLETED")
# # #                  .select_related("receipt", "receipt__supplier", "product")
# # #                  .order_by("-receipt__grn_date", "-receipt_id", "id"))
# # #     search = request.GET.get("q", "").strip()
# # #     status = request.GET.get("status", "").strip().upper()

# # #     if search:
# # #         grn_items = grn_items.filter(
# # #             Q(receipt__grn_number__icontains=search)
# # #             | Q(receipt__supplier__name__icontains=search)
# # #             | Q(receipt__supplier__supplier_code__icontains=search)
# # #             | Q(product__code__icontains=search)
# # #             | Q(product__name__icontains=search)
# # #             | Q(batch_lot_number__icontains=search)
# # #             | Q(invoice_number__icontains=search)
# # #         )
# # #     if status not in {"UNBILLED", "PARTIALLY_BILLED", "FULLY_BILLED"}:
# # #         status = ""

# # #     rows = []
# # #     total_received = total_billed = total_unbilled = ZERO
# # #     for item in grn_items:
# # #         received = item.received_quantity or ZERO
# # #         billed = item.billed_quantity or ZERO
# # #         unbilled = item.unbilled_quantity
# # #         bstatus = item.billing_status
# # #         if status and bstatus != status:
# # #             continue
# # #         qlabel, qcode = get_item_quality_display(item)
# # #         rows.append({
# # #             "item": item,
# # #             "received_quantity": received,
# # #             "billed_quantity": billed,
# # #             "unbilled_quantity": unbilled,
# # #             "billing_status": bstatus,
# # #             "quality_label": qlabel,
# # #             "quality_code": qcode,
# # #             "quality_remarks": item.quality_remarks,
# # #             "quality_updated_at": item.quality_updated_at,
# # #         })
# # #         total_received += received
# # #         total_billed += billed
# # #         total_unbilled += unbilled

# # #     return render(request, "purchase_management/material_billing.html", {
# # #         "rows": rows, "search": search, "selected_status": status,
# # #         "total_received": total_received,
# # #         "total_billed": total_billed,
# # #         "total_unbilled": total_unbilled,
# # #     })


# # # @login_required
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def billing_update(request, pk):
# # #     item = get_object_or_404(
# # #         GoodsReceiptItem.objects.select_related(
# # #             "receipt", "receipt__supplier", "product"
# # #         ),
# # #         pk=pk, receipt__status="COMPLETED",
# # #     )
# # #     if request.method == "POST":
# # #         try:
# # #             with transaction.atomic():
# # #                 locked_item = (GoodsReceiptItem.objects.select_for_update()
# # #                                .select_related(
# # #                                    "receipt", "receipt__supplier", "product"
# # #                                )
# # #                                .get(pk=pk, receipt__status="COMPLETED"))
# # #                 form = BillingUpdateForm(request.POST, instance=locked_item)
# # #                 if form.is_valid():
# # #                     updated_item = form.save()
# # #                     sync_posted_item_invoice_allocation(updated_item)
# # #                     messages.success(
# # #                         request,
# # #                         f"Billing updated for {locked_item.product.code}.",
# # #                     )
# # #                     return redirect("purchase_management:material_billing")
# # #                 messages.error(request, "Please correct the billing information.")
# # #                 item = locked_item
# # #         except ValidationError as exc:
# # #             messages.error(request, validation_error_text(exc))
# # #         except Exception:
# # #             logger.exception("Billing update failed")
# # #             messages.error(request, "Unable to update billing.")
# # #         form = BillingUpdateForm(request.POST, instance=item)
# # #     else:
# # #         form = BillingUpdateForm(instance=item)
# # #     return render(request, "purchase_management/billing_update_form.html",
# # #                   {"form": form, "item": item})


# # # @login_required
# # # @require_POST
# # # @role_required("SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER")
# # # def grn_billing_update(request, pk):
# # #     grn = get_object_or_404(GoodsReceipt, pk=pk)
# # #     if grn.status != "COMPLETED":
# # #         messages.error(
# # #             request, "Billing is only available for completed GRNs."
# # #         )
# # #         return redirect("purchase_management:grn_list")
# # #     item_id = request.POST.get("item_id", "").strip()
# # #     if not item_id:
# # #         messages.error(request, "No material selected.")
# # #         return redirect("purchase_management:grn_list")
# # #     try:
# # #         with transaction.atomic():
# # #             locked_grn = GoodsReceipt.objects.select_for_update().get(pk=pk)
# # #             if locked_grn.status != "COMPLETED":
# # #                 raise ValidationError(
# # #                     "Billing is only available for completed GRNs."
# # #                 )
# # #             item = (GoodsReceiptItem.objects.select_for_update()
# # #                     .select_related(
# # #                         "receipt", "receipt__supplier", "product"
# # #                     )
# # #                     .filter(pk=item_id, receipt=locked_grn).first())
# # #             if item is None:
# # #                 raise ValidationError(
# # #                     "The selected material does not belong to this GRN."
# # #                 )
# # #             form = BillingUpdateForm(request.POST, instance=item)
# # #             if not form.is_valid():
# # #                 raise ValidationError(form.errors)
# # #             updated_item = form.save()
# # #             sync_posted_item_invoice_allocation(updated_item)
# # #             messages.success(
# # #                 request,
# # #                 f"Billing updated for {item.product.code}.",
# # #             )
# # #     except ValidationError as exc:
# # #         messages.error(request, validation_error_text(exc))
# # #     except Exception:
# # #         logger.exception("Direct GRN billing update failed")
# # #         messages.error(request, "Unable to update billing.")
# # #     return redirect("purchase_management:grn_list")


# # # @login_required
# # # def department_stock(request):
# # #     rows = (DepartmentStock.objects.select_related("product", "department")
# # #             .order_by("warehouse", "department__name", "product__code"))
# # #     return render(request, "purchase_management/department_stock.html",
# # #                   {"rows": rows})




















# # import logging
# # from decimal import Decimal

# # from django.contrib import messages
# # from django.contrib.auth.decorators import login_required
# # from django.core.exceptions import PermissionDenied, ValidationError
# # from django.db import transaction
# # from django.db.models import Q, Sum
# # from django.shortcuts import get_object_or_404, redirect, render
# # from django.utils import timezone
# # from django.views.decorators.http import require_POST

# # from products.models import Product, WarehouseStock, StockMovement

# # from .forms import (
# #     SupplierForm,
# #     PurchaseOrderForm,
# #     PurchaseOrderItemFormSet,
# #     GoodsReceiptTransportForm,
# #     BillingUpdateForm,
# #     make_batch_formset,
# # )
# # from .models import (
# #     Supplier,
# #     PurchaseOrder,
# #     PurchaseOrderItem,
# #     GoodsReceipt,
# #     GoodsReceiptItem,
# #     DepartmentStock,
# # )

# # logger = logging.getLogger(__name__)

# # ZERO = Decimal("0.000")

# # ADMIN_ROLES = {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}
# # RECEIVE_ROLES = ADMIN_ROLES | {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}
# # PO_ROLES = ADMIN_ROLES | {"PURCHASE_MANAGER"}
# # BILLING_ROLES = ADMIN_ROLES | {"PURCHASE_MANAGER"}


# # # ==========================================================
# # # HELPERS
# # # ==========================================================

# # def _profile(user):
# #     try:
# #         p = user.profile
# #         return p if p and p.is_active else None
# #     except Exception:
# #         return None


# # def _require_active_user(user):
# #     if user.is_superuser:
# #         return
# #     if not _profile(user):
# #         raise PermissionDenied("Account inactive or profile missing.")


# # def _can_receive(user):
# #     if user.is_superuser:
# #         return True
# #     p = _profile(user)
# #     return bool(p and p.role in RECEIVE_ROLES)


# # def _can_manage_po(user):
# #     if user.is_superuser:
# #         return True
# #     p = _profile(user)
# #     return bool(p and p.role in PO_ROLES)


# # def _can_manage_billing(user):
# #     if user.is_superuser:
# #         return True
# #     p = _profile(user)
# #     return bool(p and p.role in BILLING_ROLES)


# # def _can_quality(user):
# #     if user.is_superuser:
# #         return True
# #     p = _profile(user)
# #     return bool(p and p.role in (
# #         ADMIN_ROLES | {"WAREHOUSE_INCHARGE", "PURCHASE_MANAGER"}
# #     ))


# # # ==========================================================
# # # DASHBOARD — supports warehouse mode AND head-office mode
# # # ==========================================================

# # @login_required
# # def dashboard(request):
# #     _require_active_user(request.user)

# #     profile = _profile(request.user)
# #     user_role = profile.role if profile else ""
# #     is_warehouse = (
# #         not request.user.is_superuser
# #         and user_role in {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}
# #     )

# #     if is_warehouse:
# #         wh = profile.location
# #         base_grns = GoodsReceipt.objects.filter(warehouse=wh)
# #         context = {
# #             "warehouse_mode": True,
# #             "pending_count": base_grns.filter(
# #                 status__in=["PENDING", "RECEIVING"]
# #             ).count(),
# #             "completed_count": base_grns.filter(
# #                 status="COMPLETED"
# #             ).count(),
# #             "recent_grns": (
# #                 base_grns
# #                 .select_related("supplier")
# #                 .order_by("-grn_date", "-id")[:20]
# #             ),
# #         }
# #         return render(
# #             request,
# #             "purchase_management/dashboard.html",
# #             context,
# #         )

# #     # Head Office mode
# #     pos = PurchaseOrder.objects.select_related("supplier")
# #     grns = GoodsReceipt.objects.select_related("supplier")

# #     can_create_po = (
# #         request.user.is_superuser
# #         or (profile and profile.role in PO_ROLES)
# #     )

# #     context = {
# #         "warehouse_mode": False,
# #         "active_suppliers": Supplier.objects.filter(
# #             is_active=True
# #         ).count(),
# #         "open_pos": pos.filter(
# #             status__in=["OPEN", "PARTIAL"]
# #         ).count(),
# #         "total_pos": pos.count(),
# #         "pending_grns": grns.filter(
# #             status__in=["PENDING", "RECEIVING"]
# #         ).count(),
# #         "completed_grns": grns.filter(status="COMPLETED").count(),
# #         "recent_pos": pos.order_by("-po_date", "-id")[:10],
# #         "recent_grns": grns.order_by("-grn_date", "-id")[:10],
# #         "can_create_po": can_create_po,
# #     }
# #     return render(
# #         request,
# #         "purchase_management/dashboard.html",
# #         context,
# #     )


# # # ==========================================================
# # # SUPPLIERS
# # # ==========================================================

# # @login_required
# # def supplier_list(request):
# #     _require_active_user(request.user)
# #     q = request.GET.get("q", "").strip()
# #     suppliers = Supplier.objects.all().order_by("name")
# #     if q:
# #         suppliers = suppliers.filter(
# #             Q(name__icontains=q) | Q(supplier_code__icontains=q)
# #         )
# #     return render(request, "purchase_management/supplier_list.html", {
# #         "suppliers": suppliers,
# #         "query": q,
# #         "search": q,
# #     })


# # @login_required
# # def supplier_create(request):
# #     _require_active_user(request.user)
# #     if request.method == "POST":
# #         form = SupplierForm(request.POST)
# #         if form.is_valid():
# #             supplier = form.save()
# #             messages.success(
# #                 request,
# #                 f"Supplier {supplier.name} created successfully.",
# #             )
# #             return redirect("purchase_management:supplier_list")
# #     else:
# #         form = SupplierForm()
# #     return render(request, "purchase_management/supplier_form.html", {
# #         "form": form,
# #         "page_title": "Add Supplier",
# #     })


# # # ==========================================================
# # # PURCHASE ORDERS
# # # ==========================================================

# # @login_required
# # def po_list(request):
# #     _require_active_user(request.user)
# #     q = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()

# #     pos = PurchaseOrder.objects.select_related("supplier").order_by(
# #         "-po_date", "-id"
# #     )
# #     if q:
# #         pos = pos.filter(
# #             Q(po_number__icontains=q)
# #             | Q(supplier__name__icontains=q)
# #             | Q(items__product__name__icontains=q)
# #             | Q(items__product__code__icontains=q)
# #             | Q(items__grade__icontains=q)
# #         ).distinct()
# #     if status:
# #         pos = pos.filter(status=status)

# #     return render(request, "purchase_management/po_list.html", {
# #         "pos": pos,
# #         "purchase_orders": pos,
# #         "query": q,
# #         "search": q,
# #         "selected_status": status,
# #         "status_choices": PurchaseOrder.STATUS_CHOICES,
# #     })


# # @login_required
# # def po_create(request):
# #     _require_active_user(request.user)
# #     if not _can_manage_po(request.user):
# #         raise PermissionDenied("You do not have permission to create PO.")

# #     if request.method == "POST":
# #         form = PurchaseOrderForm(request.POST)
# #         formset = PurchaseOrderItemFormSet(request.POST)

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     po = form.save(commit=False)
# #                     po.created_by = request.user
# #                     po.save()
# #                     formset.instance = po
# #                     formset.save()

# #                     # GRN is auto-created when a PO is saved.
# #                     if not po.goods_receipts.exists():
# #                         GoodsReceipt.objects.create(
# #                             supplier=po.supplier,
# #                             grn_number=_generate_grn_number(),
# #                             warehouse=po.warehouse,
# #                             po_number=po.po_number,
# #                             po_date=po.po_date,
# #                             purchase_order=po,
# #                             status="PENDING",
# #                         )

# #                 messages.success(
# #                     request,
# #                     f"Purchase Order {po.po_number} created successfully. "
# #                     "GRN auto-created — awaiting warehouse receiving.",
# #                 )
# #                 return redirect("purchase_management:po_detail", pk=po.pk)
# #             except Exception:
# #                 logger.exception("PO creation failed.")
# #                 messages.error(
# #                     request,
# #                     "PO creation failed. Check server logs.",
# #                 )
# #     else:
# #         form = PurchaseOrderForm()
# #         formset = PurchaseOrderItemFormSet()

# #     return render(request, "purchase_management/po_form.html", {
# #         "form": form,
# #         "formset": formset,
# #         "page_title": "Create Purchase Order",
# #         "title": "Create Purchase Order",
# #         "is_edit": False,
# #     })


# # @login_required
# # def po_edit(request, pk):
# #     _require_active_user(request.user)
# #     if not _can_manage_po(request.user):
# #         raise PermissionDenied("You do not have permission to edit PO.")

# #     po = get_object_or_404(PurchaseOrder, pk=pk)

# #     if request.method == "POST":
# #         form = PurchaseOrderForm(request.POST, instance=po)
# #         formset = PurchaseOrderItemFormSet(request.POST, instance=po)

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     form.save()
# #                     formset.save()
# #                 messages.success(
# #                     request,
# #                     f"Purchase Order {po.po_number} updated successfully.",
# #                 )
# #                 return redirect("purchase_management:po_detail", pk=po.pk)
# #             except Exception:
# #                 logger.exception("PO update failed for pk=%s", pk)
# #                 messages.error(request, "PO update failed. Check logs.")
# #     else:
# #         form = PurchaseOrderForm(instance=po)
# #         formset = PurchaseOrderItemFormSet(instance=po)

# #     return render(request, "purchase_management/po_form.html", {
# #         "form": form,
# #         "formset": formset,
# #         "page_title": f"Edit {po.po_number}",
# #         "title": f"Edit {po.po_number}",
# #         "is_edit": True,
# #         "po": po,
# #     })


# # @login_required
# # def po_detail(request, pk):
# #     _require_active_user(request.user)
# #     po = get_object_or_404(
# #         PurchaseOrder.objects
# #         .select_related("supplier")
# #         .prefetch_related("items__product", "goods_receipts"),
# #         pk=pk,
# #     )
# #     return render(request, "purchase_management/po_detail.html", {
# #         "po": po,
# #         "items": po.items.select_related("product").all(),
# #         "grns": po.goods_receipts.select_related("supplier").all(),
# #     })


# # # ==========================================================
# # # GRN REGISTER / PRINT / QUALITY / BILLING
# # # ==========================================================

# # @login_required
# # def grn_list(request):
# #     _require_active_user(request.user)
# #     q = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()

# #     grns = GoodsReceipt.objects.select_related(
# #         "supplier", "purchase_order"
# #     ).order_by("-grn_date", "-id")

# #     if q:
# #         grns = grns.filter(
# #             Q(grn_number__icontains=q)
# #             | Q(supplier__name__icontains=q)
# #             | Q(po_number__icontains=q)
# #         )
# #     if status:
# #         grns = grns.filter(status=status)

# #     context = {
# #         "grns": grns,
# #         "query": q,
# #         "search": q,
# #         "selected_status": status,
# #         "status_choices": GoodsReceipt.STATUS_CHOICES,
# #         "can_update_quality": _can_quality(request.user),
# #         "can_update_billing": _can_manage_billing(request.user),
# #     }
# #     return render(request, "purchase_management/grn_list.html", context)


# # @login_required
# # def grn_print(request, pk):
# #     _require_active_user(request.user)
# #     grn = get_object_or_404(
# #         GoodsReceipt.objects
# #         .select_related("supplier", "purchase_order")
# #         .prefetch_related("items__product"),
# #         pk=pk,
# #     )
# #     return render(request, "purchase_management/grn_print.html", {
# #         "grn": grn,
# #         "items": grn.items.select_related("product").all(),
# #     })


# # @login_required
# # def grn_quality_update(request, pk):
# #     _require_active_user(request.user)
# #     grn = get_object_or_404(GoodsReceipt, pk=pk)

# #     if request.method == "POST":
# #         item_id = request.POST.get("item_id")
# #         quality_status = request.POST.get("quality_status")
# #         quality_remarks = request.POST.get("quality_remarks", "").strip()

# #         if item_id and quality_status:
# #             try:
# #                 item = GoodsReceiptItem.objects.get(
# #                     pk=item_id, receipt=grn
# #                 )
# #                 item.quality_status = quality_status
# #                 item.quality_remarks = quality_remarks[:250]
# #                 item.quality_updated_at = timezone.now()
# #                 item.save(update_fields=[
# #                     "quality_status", "quality_remarks",
# #                     "quality_updated_at",
# #                 ])
# #                 messages.success(
# #                     request,
# #                     f"Quality updated for {item.product.code}.",
# #                 )
# #             except GoodsReceiptItem.DoesNotExist:
# #                 messages.error(request, "Item not found.")
# #         return redirect(
# #             "purchase_management:grn_quality_update", pk=grn.pk
# #         )

# #     return render(request, "purchase_management/grn_quality_update.html", {
# #         "grn": grn,
# #         "items": grn.items.select_related("product").all(),
# #         "quality_choices": GoodsReceiptItem.QUALITY_STATUS,
# #     })


# # @login_required
# # def material_billing(request):
# #     _require_active_user(request.user)
# #     q = request.GET.get("q", "").strip()
# #     items = (
# #         GoodsReceiptItem.objects
# #         .select_related("receipt", "receipt__supplier", "product")
# #         .filter(receipt__status="COMPLETED")
# #         .order_by("-id")
# #     )
# #     if q:
# #         items = items.filter(
# #             Q(receipt__grn_number__icontains=q)
# #             | Q(receipt__supplier__name__icontains=q)
# #             | Q(product__code__icontains=q)
# #             | Q(product__name__icontains=q)
# #         )
# #     return render(request, "purchase_management/material_billing.html", {
# #         "items": items,
# #         "query": q,
# #         "search": q,
# #     })


# # @login_required
# # def billing_update(request, pk):
# #     _require_active_user(request.user)
# #     if not _can_manage_billing(request.user):
# #         raise PermissionDenied("No permission to update billing.")

# #     item = get_object_or_404(
# #         GoodsReceiptItem.objects.select_related("receipt", "product"),
# #         pk=pk,
# #     )

# #     if request.method == "POST":
# #         form = BillingUpdateForm(request.POST, instance=item)
# #         if form.is_valid():
# #             try:
# #                 form.save()
# #                 messages.success(
# #                     request,
# #                     f"Billing updated for {item.product.code}.",
# #                 )
# #                 return redirect("purchase_management:material_billing")
# #             except ValidationError as exc:
# #                 messages.error(request, str(exc))
# #     else:
# #         form = BillingUpdateForm(instance=item)

# #     return render(request, "purchase_management/billing_update.html", {
# #         "form": form,
# #         "item": item,
# #     })


# # @login_required
# # def grn_billing_update(request, pk):
# #     _require_active_user(request.user)
# #     if not _can_manage_billing(request.user):
# #         raise PermissionDenied("No permission to update billing.")

# #     grn = get_object_or_404(
# #         GoodsReceipt.objects.select_related("supplier"),
# #         pk=pk,
# #     )

# #     if grn.status != "COMPLETED":
# #         messages.error(
# #             request,
# #             "Billing can only be updated for completed GRNs.",
# #         )
# #         return redirect("purchase_management:grn_list")

# #     items = grn.items.select_related("product").all()

# #     if request.method == "POST":
# #         updated = 0
# #         for item in items:
# #             item_id = str(item.pk)
# #             if f"billing_option_{item_id}" not in request.POST:
# #                 continue

# #             billing_option = request.POST.get(
# #                 f"billing_option_{item_id}"
# #             )
# #             billed_qty = request.POST.get(f"billed_quantity_{item_id}")
# #             invoice_number = request.POST.get(
# #                 f"invoice_number_{item_id}", ""
# #             ).strip()
# #             invoice_date = request.POST.get(
# #                 f"invoice_date_{item_id}"
# #             ) or None

# #             try:
# #                 billed = Decimal(billed_qty) if billed_qty else ZERO
# #                 if billed < ZERO:
# #                     raise ValidationError("Negative quantity.")
# #                 if billed > item.received_quantity:
# #                     raise ValidationError(
# #                         "Billed quantity exceeds received."
# #                     )
# #                 if billing_option == "UNBILLED":
# #                     billed = ZERO
# #                     invoice_number = ""
# #                     invoice_date = None
# #                 item.billing_option = billing_option
# #                 item.billed_quantity = billed
# #                 item.invoice_number = invoice_number
# #                 item.invoice_date = invoice_date
# #                 item.save(update_fields=[
# #                     "billing_option", "billed_quantity",
# #                     "invoice_number", "invoice_date",
# #                 ])
# #                 updated += 1
# #             except Exception as exc:
# #                 messages.error(
# #                     request,
# #                     f"Item {item.product.code}: {exc}",
# #                 )

# #         if updated:
# #             messages.success(
# #                 request, f"Updated billing for {updated} item(s)."
# #             )
# #         return redirect(
# #             "purchase_management:grn_billing_update", pk=grn.pk
# #         )

# #     return render(request, "purchase_management/grn_billing_update.html", {
# #         "grn": grn,
# #         "items": items,
# #     })


# # @login_required
# # def department_stock(request):
# #     _require_active_user(request.user)
# #     rows = (
# #         DepartmentStock.objects
# #         .select_related("product", "department")
# #         .order_by("warehouse", "department__name", "product__code")
# #     )
# #     return render(request, "purchase_management/department_stock.html", {
# #         "rows": rows,
# #     })


# # # ==========================================================
# # # WAREHOUSE RECEIVING — MULTI-BATCH
# # # *** CRITICAL: calls grn.submit_and_post() on submit ***
# # # ==========================================================

# # @login_required
# # def grn_receive(request, grn_pk):
# #     """
# #     Warehouse receiving screen.

# #     GET  : render one batch formset per PO item.
# #     POST : validate all formsets, save items, branch on
# #            action=save (draft, no posting) vs action=submit
# #            (calls grn.submit_and_post → creates StockMovement,
# #            updates WarehouseStock.qc_hold, updates PO item
# #            received_quantity, refreshes PO status, sets
# #            GRN status=COMPLETED + posted_at).
# #     """
# #     _require_active_user(request.user)

# #     if not _can_receive(request.user):
# #         raise PermissionDenied(
# #             "You do not have permission to receive goods."
# #         )

# #     grn = get_object_or_404(
# #         GoodsReceipt.objects.select_related("supplier", "purchase_order"),
# #         pk=grn_pk,
# #     )

# #     if grn.status == "COMPLETED":
# #         messages.info(request, "This GRN is already completed.")
# #         return redirect("purchase_management:grn_list")

# #     # Build the list of PO items this GRN is receiving against.
# #     po_items = []
# #     if grn.purchase_order_id:
# #         po_items = list(
# #             grn.purchase_order.items
# #             .select_related("product")
# #             .order_by("id")
# #         )
# #     else:
# #         for item in grn.items.select_related("product").order_by("id"):
# #             po_items.append(item.po_item or _pseudo_po_item(item))

# #     transport_form = GoodsReceiptTransportForm(
# #         request.POST or None,
# #         instance=grn,
# #         user=request.user,
# #     )

# #     formsets = []
# #     for po_item in po_items:
# #         fs = make_batch_formset(
# #             grn=grn,
# #             po_item=po_item,
# #             data=request.POST if request.method == "POST" else None,
# #         )
# #         formsets.append((po_item, fs))

# #     if request.method == "POST":
# #         action = request.POST.get("action", "submit")

# #         all_valid = transport_form.is_valid()
# #         for _, fs in formsets:
# #             if not fs.is_valid():
# #                 all_valid = False

# #         if all_valid:
# #             try:
# #                 with transaction.atomic():
# #                     # 1. Save header WITHOUT completing yet.
# #                     header = transport_form.save(commit=False)
# #                     header.status = "RECEIVING"
# #                     header.save()

# #                     # 2. Save each batch formset.
# #                     for _, fs in formsets:
# #                         for form in fs.forms:
# #                             if not form.cleaned_data:
# #                                 continue
# #                             if form.cleaned_data.get("DELETE"):
# #                                 if form.instance.pk:
# #                                     form.instance.delete()
# #                                 continue
# #                             if not form.has_changed() and not form.instance.pk:
# #                                 continue
# #                             inst = form.save(commit=False)
# #                             inst.receipt = grn
# #                             inst.save()

# #                     # 3a. Save Draft → redirect back, do NOT post.
# #                     if action == "save":
# #                         messages.success(
# #                             request,
# #                             f"GRN {grn.grn_number} saved as draft. "
# #                             "Stock not yet posted.",
# #                         )
# #                         return redirect(
# #                             "purchase_management:grn_receive",
# #                             grn_pk=grn.pk,
# #                         )

# #                     # 3b. Submit → post stock + PO updates.
# #                     grn.refresh_from_db()
# #                     grn.submit_and_post(request.user)

# #                 messages.success(
# #                     request,
# #                     f"GRN {grn.grn_number} received and stock posted.",
# #                 )
# #                 return redirect("purchase_management:grn_list")

# #             except ValidationError as exc:
# #                 messages.error(request, f"Could not post GRN: {exc}")
# #             except Exception:
# #                 logger.exception(
# #                     "GRN receiving failed for grn_pk=%s", grn_pk
# #                 )
# #                 messages.error(
# #                     request,
# #                     "Receiving failed. Check server logs for details.",
# #                 )
# #         else:
# #             messages.error(
# #                 request,
# #                 "Please fix the highlighted errors before submitting.",
# #             )

# #     return render(
# #         request,
# #         "purchase_management/grn_from_po_form.html", 
# #         {
# #             "grn": grn,
# #             "po": grn.purchase_order,
# #             "transport_form": transport_form,
# #             "batch_formsets": formsets,     # template uses this name
# #             "formsets": formsets,           # alias for safety
# #             "po_items": po_items,
# #             "title": f"Receive {grn.grn_number}",
# #         },
# #     )


# # def _pseudo_po_item(grn_item):
# #     """
# #     When a GRN has no linked PO, we still need an object with
# #     .pk, .product, .pending_quantity for make_batch_formset and
# #     BaseBatchFormSet validation.
# #     """
# #     class _Pseudo:
# #         pk = grn_item.pk
# #         product = grn_item.product
# #         pending_quantity = grn_item.received_quantity
# #         quantity = grn_item.received_quantity
# #         received_quantity = ZERO
# #         uom = grn_item.product.base_uom
# #         grade = grn_item.grade
# #     return _Pseudo()


# # # ==========================================================
# # # STOCK ISSUE — OUTBOUND / DECREMENT
# # # ==========================================================

# # @login_required
# # @require_POST
# # def stock_issue(request):
# #     """
# #     Outbound stock movement — decrements WarehouseStock.

# #     POST fields:
# #         warehouse_stock_id : int
# #         movement_type      : SALES_ISSUE | ADJUSTMENT_OUT | TRANSFER_OUT
# #         quantity           : decimal > 0
# #         reference          : str (optional)
# #         notes              : str (optional)
# #     """
# #     _require_active_user(request.user)

# #     stock_id = request.POST.get("warehouse_stock_id")
# #     movement_type = (request.POST.get("movement_type") or "").strip()
# #     raw_qty = request.POST.get("quantity")
# #     reference = (request.POST.get("reference") or "").strip()
# #     notes = (request.POST.get("notes") or "").strip()

# #     ALLOWED_OUT = {"SALES_ISSUE", "ADJUSTMENT_OUT", "TRANSFER_OUT"}

# #     referer = request.META.get("HTTP_REFERER", "/")

# #     if movement_type not in ALLOWED_OUT:
# #         messages.error(request, "Invalid movement type.")
# #         return redirect(referer)

# #     try:
# #         qty = Decimal(raw_qty)
# #     except Exception:
# #         messages.error(request, "Quantity is not a valid number.")
# #         return redirect(referer)

# #     if qty <= ZERO:
# #         messages.error(request, "Quantity must be greater than zero.")
# #         return redirect(referer)

# #     try:
# #         with transaction.atomic():
# #             stock = WarehouseStock.objects.select_for_update().get(
# #                 pk=stock_id
# #             )
# #             available = stock.available_to_sell
# #             if qty > available:
# #                 raise ValidationError(
# #                     f"Insufficient available stock. "
# #                     f"Available: {available}, requested: {qty}."
# #                 )
# #             StockMovement.objects.create(
# #                 warehouse_stock=stock,
# #                 movement_type=movement_type,
# #                 quantity=qty,
# #                 reference=reference,
# #                 notes=notes[:250],
# #             )
# #         messages.success(
# #             request,
# #             f"Stock issued: {qty} ({movement_type}).",
# #         )
# #     except ValidationError as exc:
# #         messages.error(request, str(exc))
# #     except WarehouseStock.DoesNotExist:
# #         messages.error(request, "Warehouse stock record not found.")
# #     except Exception:
# #         logger.exception("Stock issue failed for stock_id=%s", stock_id)
# #         messages.error(request, "Stock issue failed. See server logs.")

# #     return redirect(referer)


    










# import logging
# from decimal import Decimal

# from django.contrib import messages
# from django.contrib.auth.decorators import login_required
# from django.core.exceptions import PermissionDenied, ValidationError
# from django.db import transaction
# from django.db.models import Q, Sum
# from django.shortcuts import get_object_or_404, redirect, render
# from django.utils import timezone
# from django.views.decorators.http import require_POST

# from products.models import Product, WarehouseStock, StockMovement

# from .forms import (
#     SupplierForm,
#     PurchaseOrderForm,
#     PurchaseOrderItemFormSet,
#     GoodsReceiptTransportForm,
#     BillingUpdateForm,
#     make_batch_formset,
# )
# from .models import (
#     Supplier,
#     PurchaseOrder,
#     PurchaseOrderItem,
#     GoodsReceipt,
#     GoodsReceiptItem,
#     DepartmentStock,
# )

# logger = logging.getLogger(__name__)

# ZERO = Decimal("0.000")

# ADMIN_ROLES = {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}
# RECEIVE_ROLES = ADMIN_ROLES | {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}
# PO_ROLES = ADMIN_ROLES | {"PURCHASE_MANAGER"}
# BILLING_ROLES = ADMIN_ROLES | {"PURCHASE_MANAGER"}


# # ==========================================================
# # HELPERS
# # ==========================================================

# def _profile(user):
#     try:
#         p = user.profile
#         return p if p and p.is_active else None
#     except Exception:
#         return None


# def _require_active_user(user):
#     if user.is_superuser:
#         return
#     if not _profile(user):
#         raise PermissionDenied("Account inactive or profile missing.")


# def _can_receive(user):
#     if user.is_superuser:
#         return True
#     p = _profile(user)
#     return bool(p and p.role in RECEIVE_ROLES)


# def _can_manage_po(user):
#     if user.is_superuser:
#         return True
#     p = _profile(user)
#     return bool(p and p.role in PO_ROLES)


# def _can_manage_billing(user):
#     if user.is_superuser:
#         return True
#     p = _profile(user)
#     return bool(p and p.role in BILLING_ROLES)


# def _can_quality(user):
#     if user.is_superuser:
#         return True
#     p = _profile(user)
#     return bool(p and p.role in (
#         ADMIN_ROLES | {"WAREHOUSE_INCHARGE", "PURCHASE_MANAGER"}
#     ))


# def _generate_grn_number():
#     """AVG-GRN-YYYYMM-XXXXXXXX"""
#     from uuid import uuid4
#     now = timezone.localtime()
#     return f"AVG-GRN-{now:%Y%m}-{uuid4().hex[:8].upper()}"


# # ==========================================================
# # DASHBOARD — supports warehouse mode AND head-office mode
# # ==========================================================

# @login_required
# def dashboard(request):
#     _require_active_user(request.user)

#     profile = _profile(request.user)
#     user_role = profile.role if profile else ""
#     is_warehouse = (
#         not request.user.is_superuser
#         and user_role in {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}
#     )

#     if is_warehouse:
#         wh = profile.location
#         base_grns = GoodsReceipt.objects.filter(warehouse=wh)
#         context = {
#             "warehouse_mode": True,
#             "pending_count": base_grns.filter(
#                 status__in=["PENDING", "RECEIVING"]
#             ).count(),
#             "completed_count": base_grns.filter(
#                 status="COMPLETED"
#             ).count(),
#             "recent_grns": (
#                 base_grns
#                 .select_related("supplier")
#                 .order_by("-grn_date", "-id")[:20]
#             ),
#         }
#         return render(
#             request,
#             "purchase_management/dashboard.html",
#             context,
#         )

#     # Head Office mode
#     pos = PurchaseOrder.objects.select_related("supplier")
#     grns = GoodsReceipt.objects.select_related("supplier")

#     can_create_po = (
#         request.user.is_superuser
#         or (profile and profile.role in PO_ROLES)
#     )

#     context = {
#         "warehouse_mode": False,
#         "active_suppliers": Supplier.objects.filter(
#             is_active=True
#         ).count(),
#         "open_pos": pos.filter(
#             status__in=["OPEN", "PARTIAL"]
#         ).count(),
#         "total_pos": pos.count(),
#         "pending_grns": grns.filter(
#             status__in=["PENDING", "RECEIVING"]
#         ).count(),
#         "completed_grns": grns.filter(status="COMPLETED").count(),
#         "recent_pos": pos.order_by("-po_date", "-id")[:10],
#         "recent_grns": grns.order_by("-grn_date", "-id")[:10],
#         "can_create_po": can_create_po,
#     }
#     return render(
#         request,
#         "purchase_management/dashboard.html",
#         context,
#     )


# # ==========================================================
# # SUPPLIERS
# # ==========================================================

# @login_required
# def supplier_list(request):
#     _require_active_user(request.user)
#     q = request.GET.get("q", "").strip()
#     suppliers = Supplier.objects.all().order_by("name")
#     if q:
#         suppliers = suppliers.filter(
#             Q(name__icontains=q) | Q(supplier_code__icontains=q)
#         )
#     return render(request, "purchase_management/supplier_list.html", {
#         "suppliers": suppliers,
#         "query": q,
#         "search": q,
#     })


# @login_required
# def supplier_create(request):
#     _require_active_user(request.user)
#     if request.method == "POST":
#         form = SupplierForm(request.POST)
#         if form.is_valid():
#             supplier = form.save()
#             messages.success(
#                 request,
#                 f"Supplier {supplier.name} created successfully.",
#             )
#             return redirect("purchase_management:supplier_list")
#     else:
#         form = SupplierForm()
#     return render(request, "purchase_management/supplier_form.html", {
#         "form": form,
#         "page_title": "Add Supplier",
#     })


# # ==========================================================
# # PURCHASE ORDERS
# # ==========================================================

# @login_required
# def po_list(request):
#     _require_active_user(request.user)
#     q = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()

#     pos = PurchaseOrder.objects.select_related("supplier").order_by(
#         "-po_date", "-id"
#     )
#     if q:
#         pos = pos.filter(
#             Q(po_number__icontains=q)
#             | Q(supplier__name__icontains=q)
#             | Q(items__product__name__icontains=q)
#             | Q(items__product__code__icontains=q)
#             | Q(items__grade__icontains=q)
#         ).distinct()
#     if status:
#         pos = pos.filter(status=status)

#     return render(request, "purchase_management/po_list.html", {
#         "pos": pos,
#         "purchase_orders": pos,
#         "query": q,
#         "search": q,
#         "selected_status": status,
#         "status_choices": PurchaseOrder.STATUS_CHOICES,
#     })


# @login_required
# def po_create(request):
#     _require_active_user(request.user)
#     if not _can_manage_po(request.user):
#         raise PermissionDenied("You do not have permission to create PO.")

#     if request.method == "POST":
#         form = PurchaseOrderForm(request.POST)
#         formset = PurchaseOrderItemFormSet(request.POST)

#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     po = form.save(commit=False)
#                     po.created_by = request.user
#                     po.save()
#                     formset.instance = po
#                     formset.save()

#                     # GRN is auto-created when a PO is saved.
#                     if not po.goods_receipts.exists():
#                         GoodsReceipt.objects.create(
#                             supplier=po.supplier,
#                             grn_number=_generate_grn_number(),
#                             warehouse=po.warehouse,
#                             po_number=po.po_number,
#                             po_date=po.po_date,
#                             purchase_order=po,
#                             status="PENDING",
#                         )

#                 messages.success(
#                     request,
#                     f"Purchase Order {po.po_number} created successfully. "
#                     "GRN auto-created — awaiting warehouse receiving.",
#                 )
#                 return redirect("purchase_management:po_detail", pk=po.pk)
#             except Exception:
#                 logger.exception("PO creation failed.")
#                 messages.error(
#                     request,
#                     "PO creation failed. Check server logs.",
#                 )
#     else:
#         form = PurchaseOrderForm()
#         formset = PurchaseOrderItemFormSet()

#     return render(request, "purchase_management/po_form.html", {
#         "form": form,
#         "formset": formset,
#         "page_title": "Create Purchase Order",
#         "title": "Create Purchase Order",
#         "is_edit": False,
#     })


# @login_required
# def po_edit(request, pk):
#     _require_active_user(request.user)
#     if not _can_manage_po(request.user):
#         raise PermissionDenied("You do not have permission to edit PO.")

#     po = get_object_or_404(PurchaseOrder, pk=pk)

#     if request.method == "POST":
#         form = PurchaseOrderForm(request.POST, instance=po)
#         formset = PurchaseOrderItemFormSet(request.POST, instance=po)

#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     form.save()
#                     formset.save()
#                 messages.success(
#                     request,
#                     f"Purchase Order {po.po_number} updated successfully.",
#                 )
#                 return redirect("purchase_management:po_detail", pk=po.pk)
#             except Exception:
#                 logger.exception("PO update failed for pk=%s", pk)
#                 messages.error(request, "PO update failed. Check logs.")
#     else:
#         form = PurchaseOrderForm(instance=po)
#         formset = PurchaseOrderItemFormSet(instance=po)

#     return render(request, "purchase_management/po_form.html", {
#         "form": form,
#         "formset": formset,
#         "page_title": f"Edit {po.po_number}",
#         "title": f"Edit {po.po_number}",
#         "is_edit": True,
#         "po": po,
#     })


# @login_required
# def po_detail(request, pk):
#     _require_active_user(request.user)
#     po = get_object_or_404(
#         PurchaseOrder.objects
#         .select_related("supplier")
#         .prefetch_related("items__product", "goods_receipts"),
#         pk=pk,
#     )
#     return render(request, "purchase_management/po_detail.html", {
#         "po": po,
#         "items": po.items.select_related("product").all(),
#         "grns": po.goods_receipts.select_related("supplier").all(),
#     })


# # ==========================================================
# # GRN REGISTER / PRINT / QUALITY / BILLING
# # ==========================================================

# @login_required
# def grn_list(request):
#     _require_active_user(request.user)
#     q = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()

#     grns = GoodsReceipt.objects.select_related(
#         "supplier", "purchase_order"
#     ).order_by("-grn_date", "-id")

#     if q:
#         grns = grns.filter(
#             Q(grn_number__icontains=q)
#             | Q(supplier__name__icontains=q)
#             | Q(po_number__icontains=q)
#         )
#     if status:
#         grns = grns.filter(status=status)

#     context = {
#         "grns": grns,
#         "query": q,
#         "search": q,
#         "selected_status": status,
#         "status_choices": GoodsReceipt.STATUS_CHOICES,
#         "can_update_quality": _can_quality(request.user),
#         "can_update_billing": _can_manage_billing(request.user),
#     }
#     return render(request, "purchase_management/grn_list.html", context)


# @login_required
# def grn_print(request, pk):
#     _require_active_user(request.user)
#     grn = get_object_or_404(
#         GoodsReceipt.objects
#         .select_related("supplier", "purchase_order")
#         .prefetch_related("items__product"),
#         pk=pk,
#     )
#     return render(request, "purchase_management/grn_print.html", {
#         "grn": grn,
#         "items": grn.items.select_related("product").all(),
#     })


# @login_required
# def grn_quality_update(request, pk):
#     _require_active_user(request.user)
#     grn = get_object_or_404(GoodsReceipt, pk=pk)

#     if request.method == "POST":
#         item_id = request.POST.get("item_id")
#         quality_status = request.POST.get("quality_status")
#         quality_remarks = request.POST.get("quality_remarks", "").strip()

#         if item_id and quality_status:
#             try:
#                 item = GoodsReceiptItem.objects.get(
#                     pk=item_id, receipt=grn
#                 )
#                 item.quality_status = quality_status
#                 item.quality_remarks = quality_remarks[:250]
#                 item.quality_updated_at = timezone.now()
#                 item.save(update_fields=[
#                     "quality_status", "quality_remarks",
#                     "quality_updated_at",
#                 ])
#                 messages.success(
#                     request,
#                     f"Quality updated for {item.product.code}.",
#                 )
#             except GoodsReceiptItem.DoesNotExist:
#                 messages.error(request, "Item not found.")
#         return redirect(
#             "purchase_management:grn_quality_update", pk=grn.pk
#         )

#     return render(request, "purchase_management/grn_quality_update.html", {
#         "grn": grn,
#         "items": grn.items.select_related("product").all(),
#         "quality_choices": GoodsReceiptItem.QUALITY_STATUS,
#     })


# @login_required
# def material_billing(request):
#     _require_active_user(request.user)
#     q = request.GET.get("q", "").strip()
#     items = (
#         GoodsReceiptItem.objects
#         .select_related("receipt", "receipt__supplier", "product")
#         .filter(receipt__status="COMPLETED")
#         .order_by("-id")
#     )
#     if q:
#         items = items.filter(
#             Q(receipt__grn_number__icontains=q)
#             | Q(receipt__supplier__name__icontains=q)
#             | Q(product__code__icontains=q)
#             | Q(product__name__icontains=q)
#         )
#     return render(request, "purchase_management/material_billing.html", {
#         "items": items,
#         "query": q,
#         "search": q,
#     })


# @login_required
# def billing_update(request, pk):
#     _require_active_user(request.user)
#     if not _can_manage_billing(request.user):
#         raise PermissionDenied("No permission to update billing.")

#     item = get_object_or_404(
#         GoodsReceiptItem.objects.select_related("receipt", "product"),
#         pk=pk,
#     )

#     if request.method == "POST":
#         form = BillingUpdateForm(request.POST, instance=item)
#         if form.is_valid():
#             try:
#                 form.save()
#                 messages.success(
#                     request,
#                     f"Billing updated for {item.product.code}.",
#                 )
#                 return redirect("purchase_management:material_billing")
#             except ValidationError as exc:
#                 messages.error(request, str(exc))
#     else:
#         form = BillingUpdateForm(instance=item)

#     return render(request, "purchase_management/billing_update.html", {
#         "form": form,
#         "item": item,
#     })


# @login_required
# def grn_billing_update(request, pk):
#     _require_active_user(request.user)
#     if not _can_manage_billing(request.user):
#         raise PermissionDenied("No permission to update billing.")

#     grn = get_object_or_404(
#         GoodsReceipt.objects.select_related("supplier"),
#         pk=pk,
#     )

#     if grn.status != "COMPLETED":
#         messages.error(
#             request,
#             "Billing can only be updated for completed GRNs.",
#         )
#         return redirect("purchase_management:grn_list")

#     items = grn.items.select_related("product").all()

#     if request.method == "POST":
#         updated = 0
#         for item in items:
#             item_id = str(item.pk)
#             if f"billing_option_{item_id}" not in request.POST:
#                 continue

#             billing_option = request.POST.get(
#                 f"billing_option_{item_id}"
#             )
#             billed_qty = request.POST.get(f"billed_quantity_{item_id}")
#             invoice_number = request.POST.get(
#                 f"invoice_number_{item_id}", ""
#             ).strip()
#             invoice_date = request.POST.get(
#                 f"invoice_date_{item_id}"
#             ) or None

#             try:
#                 billed = Decimal(billed_qty) if billed_qty else ZERO
#                 if billed < ZERO:
#                     raise ValidationError("Negative quantity.")
#                 if billed > item.received_quantity:
#                     raise ValidationError(
#                         "Billed quantity exceeds received."
#                     )
#                 if billing_option == "UNBILLED":
#                     billed = ZERO
#                     invoice_number = ""
#                     invoice_date = None
#                 item.billing_option = billing_option
#                 item.billed_quantity = billed
#                 item.invoice_number = invoice_number
#                 item.invoice_date = invoice_date
#                 item.save(update_fields=[
#                     "billing_option", "billed_quantity",
#                     "invoice_number", "invoice_date",
#                 ])
#                 updated += 1
#             except Exception as exc:
#                 messages.error(
#                     request,
#                     f"Item {item.product.code}: {exc}",
#                 )

#         if updated:
#             messages.success(
#                 request, f"Updated billing for {updated} item(s)."
#             )
#         return redirect(
#             "purchase_management:grn_billing_update", pk=grn.pk
#         )

#     return render(request, "purchase_management/grn_billing_update.html", {
#         "grn": grn,
#         "items": items,
#     })


# @login_required
# def department_stock(request):
#     _require_active_user(request.user)
#     rows = (
#         DepartmentStock.objects
#         .select_related("product", "department")
#         .order_by("warehouse", "department__name", "product__code")
#     )
#     return render(request, "purchase_management/department_stock.html", {
#         "rows": rows,
#     })


# # ==========================================================
# # WAREHOUSE RECEIVING — MULTI-BATCH
# # *** CRITICAL: calls grn.submit_and_post() on submit ***
# # ==========================================================

# @login_required
# def grn_receive(request, grn_pk):
#     """
#     Warehouse receiving screen.

#     GET  : render one batch formset per PO item.
#     POST : validate all formsets, save items, branch on
#            action=save (draft, no posting) vs action=submit
#            (calls grn.submit_and_post → creates StockMovement,
#            updates WarehouseStock.qc_hold, updates PO item
#            received_quantity, refreshes PO status, sets
#            GRN status=COMPLETED + posted_at).
#     """
#     _require_active_user(request.user)

#     if not _can_receive(request.user):
#         raise PermissionDenied(
#             "You do not have permission to receive goods."
#         )

#     grn = get_object_or_404(
#         GoodsReceipt.objects.select_related("supplier", "purchase_order"),
#         pk=grn_pk,
#     )

#     if grn.status == "COMPLETED":
#         messages.info(request, "This GRN is already completed.")
#         return redirect("purchase_management:grn_list")

#     # Build the list of PO items this GRN is receiving against.
#     po_items = []
#     if grn.purchase_order_id:
#         po_items = list(
#             grn.purchase_order.items
#             .select_related("product")
#             .order_by("id")
#         )
#     else:
#         for item in grn.items.select_related("product").order_by("id"):
#             po_items.append(item.po_item or _pseudo_po_item(item))

#     transport_form = GoodsReceiptTransportForm(
#         request.POST or None,
#         instance=grn,
#         user=request.user,
#     )

#     formsets = []
#     for po_item in po_items:
#         fs = make_batch_formset(
#             grn=grn,
#             po_item=po_item,
#             data=request.POST if request.method == "POST" else None,
#         )
#         formsets.append((po_item, fs))

#     if request.method == "POST":
#         action = request.POST.get("action", "submit")

#         all_valid = transport_form.is_valid()
#         for _, fs in formsets:
#             if not fs.is_valid():
#                 all_valid = False

#         if all_valid:
#             try:
#                 with transaction.atomic():
#                     # 1. Save header WITHOUT completing yet.
#                     header = transport_form.save(commit=False)
#                     header.status = "RECEIVING"
#                     header.save()

#                     # 2. Save each batch formset.
#                     for _, fs in formsets:
#                         for form in fs.forms:
#                             if not form.cleaned_data:
#                                 continue
#                             if form.cleaned_data.get("DELETE"):
#                                 if form.instance.pk:
#                                     form.instance.delete()
#                                 continue
#                             if not form.has_changed() and not form.instance.pk:
#                                 continue
#                             inst = form.save(commit=False)
#                             inst.receipt = grn
#                             inst.save()

#                     # 3a. Save Draft → redirect back, do NOT post.
#                     if action == "save":
#                         messages.success(
#                             request,
#                             f"GRN {grn.grn_number} saved as draft. "
#                             "Stock not yet posted.",
#                         )
#                         return redirect(
#                             "purchase_management:grn_receive",
#                             grn_pk=grn.pk,
#                         )

#                     # 3b. Submit → post stock + PO updates.
#                     grn.refresh_from_db()
#                     grn.submit_and_post(request.user)

#                 messages.success(
#                     request,
#                     f"GRN {grn.grn_number} received and stock posted.",
#                 )
#                 return redirect("purchase_management:grn_list")

#             except ValidationError as exc:
#                 messages.error(request, f"Could not post GRN: {exc}")
#             except Exception:
#                 logger.exception(
#                     "GRN receiving failed for grn_pk=%s", grn_pk
#                 )
#                 messages.error(
#                     request,
#                     "Receiving failed. Check server logs for details.",
#                 )
#         else:
#             messages.error(
#                 request,
#                 "Please fix the highlighted errors before submitting.",
#             )

#     return render(
#         request,
#         "purchase_management/grn_from_po_form.html",
#         {
#             "grn": grn,
#             "po": grn.purchase_order,
#             "transport_form": transport_form,
#             "batch_formsets": formsets,
#             "formsets": formsets,
#             "po_items": po_items,
#             "title": f"Receive {grn.grn_number}",
#         },
#     )


# def _pseudo_po_item(grn_item):
#     """
#     When a GRN has no linked PO, we still need an object with
#     .pk, .product, .pending_quantity for make_batch_formset and
#     BaseBatchFormSet validation.
#     """
#     class _Pseudo:
#         pk = grn_item.pk
#         product = grn_item.product
#         pending_quantity = grn_item.received_quantity
#         quantity = grn_item.received_quantity
#         received_quantity = ZERO
#         uom = grn_item.product.base_uom
#         grade = grn_item.grade
#     return _Pseudo()


# # ==========================================================
# # STOCK ISSUE — OUTBOUND / DECREMENT
# # ==========================================================

# @login_required
# @require_POST
# def stock_issue(request):
#     """
#     Outbound stock movement — decrements WarehouseStock.

#     POST fields:
#         warehouse_stock_id : int
#         movement_type      : SALES_ISSUE | ADJUSTMENT_OUT | TRANSFER_OUT
#         quantity           : decimal > 0
#         reference          : str (optional)
#         notes              : str (optional)
#     """
#     _require_active_user(request.user)

#     stock_id = request.POST.get("warehouse_stock_id")
#     movement_type = (request.POST.get("movement_type") or "").strip()
#     raw_qty = request.POST.get("quantity")
#     reference = (request.POST.get("reference") or "").strip()
#     notes = (request.POST.get("notes") or "").strip()

#     ALLOWED_OUT = {"SALES_ISSUE", "ADJUSTMENT_OUT", "TRANSFER_OUT"}

#     referer = request.META.get("HTTP_REFERER", "/")

#     if movement_type not in ALLOWED_OUT:
#         messages.error(request, "Invalid movement type.")
#         return redirect(referer)

#     try:
#         qty = Decimal(raw_qty)
#     except Exception:
#         messages.error(request, "Quantity is not a valid number.")
#         return redirect(referer)

#     if qty <= ZERO:
#         messages.error(request, "Quantity must be greater than zero.")
#         return redirect(referer)

#     try:
#         with transaction.atomic():
#             stock = WarehouseStock.objects.select_for_update().get(
#                 pk=stock_id
#             )
#             available = stock.available_to_sell
#             if qty > available:
#                 raise ValidationError(
#                     f"Insufficient available stock. "
#                     f"Available: {available}, requested: {qty}."
#                 )
#             StockMovement.objects.create(
#                 warehouse_stock=stock,
#                 movement_type=movement_type,
#                 quantity=qty,
#                 reference=reference,
#                 notes=notes[:250],
#             )
#         messages.success(
#             request,
#             f"Stock issued: {qty} ({movement_type}).",
#         )
#     except ValidationError as exc:
#         messages.error(request, str(exc))
#     except WarehouseStock.DoesNotExist:
#         messages.error(request, "Warehouse stock record not found.")
#     except Exception:
#         logger.exception("Stock issue failed for stock_id=%s", stock_id)
#         messages.error(request, "Stock issue failed. See server logs.")

#     return redirect(referer)


















# purchase_management/views.py


import logging
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from products.models import Product, WarehouseStock, StockMovement

from .forms import (
    SupplierForm,
    PurchaseOrderForm,
    PurchaseOrderItemFormSet,
    GoodsReceiptTransportForm,
    BillingUpdateForm,
    make_batch_formset,
)
from .models import (
    Supplier,
    PurchaseOrder,
    PurchaseOrderItem,
    GoodsReceipt,
    GoodsReceiptItem,
    DepartmentStock,
)

logger = logging.getLogger(__name__)

ZERO = Decimal("0.000")

ADMIN_ROLES = {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}
RECEIVE_ROLES = ADMIN_ROLES | {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}
PO_ROLES = ADMIN_ROLES | {"PURCHASE_MANAGER"}
BILLING_ROLES = ADMIN_ROLES | {"PURCHASE_MANAGER"}


# ==========================================================
# HELPERS
# ==========================================================

def _profile(user):
    try:
        p = user.profile
        return p if p and p.is_active else None
    except Exception:
        return None


def _require_active_user(user):
    if user.is_superuser:
        return
    if not _profile(user):
        raise PermissionDenied("Account inactive or profile missing.")


def _can_receive(user):
    if user.is_superuser:
        return True
    p = _profile(user)
    return bool(p and p.role in RECEIVE_ROLES)


def _can_manage_po(user):
    if user.is_superuser:
        return True
    p = _profile(user)
    return bool(p and p.role in PO_ROLES)


def _can_manage_billing(user):
    if user.is_superuser:
        return True
    p = _profile(user)
    return bool(p and p.role in BILLING_ROLES)


def _can_quality(user):
    if user.is_superuser:
        return True
    p = _profile(user)
    return bool(p and p.role in (
        ADMIN_ROLES | {"WAREHOUSE_INCHARGE", "PURCHASE_MANAGER"}
    ))


def _generate_grn_number():
    """AVG-GRN-YYYYMM-XXXXXXXX"""
    from uuid import uuid4
    now = timezone.localtime()
    return f"AVG-GRN-{now:%Y%m}-{uuid4().hex[:8].upper()}"


# ==========================================================
# DASHBOARD — supports warehouse mode AND head-office mode
# ==========================================================

@login_required
def dashboard(request):
    _require_active_user(request.user)

    profile = _profile(request.user)
    user_role = profile.role if profile else ""
    is_warehouse = (
        not request.user.is_superuser
        and user_role in {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}
    )

    if is_warehouse:
        wh = profile.location
        base_grns = GoodsReceipt.objects.filter(warehouse=wh)
        context = {
            "warehouse_mode": True,
            "pending_count": base_grns.filter(
                status__in=["PENDING", "RECEIVING"]
            ).count(),
            "completed_count": base_grns.filter(
                status="COMPLETED"
            ).count(),
            "recent_grns": (
                base_grns
                .select_related("supplier")
                .order_by("-grn_date", "-id")[:20]
            ),
        }
        return render(
            request,
            "purchase_management/dashboard.html",
            context,
        )

    # Head Office mode
    pos = PurchaseOrder.objects.select_related("supplier")
    grns = GoodsReceipt.objects.select_related("supplier")

    can_create_po = (
        request.user.is_superuser
        or (profile and profile.role in PO_ROLES)
    )

    context = {
        "warehouse_mode": False,
        "active_suppliers": Supplier.objects.filter(
            is_active=True
        ).count(),
        "open_pos": pos.filter(
            status__in=["OPEN", "PARTIAL"]
        ).count(),
        "total_pos": pos.count(),
        "pending_grns": grns.filter(
            status__in=["PENDING", "RECEIVING"]
        ).count(),
        "completed_grns": grns.filter(status="COMPLETED").count(),
        "recent_pos": pos.order_by("-po_date", "-id")[:10],
        "recent_grns": grns.order_by("-grn_date", "-id")[:10],
        "can_create_po": can_create_po,
    }
    return render(
        request,
        "purchase_management/dashboard.html",
        context,
    )


# ==========================================================
# SUPPLIERS
# ==========================================================

@login_required
def supplier_list(request):
    _require_active_user(request.user)
    q = request.GET.get("q", "").strip()
    suppliers = Supplier.objects.all().order_by("name")
    if q:
        suppliers = suppliers.filter(
            Q(name__icontains=q) | Q(supplier_code__icontains=q)
        )
    return render(request, "purchase_management/supplier_list.html", {
        "suppliers": suppliers,
        "query": q,
        "search": q,
    })


@login_required
def supplier_create(request):
    _require_active_user(request.user)
    if request.method == "POST":
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save()
            messages.success(
                request,
                f"Supplier {supplier.name} created successfully.",
            )
            return redirect("purchase_management:supplier_list")
    else:
        form = SupplierForm()
    return render(request, "purchase_management/supplier_form.html", {
        "form": form,
        "page_title": "Add Supplier",
    })


# ==========================================================
# PURCHASE ORDERS
# ==========================================================

@login_required
def po_list(request):
    _require_active_user(request.user)
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    pos = PurchaseOrder.objects.select_related("supplier").order_by(
        "-po_date", "-id"
    )
    if q:
        pos = pos.filter(
            Q(po_number__icontains=q)
            | Q(supplier__name__icontains=q)
            | Q(items__product__name__icontains=q)
            | Q(items__product__code__icontains=q)
            | Q(items__grade__icontains=q)
        ).distinct()
    if status:
        pos = pos.filter(status=status)

    return render(request, "purchase_management/po_list.html", {
        "pos": pos,
        "purchase_orders": pos,
        "query": q,
        "search": q,
        "selected_status": status,
        "status_choices": PurchaseOrder.STATUS_CHOICES,
    })


@login_required
def po_create(request):
    _require_active_user(request.user)
    if not _can_manage_po(request.user):
        raise PermissionDenied("You do not have permission to create PO.")

    if request.method == "POST":
        form = PurchaseOrderForm(request.POST)
        formset = PurchaseOrderItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    po = form.save(commit=False)
                    po.created_by = request.user
                    po.save()
                    formset.instance = po
                    formset.save()

                    # GRN is auto-created when a PO is saved.
                    if not po.goods_receipts.exists():
                        GoodsReceipt.objects.create(
                            supplier=po.supplier,
                            grn_number=_generate_grn_number(),
                            warehouse=po.warehouse,
                            po_number=po.po_number,
                            po_date=po.po_date,
                            purchase_order=po,
                            status="PENDING",
                        )

                messages.success(
                    request,
                    f"Purchase Order {po.po_number} created successfully. "
                    "GRN auto-created — awaiting warehouse receiving.",
                )
                return redirect("purchase_management:po_detail", pk=po.pk)
            except Exception:
                logger.exception("PO creation failed.")
                messages.error(
                    request,
                    "PO creation failed. Check server logs.",
                )
    else:
        form = PurchaseOrderForm()
        formset = PurchaseOrderItemFormSet()

    return render(request, "purchase_management/po_form.html", {
        "form": form,
        "formset": formset,
        "page_title": "Create Purchase Order",
        "title": "Create Purchase Order",
        "is_edit": False,
    })


@login_required
def po_edit(request, pk):
    _require_active_user(request.user)
    if not _can_manage_po(request.user):
        raise PermissionDenied("You do not have permission to edit PO.")

    po = get_object_or_404(PurchaseOrder, pk=pk)

    if request.method == "POST":
        form = PurchaseOrderForm(request.POST, instance=po)
        formset = PurchaseOrderItemFormSet(request.POST, instance=po)

        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                    formset.save()
                messages.success(
                    request,
                    f"Purchase Order {po.po_number} updated successfully.",
                )
                return redirect("purchase_management:po_detail", pk=po.pk)
            except Exception:
                logger.exception("PO update failed for pk=%s", pk)
                messages.error(request, "PO update failed. Check logs.")
    else:
        form = PurchaseOrderForm(instance=po)
        formset = PurchaseOrderItemFormSet(instance=po)

    return render(request, "purchase_management/po_form.html", {
        "form": form,
        "formset": formset,
        "page_title": f"Edit {po.po_number}",
        "title": f"Edit {po.po_number}",
        "is_edit": True,
        "po": po,
    })


@login_required
def po_detail(request, pk):
    _require_active_user(request.user)
    po = get_object_or_404(
        PurchaseOrder.objects
        .select_related("supplier")
        .prefetch_related("items__product", "goods_receipts"),
        pk=pk,
    )
    return render(request, "purchase_management/po_detail.html", {
        "po": po,
        "items": po.items.select_related("product").all(),
        "grns": po.goods_receipts.select_related("supplier").all(),
    })


# ==========================================================
# GRN REGISTER / PRINT / QUALITY / BILLING
# ==========================================================

@login_required
def grn_list(request):
    _require_active_user(request.user)
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    grns = GoodsReceipt.objects.select_related(
        "supplier", "purchase_order"
    ).order_by("-grn_date", "-id")

    if q:
        grns = grns.filter(
            Q(grn_number__icontains=q)
            | Q(supplier__name__icontains=q)
            | Q(po_number__icontains=q)
        )
    if status:
        grns = grns.filter(status=status)

    context = {
        "grns": grns,
        "query": q,
        "search": q,
        "selected_status": status,
        "status_choices": GoodsReceipt.STATUS_CHOICES,
        "can_update_quality": _can_quality(request.user),
        "can_update_billing": _can_manage_billing(request.user),
    }
    return render(request, "purchase_management/grn_list.html", context)


@login_required
def grn_print(request, pk):
    _require_active_user(request.user)
    grn = get_object_or_404(
        GoodsReceipt.objects
        .select_related("supplier", "purchase_order")
        .prefetch_related("items__product"),
        pk=pk,
    )
    return render(request, "purchase_management/grn_print.html", {
        "grn": grn,
        "items": grn.items.select_related("product").all(),
    })


# ==========================================================
# GRN QUALITY UPDATE — CORRECT COMPLETE WORKING VERSION
# ==========================================================

@login_required
def grn_quality_update(request, pk):
    _require_active_user(request.user)
    grn = get_object_or_404(GoodsReceipt, pk=pk)

    if request.method == "POST":
        item_id = request.POST.get("item_id")
        quality_status = request.POST.get("quality_status")
        quality_remarks = request.POST.get("quality_remarks", "").strip()

        if item_id and quality_status:
            try:
                item = GoodsReceiptItem.objects.get(
                    pk=item_id, receipt=grn
                )
                old_status = item.quality_status
                item.quality_status = quality_status
                item.quality_remarks = quality_remarks[:250]
                item.quality_updated_at = timezone.now()
                item.save(update_fields=[
                    "quality_status",
                    "quality_remarks",
                    "quality_updated_at",
                ])

                # Release or reject QC-held stock when a decision is made.
                if (
                    quality_status in {"ACCEPTED", "REJECTED"}
                    and old_status == "PENDING"
                ):
                    held = item.deviation_quantity or ZERO
                    if held > ZERO:
                        with transaction.atomic():
                            stock = (
                                WarehouseStock.objects
                                .select_for_update()
                                .filter(
                                    product=item.product,
                                    warehouse=grn.warehouse,
                                )
                                .first()
                            )
                            if stock and stock.qc_hold_quantity >= held:
                                stock.qc_hold_quantity -= held
                                stock.save(update_fields=[
                                    "qc_hold_quantity", "updated_at",
                                ])
                                if quality_status == "REJECTED":
                                    StockMovement.objects.create(
                                        warehouse_stock=stock,
                                        movement_type="ADJUSTMENT_OUT",
                                        quantity=held,
                                        reference=grn.grn_number,
                                        notes=(
                                            f"QC rejected "
                                            f"{item.product.code} "
                                            f"batch {item.batch_lot_number}"
                                        )[:250],
                                    )

                messages.success(
                    request,
                    f"Quality updated for {item.product.code}.",
                )
            except GoodsReceiptItem.DoesNotExist:
                messages.error(request, "Item not found.")
        else:
            messages.error(
                request, "Select an item and a quality status."
            )
        return redirect(
            "purchase_management:grn_quality_update", pk=grn.pk
        )

    items = list(
        grn.items.select_related("product").order_by("id")
    )

    quality_items = [
        i for i in items
        if (i.deviation_quantity or ZERO) > ZERO
        and i.quality_status == "PENDING"
    ]
    completed_quality_items = [
        i for i in items
        if (i.deviation_quantity or ZERO) > ZERO
        and i.quality_status != "PENDING"
    ]

    return render(
        request,
        "purchase_management/grn_quality_update.html",
        {
            "grn": grn,
            "items": items,
            "quality_items": quality_items,
            "completed_quality_items": completed_quality_items,
            "quality_choices": GoodsReceiptItem.QUALITY_STATUS,
        },
    )


@login_required
def material_billing(request):
    _require_active_user(request.user)
    q = request.GET.get("q", "").strip()
    items = (
        GoodsReceiptItem.objects
        .select_related("receipt", "receipt__supplier", "product")
        .filter(receipt__status="COMPLETED")
        .order_by("-id")
    )
    if q:
        items = items.filter(
            Q(receipt__grn_number__icontains=q)
            | Q(receipt__supplier__name__icontains=q)
            | Q(product__code__icontains=q)
            | Q(product__name__icontains=q)
        )
    return render(request, "purchase_management/material_billing.html", {
        "items": items,
        "query": q,
        "search": q,
    })


@login_required
def billing_update(request, pk):
    _require_active_user(request.user)
    if not _can_manage_billing(request.user):
        raise PermissionDenied("No permission to update billing.")

    item = get_object_or_404(
        GoodsReceiptItem.objects.select_related("receipt", "product"),
        pk=pk,
    )

    if request.method == "POST":
        form = BillingUpdateForm(request.POST, instance=item)
        if form.is_valid():
            try:
                form.save()
                messages.success(
                    request,
                    f"Billing updated for {item.product.code}.",
                )
                return redirect("purchase_management:material_billing")
            except ValidationError as exc:
                messages.error(request, str(exc))
    else:
        form = BillingUpdateForm(instance=item)

    return render(request, "purchase_management/billing_update.html", {
        "form": form,
        "item": item,
    })


@login_required
def grn_billing_update(request, pk):
    _require_active_user(request.user)
    if not _can_manage_billing(request.user):
        raise PermissionDenied("No permission to update billing.")

    grn = get_object_or_404(
        GoodsReceipt.objects.select_related("supplier"),
        pk=pk,
    )

    if grn.status != "COMPLETED":
        messages.error(
            request,
            "Billing can only be updated for completed GRNs.",
        )
        return redirect("purchase_management:grn_list")

    items = grn.items.select_related("product").all()

    if request.method == "POST":
        updated = 0
        for item in items:
            item_id = str(item.pk)
            if f"billing_option_{item_id}" not in request.POST:
                continue

            billing_option = request.POST.get(
                f"billing_option_{item_id}"
            )
            billed_qty = request.POST.get(f"billed_quantity_{item_id}")
            invoice_number = request.POST.get(
                f"invoice_number_{item_id}", ""
            ).strip()
            invoice_date = request.POST.get(
                f"invoice_date_{item_id}"
            ) or None

            try:
                billed = Decimal(billed_qty) if billed_qty else ZERO
                if billed < ZERO:
                    raise ValidationError("Negative quantity.")
                if billed > item.received_quantity:
                    raise ValidationError(
                        "Billed quantity exceeds received."
                    )
                if billing_option == "UNBILLED":
                    billed = ZERO
                    invoice_number = ""
                    invoice_date = None
                item.billing_option = billing_option
                item.billed_quantity = billed
                item.invoice_number = invoice_number
                item.invoice_date = invoice_date
                item.save(update_fields=[
                    "billing_option", "billed_quantity",
                    "invoice_number", "invoice_date",
                ])
                updated += 1
            except Exception as exc:
                messages.error(
                    request,
                    f"Item {item.product.code}: {exc}",
                )

        if updated:
            messages.success(
                request, f"Updated billing for {updated} item(s)."
            )
        return redirect(
            "purchase_management:grn_billing_update", pk=grn.pk
        )

    return render(request, "purchase_management/grn_billing_update.html", {
        "grn": grn,
        "items": items,
    })


@login_required
def department_stock(request):
    _require_active_user(request.user)
    rows = (
        DepartmentStock.objects
        .select_related("product", "department")
        .order_by("warehouse", "department__name", "product__code")
    )
    return render(request, "purchase_management/department_stock.html", {
        "rows": rows,
    })


# ==========================================================
# WAREHOUSE RECEIVING — MULTI-BATCH
# *** CRITICAL: calls grn.submit_and_post() on submit ***
# ==========================================================

@login_required
def grn_receive(request, grn_pk):
    """
    Warehouse receiving screen.

    GET  : render one batch formset per PO item.
    POST : validate all formsets, save items, branch on
           action=save (draft, no posting) vs action=submit
           (calls grn.submit_and_post → creates StockMovement,
           updates WarehouseStock.qc_hold, updates PO item
           received_quantity, refreshes PO status, sets
           GRN status=COMPLETED + posted_at).
    """
    _require_active_user(request.user)

    if not _can_receive(request.user):
        raise PermissionDenied(
            "You do not have permission to receive goods."
        )

    grn = get_object_or_404(
        GoodsReceipt.objects.select_related("supplier", "purchase_order"),
        pk=grn_pk,
    )

    if grn.status == "COMPLETED":
        messages.info(request, "This GRN is already completed.")
        return redirect("purchase_management:grn_list")

    # Build the list of PO items this GRN is receiving against.
    po_items = []
    if grn.purchase_order_id:
        po_items = list(
            grn.purchase_order.items
            .select_related("product")
            .order_by("id")
        )
    else:
        for item in grn.items.select_related("product").order_by("id"):
            po_items.append(item.po_item or _pseudo_po_item(item))

    transport_form = GoodsReceiptTransportForm(
        request.POST or None,
        instance=grn,
        user=request.user,
    )

    formsets = []
    for po_item in po_items:
        fs = make_batch_formset(
            grn=grn,
            po_item=po_item,
            data=request.POST if request.method == "POST" else None,
        )
        formsets.append((po_item, fs))

    if request.method == "POST":
        action = request.POST.get("action", "submit")

        all_valid = transport_form.is_valid()
        for _, fs in formsets:
            if not fs.is_valid():
                all_valid = False

        if all_valid:
            try:
                with transaction.atomic():
                    # 1. Save header WITHOUT completing yet.
                    header = transport_form.save(commit=False)
                    header.status = "RECEIVING"
                    header.save()

                    # 2. Save each batch formset.
                    for _, fs in formsets:
                        for form in fs.forms:
                            if not form.cleaned_data:
                                continue
                            if form.cleaned_data.get("DELETE"):
                                if form.instance.pk:
                                    form.instance.delete()
                                continue
                            if not form.has_changed() and not form.instance.pk:
                                continue
                            inst = form.save(commit=False)
                            inst.receipt = grn
                            inst.save()

                    # 3a. Save Draft → redirect back, do NOT post.
                    if action == "save":
                        messages.success(
                            request,
                            f"GRN {grn.grn_number} saved as draft. "
                            "Stock not yet posted.",
                        )
                        return redirect(
                            "purchase_management:grn_receive",
                            grn_pk=grn.pk,
                        )

                    # 3b. Submit → post stock + PO updates.
                    grn.refresh_from_db()
                    grn.submit_and_post(request.user)

                messages.success(
                    request,
                    f"GRN {grn.grn_number} received and stock posted.",
                )
                return redirect("purchase_management:grn_list")

            except ValidationError as exc:
                messages.error(request, f"Could not post GRN: {exc}")
            except Exception:
                logger.exception(
                    "GRN receiving failed for grn_pk=%s", grn_pk
                )
                messages.error(
                    request,
                    "Receiving failed. Check server logs for details.",
                )
        else:
            messages.error(
                request,
                "Please fix the highlighted errors before submitting.",
            )

    return render(
        request,
        "purchase_management/grn_from_po_form.html",
        {
            "grn": grn,
            "po": grn.purchase_order,
            "transport_form": transport_form,
            "batch_formsets": formsets,
            "formsets": formsets,
            "po_items": po_items,
            "title": f"Receive {grn.grn_number}",
        },
    )


def _pseudo_po_item(grn_item):
    """
    When a GRN has no linked PO, we still need an object with
    .pk, .product, .pending_quantity for make_batch_formset and
    BaseBatchFormSet validation.
    """
    class _Pseudo:
        pk = grn_item.pk
        product = grn_item.product
        pending_quantity = grn_item.received_quantity
        quantity = grn_item.received_quantity
        received_quantity = ZERO
        uom = grn_item.product.base_uom
        grade = grn_item.grade
    return _Pseudo()


# ==========================================================
# STOCK ISSUE — OUTBOUND / DECREMENT
# ==========================================================

@login_required
@require_POST
def stock_issue(request):
    """
    Outbound stock movement — decrements WarehouseStock.

    POST fields:
        warehouse_stock_id : int
        movement_type      : SALES_ISSUE | ADJUSTMENT_OUT | TRANSFER_OUT
        quantity           : decimal > 0
        reference          : str (optional)
        notes              : str (optional)
    """
    _require_active_user(request.user)

    stock_id = request.POST.get("warehouse_stock_id")
    movement_type = (request.POST.get("movement_type") or "").strip()
    raw_qty = request.POST.get("quantity")
    reference = (request.POST.get("reference") or "").strip()
    notes = (request.POST.get("notes") or "").strip()

    ALLOWED_OUT = {"SALES_ISSUE", "ADJUSTMENT_OUT", "TRANSFER_OUT"}

    referer = request.META.get("HTTP_REFERER", "/")

    if movement_type not in ALLOWED_OUT:
        messages.error(request, "Invalid movement type.")
        return redirect(referer)

    try:
        qty = Decimal(raw_qty)
    except Exception:
        messages.error(request, "Quantity is not a valid number.")
        return redirect(referer)

    if qty <= ZERO:
        messages.error(request, "Quantity must be greater than zero.")
        return redirect(referer)

    try:
        with transaction.atomic():
            stock = WarehouseStock.objects.select_for_update().get(
                pk=stock_id
            )
            available = stock.available_to_sell
            if qty > available:
                raise ValidationError(
                    f"Insufficient available stock. "
                    f"Available: {available}, requested: {qty}."
                )
            StockMovement.objects.create(
                warehouse_stock=stock,
                movement_type=movement_type,
                quantity=qty,
                reference=reference,
                notes=notes[:250],
            )
        messages.success(
            request,
            f"Stock issued: {qty} ({movement_type}).",
        )
    except ValidationError as exc:
        messages.error(request, str(exc))
    except WarehouseStock.DoesNotExist:
        messages.error(request, "Warehouse stock record not found.")
    except Exception:
        logger.exception("Stock issue failed for stock_id=%s", stock_id)
        messages.error(request, "Stock issue failed. See server logs.")

    return redirect(referer)