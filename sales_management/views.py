






# # import logging
# # from collections import defaultdict
# # from decimal import Decimal
# # from uuid import uuid4

# # from django.contrib import messages
# # from django.contrib.auth.decorators import login_required
# # from django.core.exceptions import PermissionDenied, ValidationError
# # from django.db import transaction
# # from django.db.models import Q
# # from django.shortcuts import get_object_or_404, redirect, render
# # from django.utils import timezone

# # from products.models import Product, WarehouseStock, StockMovement

# # from .models import (
# #     Customer,
# #     SalesOrder,
# #     SalesOrderItem,
# #     StockReservation,
# #     DeliveryChallan,
# #     DeliveryChallanItem,
# #     SalesInvoice,
# #     SalesInvoiceItem,
# #     DeliveryOrder,
# #     DeliveryOrderItem,
# #     DeliveryOrderActivity,
# # )

# # from .forms import (
# #     CustomerForm,
# #     SalesOrderForm,
# #     SalesOrderItemFormSet,
# #     DeliveryChallanForm,
# #     DeliveryChallanItemFormSet,
# #     SalesInvoiceForm,
# #     SalesInvoiceItemFormSet,
# #     SalesPaymentForm,
# #     DeliveryOrderHeadOfficeForm,
# #     DeliveryOrderBillingForm,
# #     DeliveryOrderItemFormSet,
# #     DeliveryOrderDispatchForm,
# # )

# # logger = logging.getLogger(__name__)

# # ZERO = Decimal("0.000")
# # MONEY_ZERO = Decimal("0.00")


# # # ============================================================
# # # ROLES AND COMMON HELPERS
# # # ============================================================

# # ADMIN_ROLES = {
# #     "SYSTEM_ADMIN",
# #     "HEAD_OFFICE_ADMIN",
# #     "SALES_MANAGER",
# # }

# # SALES_ROLES = ADMIN_ROLES | {
# #     "SALES_EXECUTIVE",
# #     "SALES_PERSON",
# #     "PURCHASE_MANAGER",
# #     "WAREHOUSE_INCHARGE",
# #     "WAREHOUSE_OPERATOR",
# # }


# # def _user_role(user):
# #     if user.is_superuser:
# #         return "SYSTEM_ADMIN"

# #     profile = getattr(user, "profile", None)

# #     if not profile:
# #         return ""

# #     return str(getattr(profile, "role", "") or "").upper()


# # def _require_sales_access(user):
# #     role = _user_role(user)

# #     if role and role not in SALES_ROLES:
# #         raise PermissionDenied(
# #             "You do not have permission to access Sales Management."
# #         )


# # def _require_sales_admin(user):
# #     role = _user_role(user)

# #     if role and role not in ADMIN_ROLES:
# #         raise PermissionDenied(
# #             "You do not have permission to perform this action."
# #         )


# # def _generate_number(prefix):
# #     date_part = timezone.localdate().strftime("%Y%m%d")
# #     random_part = uuid4().hex[:8].upper()

# #     return f"{prefix}-{date_part}-{random_part}"


# # def _generate_customer_code():
# #     """
# #     Generate AVG-CUS-00001, AVG-CUS-00002, etc.
# #     """

# #     codes = Customer.objects.filter(
# #         customer_code__startswith="AVG-CUS-"
# #     ).values_list("customer_code", flat=True)

# #     highest_number = 0

# #     for code in codes:
# #         try:
# #             number = int(code.split("-")[-1])
# #             highest_number = max(highest_number, number)
# #         except (ValueError, IndexError):
# #             continue

# #     return f"AVG-CUS-{highest_number + 1:05d}"


# # def _save_formset_items(formset, parent, parent_field, product_field=False):
# #     """
# #     Save inline formset objects and attach the parent.

# #     For Delivery Challan and Sales Invoice items, product is copied
# #     from the selected Sales Order item.
# #     """

# #     objects = formset.save(commit=False)

# #     for deleted_object in formset.deleted_objects:
# #         deleted_object.delete()

# #     for obj in objects:
# #         setattr(obj, parent_field, parent)

# #         if product_field and hasattr(obj, "sales_order_item"):
# #             order_item = obj.sales_order_item
# #             obj.product = order_item.product

# #             if not obj.uom:
# #                 obj.uom = order_item.uom or "KG"

# #         if hasattr(obj, "description") and not obj.description:
# #             product = getattr(obj, "product", None)

# #             if product:
# #                 obj.description = (
# #                     getattr(product, "name", "") or str(product)
# #                 )

# #         if hasattr(obj, "uom") and not obj.uom:
# #             product = getattr(obj, "product", None)
# #             obj.uom = getattr(product, "base_uom", "KG") or "KG"

# #         obj.save()

# #     formset.save_m2m()


# # def _get_challan_item_formset(request, sales_order=None, instance=None):
# #     kwargs = {
# #         "instance": instance,
# #         "prefix": "items",
# #         "form_kwargs": {
# #             "sales_order": sales_order,
# #         },
# #     }

# #     if request.method == "POST":
# #         return DeliveryChallanItemFormSet(request.POST, **kwargs)

# #     return DeliveryChallanItemFormSet(**kwargs)


# # def _get_invoice_item_formset(request, sales_order=None, instance=None):
# #     kwargs = {
# #         "instance": instance,
# #         "prefix": "items",
# #         "form_kwargs": {
# #             "sales_order": sales_order,
# #         },
# #     }

# #     if request.method == "POST":
# #         return SalesInvoiceItemFormSet(request.POST, **kwargs)

# #     return SalesInvoiceItemFormSet(**kwargs)


# # def _update_sales_order_status(order):
# #     """
# #     Update Sales Order delivery status using dispatched challans.
# #     """

# #     items = order.items.all()

# #     if not items.exists():
# #         return

# #     total_quantity = ZERO
# #     delivered_quantity = ZERO

# #     for item in items:
# #         total_quantity += item.quantity
# #         delivered_quantity += item.delivered_quantity

# #     if delivered_quantity <= ZERO:
# #         return

# #     if delivered_quantity >= total_quantity:
# #         order.status = "DELIVERED"
# #     else:
# #         order.status = "PARTIAL"

# #     order.save(
# #         update_fields=["status", "updated_at"]
# #     )


# # def _get_order_item_invoiced_quantity(order_item, exclude_invoice=None):
# #     invoices = SalesInvoiceItem.objects.filter(
# #         sales_order_item=order_item,
# #         sales_invoice__status__in=[
# #             "ISSUED",
# #             "PARTIAL",
# #             "PAID",
# #         ],
# #     )

# #     if exclude_invoice:
# #         invoices = invoices.exclude(
# #             sales_invoice=exclude_invoice
# #         )

# #     total = ZERO

# #     for item in invoices:
# #         total += item.quantity

# #     return total


# # def _create_stock_issue(stock, quantity, reference, notes):
# #     """
# #     Create a stock ledger issue.

# #     StockMovement calculates physical stock from its movement type.
# #     Do not directly reduce opening_stock or increase reserved_quantity.
# #     """

# #     if quantity <= ZERO:
# #         return

# #     StockMovement.objects.create(
# #         warehouse_stock=stock,
# #         movement_type="SALES_ISSUE",
# #         quantity=quantity,
# #         reference=reference,
# #         notes=notes,
# #     )


# # # ============================================================
# # # DASHBOARD
# # # ============================================================

# # @login_required
# # def dashboard(request):
# #     _require_sales_access(request.user)

# #     active_customers = Customer.objects.filter(
# #         status="ACTIVE"
# #     ).count()

# #     total_customers = Customer.objects.count()

# #     total_orders = SalesOrder.objects.exclude(
# #         status="CANCELLED"
# #     ).count()

# #     pending_orders = SalesOrder.objects.filter(
# #         status__in=["DRAFT", "PENDING"]
# #     ).count()

# #     total_dos = DeliveryOrder.objects.exclude(
# #         status="CANCELLED"
# #     ).count()

# #     assigned_dos = DeliveryOrder.objects.filter(
# #         status="ASSIGNED"
# #     ).count()

# #     dispatched_dos = DeliveryOrder.objects.filter(
# #         status="DISPATCHED"
# #     ).count()

# #     total_invoices = SalesInvoice.objects.exclude(
# #         status="CANCELLED"
# #     ).count()

# #     recent_orders = (
# #         SalesOrder.objects
# #         .select_related("customer")
# #         .order_by("-created_at")[:10]
# #     )

# #     recent_dos = (
# #         DeliveryOrder.objects
# #         .select_related("customer")
# #         .order_by("-created_at")[:10]
# #     )

# #     return render(
# #         request,
# #         "sales_management/dashboard.html",
# #         {
# #             "active_customers": active_customers,
# #             "total_customers": total_customers,
# #             "total_orders": total_orders,
# #             "pending_orders": pending_orders,
# #             "total_dos": total_dos,
# #             "total_delivery_orders": total_dos,
# #             "assigned_dos": assigned_dos,
# #             "dispatched_dos": dispatched_dos,
# #             "total_invoices": total_invoices,
# #             "recent_orders": recent_orders,
# #             "recent_dos": recent_dos,
# #         },
# #     )


# # # ============================================================
# # # CUSTOMER MANAGEMENT
# # # ============================================================

# # @login_required
# # def customer_list(request):
# #     _require_sales_access(request.user)

# #     customers = Customer.objects.all()

# #     search = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()

# #     if search:
# #         customers = customers.filter(
# #             Q(customer_code__icontains=search)
# #             | Q(company_name__icontains=search)
# #             | Q(contact_person__icontains=search)
# #             | Q(mobile__icontains=search)
# #             | Q(gstin__icontains=search)
# #         )

# #     if status:
# #         customers = customers.filter(status=status)

# #     customers = customers.order_by("company_name")

# #     return render(
# #         request,
# #         "sales_management/customer_list.html",
# #         {
# #             "customers": customers,
# #             "search": search,
# #             "selected_status": status,
# #         },
# #     )


# # @login_required
# # def customer_create(request):
# #     _require_sales_access(request.user)

# #     if request.method == "POST":
# #         form = CustomerForm(request.POST)

# #         if form.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     customer = form.save(commit=False)

# #                     if not customer.customer_code:
# #                         customer.customer_code = _generate_customer_code()

# #                     customer.save()

# #                 messages.success(
# #                     request,
# #                     f"Customer {customer.company_name} created successfully.",
# #                 )

# #                 return redirect(
# #                     "sales_management:customer_list"
# #                 )

# #             except Exception:
# #                 logger.exception("Customer creation failed.")
# #                 form.add_error(
# #                     None,
# #                     "Customer could not be created. Please check the details and try again.",
# #                 )

# #     else:
# #         form = CustomerForm()

# #     return render(
# #         request,
# #         "sales_management/customer_form.html",
# #         {
# #             "form": form,
# #             "page_title": "Add Customer",
# #         },
# #     )


# # @login_required
# # def customer_edit(request, pk):
# #     _require_sales_access(request.user)

# #     customer = get_object_or_404(Customer, pk=pk)

# #     if request.method == "POST":
# #         form = CustomerForm(
# #             request.POST,
# #             instance=customer,
# #         )

# #         if form.is_valid():
# #             form.save()

# #             messages.success(
# #                 request,
# #                 "Customer updated successfully.",
# #             )

# #             return redirect(
# #                 "sales_management:customer_detail",
# #                 pk=customer.pk,
# #             )

# #     else:
# #         form = CustomerForm(instance=customer)

# #     return render(
# #         request,
# #         "sales_management/customer_form.html",
# #         {
# #             "form": form,
# #             "customer": customer,
# #             "page_title": "Edit Customer",
# #         },
# #     )


# # @login_required
# # def customer_detail(request, pk):
# #     _require_sales_access(request.user)

# #     customer = get_object_or_404(Customer, pk=pk)

# #     delivery_orders = (
# #         customer.delivery_orders
# #         .order_by("-do_date")[:20]
# #     )

# #     sales_orders = (
# #         customer.sales_orders
# #         .order_by("-order_date")[:20]
# #     )

# #     invoices = (
# #         customer.sales_invoices
# #         .order_by("-invoice_date")[:20]
# #     )

# #     return render(
# #         request,
# #         "sales_management/customer_detail.html",
# #         {
# #             "customer": customer,
# #             "delivery_orders": delivery_orders,
# #             "sales_orders": sales_orders,
# #             "invoices": invoices,
# #         },
# #     )


# # # ============================================================
# # # SALES ORDER MANAGEMENT
# # # ============================================================

# # @login_required
# # def sales_order_list(request):
# #     _require_sales_access(request.user)

# #     orders = SalesOrder.objects.select_related("customer")

# #     search = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()
# #     warehouse = request.GET.get("warehouse", "").strip()

# #     if search:
# #         orders = orders.filter(
# #             Q(order_number__icontains=search)
# #             | Q(customer__company_name__icontains=search)
# #             | Q(customer_reference__icontains=search)
# #         )

# #     if status:
# #         orders = orders.filter(status=status)

# #     if warehouse:
# #         orders = orders.filter(warehouse=warehouse)

# #     orders = orders.order_by("-order_date", "-id")

# #     return render(
# #         request,
# #         "sales_management/sales_order_list.html",
# #         {
# #             "orders": orders,
# #             "sales_orders": orders,
# #             "search": search,
# #             "selected_status": status,
# #             "selected_warehouse": warehouse,
# #         },
# #     )


# # @login_required
# # def sales_order_create(request):
# #     _require_sales_access(request.user)

# #     if request.method == "POST":
# #         form = SalesOrderForm(request.POST)

# #         formset = SalesOrderItemFormSet(
# #             request.POST,
# #             prefix="items",
# #         )

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     order = form.save(commit=False)
# #                     order.order_number = _generate_number("SO")
# #                     order.status = "DRAFT"
# #                     order.created_by = request.user
# #                     order.save()

# #                     _save_formset_items(
# #                         formset,
# #                         order,
# #                         "sales_order",
# #                     )

# #                     if not order.items.exists():
# #                         raise ValidationError(
# #                             "Please add at least one product."
# #                         )

# #                 messages.success(
# #                     request,
# #                     f"Sales Order {order.order_number} created successfully.",
# #                 )

# #                 return redirect(
# #                     "sales_management:sales_order_detail",
# #                     pk=order.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = SalesOrderForm()

# #         formset = SalesOrderItemFormSet(
# #             prefix="items",
# #         )

# #     return render(
# #         request,
# #         "sales_management/sales_order_form.html",
# #         {
# #             "form": form,
# #             "formset": formset,
# #             "page_title": "Create Sales Order",
# #         },
# #     )


# # @login_required
# # def sales_order_detail(request, pk):
# #     _require_sales_access(request.user)

# #     order = get_object_or_404(
# #         SalesOrder.objects.select_related("customer"),
# #         pk=pk,
# #     )

# #     items = order.items.select_related("product").all()

# #     reservations = (
# #         StockReservation.objects
# #         .filter(sales_order_item__sales_order=order)
# #         .select_related(
# #             "warehouse_stock",
# #             "sales_order_item",
# #         )
# #     )

# #     delivery_challans = (
# #         order.delivery_challans
# #         .prefetch_related("items")
# #         .order_by("-challan_date")
# #     )

# #     invoices = order.invoices.order_by("-invoice_date")

# #     return render(
# #         request,
# #         "sales_management/sales_order_detail.html",
# #         {
# #             "order": order,
# #             "sales_order": order,
# #             "items": items,
# #             "reservations": reservations,
# #             "delivery_challans": delivery_challans,
# #             "challans": delivery_challans,
# #             "invoices": invoices,
# #             "subtotal": order.subtotal,
# #             "total_tax": order.total_tax,
# #             "grand_total": order.grand_total,
# #             "total_quantity": order.total_quantity,
# #             "delivered_quantity": order.delivered_quantity,
# #             "pending_quantity": order.pending_quantity,
# #         },
# #     )


# # @login_required
# # def sales_order_edit(request, pk):
# #     _require_sales_access(request.user)

# #     order = get_object_or_404(SalesOrder, pk=pk)

# #     if order.status not in ["DRAFT", "PENDING"]:
# #         messages.error(
# #             request,
# #             "Only Draft or Pending Sales Orders can be edited.",
# #         )

# #         return redirect(
# #             "sales_management:sales_order_detail",
# #             pk=order.pk,
# #         )

# #     if request.method == "POST":
# #         form = SalesOrderForm(
# #             request.POST,
# #             instance=order,
# #         )

# #         formset = SalesOrderItemFormSet(
# #             request.POST,
# #             instance=order,
# #             prefix="items",
# #         )

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     form.save()

# #                     _save_formset_items(
# #                         formset,
# #                         order,
# #                         "sales_order",
# #                     )

# #                     if not order.items.exists():
# #                         raise ValidationError(
# #                             "A Sales Order must contain at least one item."
# #                         )

# #                 messages.success(
# #                     request,
# #                     "Sales Order updated successfully.",
# #                 )

# #                 return redirect(
# #                     "sales_management:sales_order_detail",
# #                     pk=order.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = SalesOrderForm(instance=order)

# #         formset = SalesOrderItemFormSet(
# #             instance=order,
# #             prefix="items",
# #         )

# #     return render(
# #         request,
# #         "sales_management/sales_order_form.html",
# #         {
# #             "form": form,
# #             "formset": formset,
# #             "order": order,
# #             "sales_order": order,
# #             "page_title": "Edit Sales Order",
# #         },
# #     )


# # @login_required
# # def sales_order_approve(request, pk):
# #     _require_sales_admin(request.user)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:sales_order_detail",
# #             pk=pk,
# #         )

# #     try:
# #         with transaction.atomic():
# #             order = get_object_or_404(
# #                 SalesOrder.objects.select_for_update(),
# #                 pk=pk,
# #             )

# #             if order.status not in ["DRAFT", "PENDING"]:
# #                 raise ValidationError(
# #                     "Only Draft or Pending Sales Orders can be approved."
# #                 )

# #             items = list(
# #                 order.items.select_related("product")
# #             )

# #             if not items:
# #                 raise ValidationError(
# #                     "Cannot approve an order without products."
# #                 )

# #             required_by_product = defaultdict(lambda: ZERO)

# #             for item in items:
# #                 required_by_product[item.product_id] += item.quantity

# #             stocks_by_product = {}

# #             for product_id, required_quantity in required_by_product.items():
# #                 stock = (
# #                     WarehouseStock.objects
# #                     .select_for_update()
# #                     .filter(
# #                         product_id=product_id,
# #                         warehouse=order.warehouse,
# #                     )
# #                     .first()
# #                 )

# #                 if not stock:
# #                     product = Product.objects.filter(
# #                         pk=product_id
# #                     ).first()

# #                     raise ValidationError(
# #                         f"No stock record exists for {product or product_id} "
# #                         f"in {order.warehouse}."
# #                     )

# #                 if stock.available_to_sell < required_quantity:
# #                     raise ValidationError(
# #                         f"Insufficient stock for {stock.product}. "
# #                         f"Required: {required_quantity}; "
# #                         f"Available: {stock.available_to_sell}."
# #                     )

# #                 stocks_by_product[product_id] = stock

# #             for item in items:
# #                 stock = stocks_by_product[item.product_id]

# #                 stock.reserved_quantity += item.quantity

# #                 stock.save(
# #                     update_fields=["reserved_quantity"]
# #                 )

# #                 StockReservation.objects.create(
# #                     sales_order_item=item,
# #                     warehouse_stock=stock,
# #                     reserved_quantity=item.quantity,
# #                     dispatched_quantity=ZERO,
# #                     status="ACTIVE",
# #                 )

# #             order.status = "APPROVED"
# #             order.approved_by = request.user
# #             order.approved_at = timezone.now()

# #             order.save(
# #                 update_fields=[
# #                     "status",
# #                     "approved_by",
# #                     "approved_at",
# #                     "updated_at",
# #                 ]
# #             )

# #         messages.success(
# #             request,
# #             f"Sales Order {order.order_number} approved and stock reserved.",
# #         )

# #     except ValidationError as exc:
# #         messages.error(request, str(exc))

# #     return redirect(
# #         "sales_management:sales_order_detail",
# #         pk=pk,
# #     )


# # @login_required
# # def sales_order_cancel(request, pk):
# #     _require_sales_admin(request.user)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:sales_order_detail",
# #             pk=pk,
# #         )

# #     try:
# #         with transaction.atomic():
# #             order = get_object_or_404(
# #                 SalesOrder.objects.select_for_update(),
# #                 pk=pk,
# #             )

# #             if order.status in ["DELIVERED", "CANCELLED"]:
# #                 raise ValidationError(
# #                     "This Sales Order cannot be cancelled."
# #                 )

# #             reservations = (
# #                 StockReservation.objects
# #                 .select_for_update()
# #                 .filter(
# #                     sales_order_item__sales_order=order,
# #                     status__in=["ACTIVE", "PARTIAL"],
# #                 )
# #                 .select_related("warehouse_stock")
# #             )

# #             for reservation in reservations:
# #                 remaining = reservation.remaining_quantity

# #                 if remaining > ZERO:
# #                     stock = reservation.warehouse_stock

# #                     stock.reserved_quantity = max(
# #                         stock.reserved_quantity - remaining,
# #                         ZERO,
# #                     )

# #                     stock.save(
# #                         update_fields=["reserved_quantity"]
# #                     )

# #                 reservation.status = "RELEASED"

# #                 reservation.save(
# #                     update_fields=["status", "updated_at"]
# #                 )

# #             order.status = "CANCELLED"

# #             order.save(
# #                 update_fields=["status", "updated_at"]
# #             )

# #         messages.success(
# #             request,
# #             f"Sales Order {order.order_number} cancelled.",
# #         )

# #     except ValidationError as exc:
# #         messages.error(request, str(exc))

# #     return redirect(
# #         "sales_management:sales_order_detail",
# #         pk=pk,
# #     )


# # # ============================================================
# # # DELIVERY CHALLAN MANAGEMENT
# # # ============================================================

# # @login_required
# # def delivery_challan_list(request):
# #     _require_sales_access(request.user)

# #     challans = DeliveryChallan.objects.select_related(
# #         "customer",
# #         "sales_order",
# #     )

# #     search = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()

# #     if search:
# #         challans = challans.filter(
# #             Q(challan_number__icontains=search)
# #             | Q(customer__company_name__icontains=search)
# #             | Q(sales_order__order_number__icontains=search)
# #         )

# #     if status:
# #         challans = challans.filter(status=status)

# #     challans = challans.order_by("-challan_date", "-id")

# #     return render(
# #         request,
# #         "sales_management/delivery_challan_list.html",
# #         {
# #             "challans": challans,
# #             "delivery_challans": challans,
# #             "search": search,
# #             "selected_status": status,
# #         },
# #     )


# # @login_required
# # def delivery_challan_create(request):
# #     _require_sales_access(request.user)

# #     selected_order = None

# #     if request.method == "POST":
# #         form = DeliveryChallanForm(request.POST)

# #         if form.is_valid():
# #             selected_order = form.cleaned_data.get("sales_order")

# #         formset = _get_challan_item_formset(
# #             request,
# #             sales_order=selected_order,
# #         )

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     challan = form.save(commit=False)

# #                     challan.challan_number = _generate_number("DC")
# #                     challan.customer = challan.sales_order.customer
# #                     challan.warehouse = challan.sales_order.warehouse
# #                     challan.status = "DRAFT"
# #                     challan.created_by = request.user
# #                     challan.save()

# #                     _save_formset_items(
# #                         formset,
# #                         challan,
# #                         "delivery_challan",
# #                         product_field=True,
# #                     )

# #                     if not challan.items.exists():
# #                         raise ValidationError(
# #                             "Please add at least one delivery item."
# #                         )

# #                 messages.success(
# #                     request,
# #                     f"Delivery Challan {challan.challan_number} created.",
# #                 )

# #                 return redirect(
# #                     "sales_management:delivery_challan_detail",
# #                     pk=challan.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = DeliveryChallanForm()

# #         formset = _get_challan_item_formset(request)

# #     return render(
# #         request,
# #         "sales_management/delivery_challan_form.html",
# #         {
# #             "form": form,
# #             "formset": formset,
# #             "page_title": "Create Delivery Challan",
# #             "selected_order": selected_order,
# #         },
# #     )


# # @login_required
# # def delivery_challan_detail(request, pk):
# #     _require_sales_access(request.user)

# #     challan = get_object_or_404(
# #         DeliveryChallan.objects.select_related(
# #             "customer",
# #             "sales_order",
# #         ),
# #         pk=pk,
# #     )

# #     items = challan.items.select_related(
# #         "product",
# #         "sales_order_item",
# #     )

# #     return render(
# #         request,
# #         "sales_management/delivery_challan_detail.html",
# #         {
# #             "challan": challan,
# #             "delivery_challan": challan,
# #             "items": items,
# #             "total_quantity": challan.total_quantity,
# #         },
# #     )


# # @login_required
# # def delivery_challan_dispatch(request, pk):
# #     _require_sales_access(request.user)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:delivery_challan_detail",
# #             pk=pk,
# #         )

# #     try:
# #         with transaction.atomic():
# #             challan = get_object_or_404(
# #                 DeliveryChallan.objects.select_for_update(),
# #                 pk=pk,
# #             )

# #             if challan.status != "DRAFT":
# #                 raise ValidationError(
# #                     "Only Draft Delivery Challans can be dispatched."
# #                 )

# #             order = SalesOrder.objects.select_for_update().get(
# #                 pk=challan.sales_order_id
# #             )

# #             if order.status not in ["APPROVED", "PARTIAL"]:
# #                 raise ValidationError(
# #                     "The linked Sales Order is not approved for dispatch."
# #                 )

# #             items = list(
# #                 challan.items.select_related(
# #                     "sales_order_item",
# #                     "product",
# #                 )
# #             )

# #             if not items:
# #                 raise ValidationError(
# #                     "This Delivery Challan has no items."
# #                 )

# #             required_by_order_item = defaultdict(lambda: ZERO)

# #             for item in items:
# #                 required_by_order_item[item.sales_order_item_id] += item.quantity

# #             reservation_map = {}

# #             for order_item_id, required_quantity in required_by_order_item.items():
# #                 reservations = list(
# #                     StockReservation.objects
# #                     .select_for_update()
# #                     .filter(
# #                         sales_order_item_id=order_item_id,
# #                         status__in=["ACTIVE", "PARTIAL"],
# #                     )
# #                     .select_related("warehouse_stock")
# #                     .order_by("id")
# #                 )

# #                 reserved_remaining = sum(
# #                     (
# #                         reservation.remaining_quantity
# #                         for reservation in reservations
# #                     ),
# #                     ZERO,
# #                 )

# #                 if reserved_remaining < required_quantity:
# #                     raise ValidationError(
# #                         "Insufficient reserved quantity for one or more "
# #                         "Delivery Challan items."
# #                     )

# #                 reservation_map[order_item_id] = reservations

# #                 order_item = SalesOrderItem.objects.get(
# #                     pk=order_item_id
# #                 )

# #                 other_dispatched_quantity = sum(
# #                     (
# #                         row.quantity
# #                         for row in DeliveryChallanItem.objects.filter(
# #                             sales_order_item_id=order_item_id,
# #                             delivery_challan__status="DISPATCHED",
# #                         ).exclude(
# #                             delivery_challan=challan
# #                         )
# #                     ),
# #                     ZERO,
# #                 )

# #                 if (
# #                     other_dispatched_quantity + required_quantity
# #                     > order_item.quantity
# #                 ):
# #                     raise ValidationError(
# #                         f"Dispatch quantity exceeds the pending order quantity "
# #                         f"for {order_item.product}."
# #                     )

# #             challan.status = "DISPATCHED"
# #             challan.dispatched_by = request.user
# #             challan.dispatched_at = timezone.now()

# #             challan.save(
# #                 update_fields=[
# #                     "status",
# #                     "dispatched_by",
# #                     "dispatched_at",
# #                     "updated_at",
# #                 ]
# #             )

# #             for order_item_id, required_quantity in required_by_order_item.items():
# #                 remaining_to_consume = required_quantity

# #                 for reservation in reservation_map[order_item_id]:
# #                     if remaining_to_consume <= ZERO:
# #                         break

# #                     available_reserved = reservation.remaining_quantity

# #                     if available_reserved <= ZERO:
# #                         continue

# #                     consume = min(
# #                         available_reserved,
# #                         remaining_to_consume,
# #                     )

# #                     stock = reservation.warehouse_stock

# #                     if stock.reserved_quantity < consume:
# #                         raise ValidationError(
# #                             f"Reserved stock is inconsistent for {stock.product}."
# #                         )

# #                     stock.reserved_quantity -= consume

# #                     stock.save(
# #                         update_fields=["reserved_quantity"]
# #                     )

# #                     reservation.dispatched_quantity += consume

# #                     if reservation.remaining_quantity <= ZERO:
# #                         reservation.status = "CONSUMED"
# #                     else:
# #                         reservation.status = "PARTIAL"

# #                     reservation.save(
# #                         update_fields=[
# #                             "dispatched_quantity",
# #                             "status",
# #                             "updated_at",
# #                         ]
# #                     )

# #                     _create_stock_issue(
# #                         stock=stock,
# #                         quantity=consume,
# #                         reference=challan.challan_number,
# #                         notes=(
# #                             f"Sales Order {order.order_number}; "
# #                             f"Delivery Challan {challan.challan_number}"
# #                         ),
# #                     )

# #                     remaining_to_consume -= consume

# #                 if remaining_to_consume > ZERO:
# #                     raise ValidationError(
# #                         "Could not consume the complete reserved quantity."
# #                     )

# #             _update_sales_order_status(order)

# #         messages.success(
# #             request,
# #             f"Delivery Challan {challan.challan_number} dispatched and stock ledger updated.",
# #         )

# #     except ValidationError as exc:
# #         messages.error(request, str(exc))

# #     return redirect(
# #         "sales_management:delivery_challan_detail",
# #         pk=pk,
# #     )


# # # ============================================================
# # # SALES INVOICE MANAGEMENT
# # # ============================================================

# # @login_required
# # def sales_invoice_list(request):
# #     _require_sales_access(request.user)

# #     invoices = SalesInvoice.objects.select_related(
# #         "customer",
# #         "sales_order",
# #         "delivery_challan",
# #     )

# #     search = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()

# #     if search:
# #         invoices = invoices.filter(
# #             Q(invoice_number__icontains=search)
# #             | Q(customer__company_name__icontains=search)
# #             | Q(sales_order__order_number__icontains=search)
# #         )

# #     if status:
# #         invoices = invoices.filter(status=status)

# #     invoices = invoices.order_by("-invoice_date", "-id")

# #     return render(
# #         request,
# #         "sales_management/sales_invoice_list.html",
# #         {
# #             "invoices": invoices,
# #             "search": search,
# #             "selected_status": status,
# #         },
# #     )


# # @login_required
# # def sales_invoice_create(request):
# #     _require_sales_access(request.user)

# #     selected_order = None

# #     if request.method == "POST":
# #         form = SalesInvoiceForm(request.POST)

# #         if form.is_valid():
# #             selected_order = form.cleaned_data.get("sales_order")

# #         formset = _get_invoice_item_formset(
# #             request,
# #             sales_order=selected_order,
# #         )

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     invoice = form.save(commit=False)

# #                     invoice.invoice_number = _generate_number("INV")
# #                     invoice.customer = invoice.sales_order.customer
# #                     invoice.status = "DRAFT"
# #                     invoice.created_by = request.user
# #                     invoice.save()

# #                     _save_formset_items(
# #                         formset,
# #                         invoice,
# #                         "sales_invoice",
# #                         product_field=True,
# #                     )

# #                     if not invoice.items.exists():
# #                         raise ValidationError(
# #                             "Please add at least one invoice item."
# #                         )

# #                     for invoice_item in invoice.items.select_related(
# #                         "sales_order_item"
# #                     ):
# #                         order_item = invoice_item.sales_order_item

# #                         already_invoiced = (
# #                             _get_order_item_invoiced_quantity(
# #                                 order_item,
# #                                 exclude_invoice=invoice,
# #                             )
# #                         )

# #                         if (
# #                             already_invoiced + invoice_item.quantity
# #                             > order_item.quantity
# #                         ):
# #                             raise ValidationError(
# #                                 f"Invoice quantity exceeds the remaining "
# #                                 f"quantity for {invoice_item.product}."
# #                             )

# #                 messages.success(
# #                     request,
# #                     f"Sales Invoice {invoice.invoice_number} created as Draft.",
# #                 )

# #                 return redirect(
# #                     "sales_management:sales_invoice_detail",
# #                     pk=invoice.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = SalesInvoiceForm()

# #         formset = _get_invoice_item_formset(request)

# #     return render(
# #         request,
# #         "sales_management/sales_invoice_form.html",
# #         {
# #             "form": form,
# #             "formset": formset,
# #             "page_title": "Create Sales Invoice",
# #             "selected_order": selected_order,
# #         },
# #     )


# # @login_required
# # def sales_invoice_detail(request, pk):
# #     _require_sales_access(request.user)

# #     invoice = get_object_or_404(
# #         SalesInvoice.objects.select_related(
# #             "customer",
# #             "sales_order",
# #             "delivery_challan",
# #         ),
# #         pk=pk,
# #     )

# #     items = invoice.items.select_related(
# #         "product",
# #         "sales_order_item",
# #     )

# #     return render(
# #         request,
# #         "sales_management/sales_invoice_detail.html",
# #         {
# #             "invoice": invoice,
# #             "sales_invoice": invoice,
# #             "items": items,
# #             "subtotal": invoice.subtotal,
# #             "total_tax": invoice.total_tax,
# #             "grand_total": invoice.grand_total,
# #             "balance_amount": invoice.balance_amount,
# #         },
# #     )


# # @login_required
# # def sales_invoice_issue(request, pk):
# #     _require_sales_admin(request.user)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:sales_invoice_detail",
# #             pk=pk,
# #         )

# #     try:
# #         with transaction.atomic():
# #             invoice = get_object_or_404(
# #                 SalesInvoice.objects.select_for_update(),
# #                 pk=pk,
# #             )

# #             if invoice.status != "DRAFT":
# #                 raise ValidationError(
# #                     "Only Draft Sales Invoices can be issued."
# #                 )

# #             if not invoice.items.exists():
# #                 raise ValidationError(
# #                     "Cannot issue an invoice without items."
# #                 )

# #             invoice.status = "ISSUED"
# #             invoice.issued_at = timezone.now()

# #             invoice.save(
# #                 update_fields=[
# #                     "status",
# #                     "issued_at",
# #                     "updated_at",
# #                 ]
# #             )

# #             invoice.update_payment_status()

# #         messages.success(
# #             request,
# #             f"Sales Invoice {invoice.invoice_number} issued successfully.",
# #         )

# #     except ValidationError as exc:
# #         messages.error(request, str(exc))

# #     return redirect(
# #         "sales_management:sales_invoice_detail",
# #         pk=pk,
# #     )


# # @login_required
# # def sales_invoice_payment(request, pk):
# #     _require_sales_access(request.user)

# #     invoice = get_object_or_404(
# #         SalesInvoice.objects.select_related("customer"),
# #         pk=pk,
# #     )

# #     if invoice.status in ["DRAFT", "CANCELLED"]:
# #         messages.error(
# #             request,
# #             "Payment cannot be recorded for a Draft or Cancelled invoice.",
# #         )

# #         return redirect(
# #             "sales_management:sales_invoice_detail",
# #             pk=invoice.pk,
# #         )

# #     if request.method == "POST":
# #         form = SalesPaymentForm(
# #             request.POST,
# #             instance=invoice,
# #         )

# #         if form.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     invoice = form.save(commit=False)

# #                     invoice.update_payment_status()

# #                 messages.success(
# #                     request,
# #                     "Invoice payment details updated successfully.",
# #                 )

# #                 return redirect(
# #                     "sales_management:sales_invoice_detail",
# #                     pk=invoice.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = SalesPaymentForm(instance=invoice)

# #     return render(
# #         request,
# #         "sales_management/sales_payment_form.html",
# #         {
# #             "form": form,
# #             "invoice": invoice,
# #             "page_title": "Record Invoice Payment",
# #         },
# #     )


# # @login_required
# # def sales_invoice_cancel(request, pk):
# #     _require_sales_admin(request.user)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:sales_invoice_detail",
# #             pk=pk,
# #         )

# #     invoice = get_object_or_404(SalesInvoice, pk=pk)

# #     if invoice.status == "CANCELLED":
# #         messages.info(
# #             request,
# #             "This invoice is already cancelled.",
# #         )

# #     elif invoice.amount_received > MONEY_ZERO:
# #         messages.error(
# #             request,
# #             "An invoice with received payments cannot be cancelled.",
# #         )

# #     else:
# #         invoice.status = "CANCELLED"

# #         invoice.save(
# #             update_fields=["status", "updated_at"]
# #         )

# #         messages.success(
# #             request,
# #             f"Sales Invoice {invoice.invoice_number} cancelled.",
# #         )

# #     return redirect(
# #         "sales_management:sales_invoice_detail",
# #         pk=pk,
# #     )


# # # ============================================================
# # # DELIVERY ORDER MANAGEMENT
# # # ============================================================

# # @login_required
# # def do_list(request):
# #     _require_sales_access(request.user)

# #     orders = DeliveryOrder.objects.select_related("customer")

# #     # Restrict non-head-office users to their own warehouse
# #     profile = getattr(request.user, "profile", None)
# #     is_warehouse_user = bool(profile and not profile.is_head_office)

# #     if is_warehouse_user:
# #         orders = orders.filter(warehouse=profile.location)

# #     search = request.GET.get("q", "").strip()
# #     status = request.GET.get("status", "").strip()
# #     warehouse = request.GET.get("warehouse", "").strip()
# #     billing = request.GET.get("billing", "").strip()

# #     if search:
# #         orders = orders.filter(
# #             Q(do_number__icontains=search)
# #             | Q(customer__company_name__icontains=search)
# #             | Q(customer_reference__icontains=search)
# #             | Q(billing_invoice_number__icontains=search)
# #         )

# #     if status:
# #         orders = orders.filter(status=status)

# #     if warehouse:
# #         orders = orders.filter(warehouse=warehouse)

# #     if billing:
# #         orders = orders.filter(billing_option=billing)

# #     orders = orders.order_by("-do_date", "-created_at")

# #     return render(
# #         request,
# #         "sales_management/do_list.html",
# #         {
# #             "orders": orders,
# #             "delivery_orders": orders,
# #             "search": search,
# #             "selected_status": status,
# #             "selected_warehouse": warehouse,
# #             "selected_billing": billing,
# #             "is_warehouse_user": is_warehouse_user,
# #         },
# #     )


# # @login_required
# # def do_create(request):
# #     _require_sales_admin(request.user)

# #     if request.method == "POST":
# #         form = DeliveryOrderHeadOfficeForm(
# #             request.POST,
# #             user=request.user,
# #         )

# #         formset = DeliveryOrderItemFormSet(
# #             request.POST,
# #             prefix="items",
# #         )

# #         if form.is_valid() and formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     order = form.save(commit=False)

# #                     order.do_number = _generate_number("DO")
# #                     order.status = "ASSIGNED"
# #                     order.created_by = request.user

# #                     if order.billing_option == "BILL":
# #                         order.billing_updated_by = request.user
# #                         order.billing_updated_at = timezone.now()

# #                     order.save()

# #                     _save_formset_items(
# #                         formset,
# #                         order,
# #                         "delivery_order",
# #                     )

# #                     if not order.items.exists():
# #                         raise ValidationError(
# #                             "Please add at least one product to the Delivery Order."
# #                         )

# #                     DeliveryOrderActivity.objects.create(
# #                         delivery_order=order,
# #                         action="CREATED",
# #                         description=(
# #                             f"Delivery Order {order.do_number} created "
# #                             f"and assigned to {order.warehouse}."
# #                         ),
# #                         performed_by=request.user,
# #                     )

# #                 messages.success(
# #                     request,
# #                     f"Delivery Order {order.do_number} created and assigned to {order.warehouse}.",
# #                 )

# #                 return redirect(
# #                     "sales_management:do_detail",
# #                     pk=order.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = DeliveryOrderHeadOfficeForm(
# #             user=request.user,
# #         )

# #         formset = DeliveryOrderItemFormSet(
# #             prefix="items",
# #         )

# #     return render(
# #         request,
# #         "sales_management/do_form.html",
# #         {
# #             "form": form,
# #             "formset": formset,
# #             "page_title": "Create Delivery Order",
# #         },
# #     )


# # @login_required
# # def do_detail(request, pk):
# #     _require_sales_access(request.user)

# #     order = get_object_or_404(
# #         DeliveryOrder.objects.select_related(
# #             "customer",
# #             "created_by",
# #             "updated_by",
# #             "dispatched_by",
# #             "billing_updated_by",
# #             "dispatch_details_updated_by",
# #             "document_checklist_updated_by",
# #         ),
# #         pk=pk,
# #     )

# #     items = order.items.select_related("product").all()

# #     activities = (
# #         order.activities
# #         .select_related("performed_by")
# #         .all()
# #     )

# #     documents = (
# #         order.documents
# #         .select_related("uploaded_by")
# #         .all()
# #     )

# #     profile = getattr(request.user, "profile", None)
# #     is_warehouse_user = bool(profile and not profile.is_head_office)

# #     # Warehouse users can only see their own warehouse's DOs
# #     if is_warehouse_user and order.warehouse != profile.location:
# #         raise PermissionDenied(
# #             "You cannot view this warehouse's Delivery Order."
# #         )

# #     return render(
# #         request,
# #         "sales_management/do_detail.html",
# #         {
# #             "order": order,
# #             "delivery_order": order,
# #             "items": items,
# #             "activities": activities,
# #             "documents": documents,
# #             "subtotal": order.subtotal,
# #             "total_tax": order.total_tax,
# #             "grand_total": order.grand_total,
# #             "total_quantity": order.total_quantity,
# #             "billing_form": DeliveryOrderBillingForm(instance=order),
# #             "is_warehouse_user": is_warehouse_user,
# #         },
# #     )


# # @login_required
# # def do_billing_update(request, pk):
# #     """
# #     Head Office updates one billing option for the complete DO.
# #     """

# #     _require_sales_admin(request.user)

# #     order = get_object_or_404(DeliveryOrder, pk=pk)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:do_detail",
# #             pk=order.pk,
# #         )

# #     form = DeliveryOrderBillingForm(
# #         request.POST,
# #         instance=order,
# #     )

# #     if form.is_valid():
# #         try:
# #             with transaction.atomic():
# #                 order = get_object_or_404(
# #                     DeliveryOrder.objects.select_for_update(),
# #                     pk=pk,
# #                 )

# #                 form = DeliveryOrderBillingForm(
# #                     request.POST,
# #                     instance=order,
# #                 )

# #                 if not form.is_valid():
# #                     raise ValidationError(
# #                         "Please check the billing details."
# #                     )

# #                 order = form.save(commit=False)
# #                 order.billing_updated_by = request.user
# #                 order.billing_updated_at = timezone.now()

# #                 order.save(
# #                     update_fields=[
# #                         "billing_option",
# #                         "billing_invoice_number",
# #                         "billing_invoice_date",
# #                         "billing_updated_by",
# #                         "billing_updated_at",
# #                         "updated_at",
# #                     ]
# #                 )

# #                 DeliveryOrderActivity.objects.create(
# #                     delivery_order=order,
# #                     action="BILLING_UPDATED",
# #                     description=(
# #                         f"Billing updated to {order.billing_option} "
# #                         f"(Invoice: {order.billing_invoice_number or 'N/A'})."
# #                     ),
# #                     performed_by=request.user,
# #                 )

# #             messages.success(
# #                 request,
# #                 f"Billing status for {order.do_number} updated successfully.",
# #             )

# #         except ValidationError as exc:
# #             messages.error(request, str(exc))

# #     else:
# #         for field, errors in form.errors.items():
# #             for error in errors:
# #                 messages.error(request, f"{field}: {error}")

# #     return redirect(
# #         "sales_management:do_detail",
# #         pk=pk,
# #     )


# # @login_required
# # def do_dispatch(request, pk):
# #     """
# #     Warehouse dispatch screen.

# #     Two actions:
# #       - action=save_draft : save details, keep status = ASSIGNED
# #       - action=dispatch   : save details AND set status = DISPATCHED

# #     Both stamp dispatch_details_updated_by / _at automatically.
# #     Dispatch also stamps dispatched_by / _at.
# #     """

# #     _require_sales_access(request.user)

# #     order = get_object_or_404(
# #         DeliveryOrder.objects.select_related("customer"),
# #         pk=pk,
# #     )

# #     if order.status == "CANCELLED":
# #         messages.error(
# #             request,
# #             "A cancelled Delivery Order cannot be dispatched.",
# #         )

# #         return redirect(
# #             "sales_management:do_detail",
# #             pk=order.pk,
# #         )

# #     if order.status == "DISPATCHED":
# #         messages.info(
# #             request,
# #             "This Delivery Order is already dispatched.",
# #         )

# #         return redirect(
# #             "sales_management:do_detail",
# #             pk=order.pk,
# #         )

# #     # Only users of the assigned warehouse (or head office) can act
# #     profile = getattr(request.user, "profile", None)
# #     if profile and not profile.is_head_office:
# #         if not profile.can_access_warehouse(order.warehouse):
# #             raise PermissionDenied(
# #                 "You cannot dispatch this warehouse's Delivery Order."
# #             )

# #     if request.method == "POST":
# #         action = request.POST.get("action", "save_draft")

# #         form = DeliveryOrderDispatchForm(
# #             request.POST,
# #             instance=order,
# #         )

# #         if form.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     order = form.save(commit=False)

# #                     # Always stamp the dispatch-details update
# #                     order.dispatch_details_updated_by = request.user
# #                     order.dispatch_details_updated_at = timezone.now()
# #                     order.updated_by = request.user

# #                     if action == "dispatch":
# #                         if not order.vehicle_number:
# #                             raise ValidationError(
# #                                 "Vehicle number is required before dispatch."
# #                             )
# #                         if not order.transporter_name:
# #                             raise ValidationError(
# #                                 "Transporter name is required before dispatch."
# #                             )
# #                         if not order.challan_number:
# #                             raise ValidationError(
# #                                 "Delivery challan number is required before dispatch."
# #                             )

# #                         order.status = "DISPATCHED"
# #                         order.dispatched_by = request.user
# #                         order.dispatched_at = timezone.now()

# #                     order.save()

# #                     DeliveryOrderActivity.objects.create(
# #                         delivery_order=order,
# #                         action=(
# #                             "DISPATCHED"
# #                             if action == "dispatch"
# #                             else "DISPATCH_DETAILS_UPDATED"
# #                         ),
# #                         description=(
# #                             "Dispatch details saved."
# #                             if action == "save_draft"
# #                             else (
# #                                 f"Dispatched by {request.user.get_username()} "
# #                                 f"(Vehicle: {order.vehicle_number})."
# #                             )
# #                         ),
# #                         performed_by=request.user,
# #                     )

# #                 if action == "dispatch":
# #                     messages.success(
# #                         request,
# #                         f"Delivery Order {order.do_number} dispatched successfully.",
# #                     )

# #                     return redirect(
# #                         "sales_management:do_detail",
# #                         pk=order.pk,
# #                     )

# #                 messages.success(
# #                     request,
# #                     "Dispatch details saved. You can confirm dispatch when ready.",
# #                 )

# #                 return redirect(
# #                     "sales_management:delivery_order_dispatch",
# #                     pk=order.pk,
# #                 )

# #             except ValidationError as exc:
# #                 form.add_error(None, exc)

# #     else:
# #         form = DeliveryOrderDispatchForm(instance=order)

# #     return render(
# #         request,
# #         "sales_management/do_dispatch_form.html",
# #         {
# #             "form": form,
# #             "order": order,
# #             "delivery_order": order,
# #             "page_title": "Warehouse Dispatch",
# #         },
# #     )


# # @login_required
# # def do_cancel(request, pk):
# #     _require_sales_admin(request.user)

# #     if request.method != "POST":
# #         return redirect(
# #             "sales_management:do_detail",
# #             pk=pk,
# #         )

# #     try:
# #         with transaction.atomic():
# #             order = get_object_or_404(
# #                 DeliveryOrder.objects.select_for_update(),
# #                 pk=pk,
# #             )

# #             if order.status == "DISPATCHED":
# #                 raise ValidationError(
# #                     "A dispatched Delivery Order cannot be cancelled."
# #                 )

# #             if order.status == "CANCELLED":
# #                 raise ValidationError(
# #                     "This Delivery Order is already cancelled."
# #                 )

# #             order.status = "CANCELLED"
# #             order.updated_by = request.user

# #             order.save(
# #                 update_fields=[
# #                     "status",
# #                     "updated_by",
# #                     "updated_at",
# #                 ]
# #             )

# #             DeliveryOrderActivity.objects.create(
# #                 delivery_order=order,
# #                 action="CANCELLED",
# #                 description="Delivery Order cancelled.",
# #                 performed_by=request.user,
# #             )

# #         messages.success(
# #             request,
# #             f"Delivery Order {order.do_number} cancelled.",
# #         )

# #     except ValidationError as exc:
# #         messages.error(request, str(exc))

# #     return redirect(
# #         "sales_management:do_detail",
# #         pk=pk,
# #     )


















# import logging
# from collections import defaultdict
# from decimal import Decimal
# from uuid import uuid4

# from django.contrib import messages
# from django.contrib.auth.decorators import login_required
# from django.core.exceptions import PermissionDenied, ValidationError
# from django.db import transaction
# from django.db.models import Q
# from django.shortcuts import get_object_or_404, redirect, render
# from django.utils import timezone

# from products.models import Product, WarehouseStock, StockMovement

# from .models import (
#     Customer, SalesOrder, SalesOrderItem, StockReservation,
#     DeliveryChallan, DeliveryChallanItem, SalesInvoice, SalesInvoiceItem,
#     DeliveryOrder, DeliveryOrderItem, DeliveryOrderActivity,
#     DeliveryOrderDispatchBatch,
# )

# from .forms import (
#     CustomerForm, SalesOrderForm, SalesOrderItemFormSet,
#     DeliveryChallanForm, DeliveryChallanItemFormSet,
#     SalesInvoiceForm, SalesInvoiceItemFormSet, SalesPaymentForm,
#     DeliveryOrderHeadOfficeForm, DeliveryOrderBillingForm,
#     DeliveryOrderItemFormSet, DeliveryOrderDispatchForm,
#     DeliveryOrderDispatchBatchFormSet,
#     DeliveryOrderDocumentChecklistForm, DeliveryOrderDocumentForm,
# )

# logger = logging.getLogger(__name__)

# ZERO = Decimal("0.000")
# MONEY_ZERO = Decimal("0.00")


# # ============================================================
# # ROLES
# # ============================================================

# ADMIN_ROLES = {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "SALES_MANAGER"}
# SALES_ROLES = ADMIN_ROLES | {
#     "SALES_EXECUTIVE", "SALES_PERSON", "PURCHASE_MANAGER",
#     "WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR",
# }


# def _user_role(user):
#     if user.is_superuser:
#         return "SYSTEM_ADMIN"
#     profile = getattr(user, "profile", None)
#     if not profile:
#         return ""
#     return str(getattr(profile, "role", "") or "").upper()


# def _require_sales_access(user):
#     role = _user_role(user)
#     if role and role not in SALES_ROLES:
#         raise PermissionDenied("You do not have permission to access Sales Management.")


# def _require_sales_admin(user):
#     role = _user_role(user)
#     if role and role not in ADMIN_ROLES:
#         raise PermissionDenied("You do not have permission to perform this action.")


# def _generate_number(prefix):
#     return f"{prefix}-{timezone.localdate():%Y%m%d}-{uuid4().hex[:8].upper()}"


# def _generate_customer_code():
#     codes = Customer.objects.filter(
#         customer_code__startswith="AVG-CUS-"
#     ).values_list("customer_code", flat=True)
#     highest_number = 0
#     for code in codes:
#         try:
#             highest_number = max(highest_number, int(code.split("-")[-1]))
#         except (ValueError, IndexError):
#             continue
#     return f"AVG-CUS-{highest_number + 1:05d}"


# def _save_formset_items(formset, parent, parent_field, product_field=False):
#     objects = formset.save(commit=False)
#     for deleted_object in formset.deleted_objects:
#         deleted_object.delete()

#     for obj in objects:
#         setattr(obj, parent_field, parent)
#         if product_field and hasattr(obj, "sales_order_item"):
#             order_item = obj.sales_order_item
#             obj.product = order_item.product
#             if not obj.uom:
#                 obj.uom = order_item.uom or "KG"
#         if hasattr(obj, "description") and not obj.description:
#             product = getattr(obj, "product", None)
#             if product:
#                 obj.description = getattr(product, "name", "") or str(product)
#         if hasattr(obj, "uom") and not obj.uom:
#             product = getattr(obj, "product", None)
#             obj.uom = getattr(product, "base_uom", "KG") or "KG"
#         obj.save()
#     formset.save_m2m()


# def _get_challan_item_formset(request, sales_order=None, instance=None):
#     kwargs = {"instance": instance, "prefix": "items", "form_kwargs": {"sales_order": sales_order}}
#     if request.method == "POST":
#         return DeliveryChallanItemFormSet(request.POST, **kwargs)
#     return DeliveryChallanItemFormSet(**kwargs)


# def _get_invoice_item_formset(request, sales_order=None, instance=None):
#     kwargs = {"instance": instance, "prefix": "items", "form_kwargs": {"sales_order": sales_order}}
#     if request.method == "POST":
#         return SalesInvoiceItemFormSet(request.POST, **kwargs)
#     return SalesInvoiceItemFormSet(**kwargs)


# def _update_sales_order_status(order):
#     items = order.items.all()
#     if not items.exists():
#         return
#     total_quantity = ZERO
#     delivered_quantity = ZERO
#     for item in items:
#         total_quantity += item.quantity
#         delivered_quantity += item.delivered_quantity
#     if delivered_quantity <= ZERO:
#         return
#     order.status = "DELIVERED" if delivered_quantity >= total_quantity else "PARTIAL"
#     order.save(update_fields=["status", "updated_at"])


# def _get_order_item_invoiced_quantity(order_item, exclude_invoice=None):
#     invoices = SalesInvoiceItem.objects.filter(
#         sales_order_item=order_item,
#         sales_invoice__status__in=["ISSUED", "PARTIAL", "PAID"],
#     )
#     if exclude_invoice:
#         invoices = invoices.exclude(sales_invoice=exclude_invoice)
#     return sum((item.quantity for item in invoices), ZERO)


# def _create_stock_issue(stock, quantity, reference, notes):
#     if quantity <= ZERO:
#         return
#     StockMovement.objects.create(
#         warehouse_stock=stock,
#         movement_type="SALES_ISSUE",
#         quantity=quantity,
#         reference=reference,
#         notes=notes,
#     )


# # ============================================================
# # DASHBOARD
# # ============================================================

# @login_required
# def dashboard(request):
#     _require_sales_access(request.user)
#     return render(request, "sales_management/dashboard.html", {
#         "active_customers": Customer.objects.filter(status="ACTIVE").count(),
#         "total_customers": Customer.objects.count(),
#         "total_orders": SalesOrder.objects.exclude(status="CANCELLED").count(),
#         "pending_orders": SalesOrder.objects.filter(status__in=["DRAFT", "PENDING"]).count(),
#         "total_dos": DeliveryOrder.objects.exclude(status="CANCELLED").count(),
#         "total_delivery_orders": DeliveryOrder.objects.exclude(status="CANCELLED").count(),
#         "assigned_dos": DeliveryOrder.objects.filter(status="ASSIGNED").count(),
#         "dispatched_dos": DeliveryOrder.objects.filter(status="DISPATCHED").count(),
#         "total_invoices": SalesInvoice.objects.exclude(status="CANCELLED").count(),
#         "recent_orders": SalesOrder.objects.select_related("customer").order_by("-created_at")[:10],
#         "recent_dos": DeliveryOrder.objects.select_related("customer").order_by("-created_at")[:10],
#     })


# # ============================================================
# # CUSTOMERS
# # ============================================================

# @login_required
# def customer_list(request):
#     _require_sales_access(request.user)
#     customers = Customer.objects.all()
#     search = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()
#     if search:
#         customers = customers.filter(
#             Q(customer_code__icontains=search) | Q(company_name__icontains=search)
#             | Q(contact_person__icontains=search) | Q(mobile__icontains=search)
#             | Q(gstin__icontains=search)
#         )
#     if status:
#         customers = customers.filter(status=status)
#     return render(request, "sales_management/customer_list.html", {
#         "customers": customers.order_by("company_name"),
#         "search": search, "selected_status": status,
#     })


# @login_required
# def customer_create(request):
#     _require_sales_access(request.user)
#     if request.method == "POST":
#         form = CustomerForm(request.POST)
#         if form.is_valid():
#             try:
#                 with transaction.atomic():
#                     customer = form.save(commit=False)
#                     if not customer.customer_code:
#                         customer.customer_code = _generate_customer_code()
#                     customer.save()
#                 messages.success(request, f"Customer {customer.company_name} created.")
#                 return redirect("sales_management:customer_list")
#             except Exception:
#                 logger.exception("Customer creation failed.")
#                 form.add_error(None, "Customer could not be created.")
#     else:
#         form = CustomerForm()
#     return render(request, "sales_management/customer_form.html", {"form": form, "page_title": "Add Customer"})


# @login_required
# def customer_edit(request, pk):
#     _require_sales_access(request.user)
#     customer = get_object_or_404(Customer, pk=pk)
#     if request.method == "POST":
#         form = CustomerForm(request.POST, instance=customer)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Customer updated.")
#             return redirect("sales_management:customer_detail", pk=customer.pk)
#     else:
#         form = CustomerForm(instance=customer)
#     return render(request, "sales_management/customer_form.html", {
#         "form": form, "customer": customer, "page_title": "Edit Customer",
#     })


# @login_required
# def customer_detail(request, pk):
#     _require_sales_access(request.user)
#     customer = get_object_or_404(Customer, pk=pk)
#     return render(request, "sales_management/customer_detail.html", {
#         "customer": customer,
#         "delivery_orders": customer.delivery_orders.order_by("-do_date")[:20],
#         "sales_orders": customer.sales_orders.order_by("-order_date")[:20],
#         "invoices": customer.sales_invoices.order_by("-invoice_date")[:20],
#     })


# # ============================================================
# # SALES ORDERS
# # ============================================================

# @login_required
# def sales_order_list(request):
#     _require_sales_access(request.user)
#     orders = SalesOrder.objects.select_related("customer")
#     search = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()
#     warehouse = request.GET.get("warehouse", "").strip()
#     if search:
#         orders = orders.filter(
#             Q(order_number__icontains=search) | Q(customer__company_name__icontains=search)
#             | Q(customer_reference__icontains=search)
#         )
#     if status:
#         orders = orders.filter(status=status)
#     if warehouse:
#         orders = orders.filter(warehouse=warehouse)
#     orders = orders.order_by("-order_date", "-id")
#     return render(request, "sales_management/sales_order_list.html", {
#         "orders": orders, "sales_orders": orders,
#         "search": search, "selected_status": status, "selected_warehouse": warehouse,
#     })


# @login_required
# def sales_order_create(request):
#     _require_sales_access(request.user)
#     if request.method == "POST":
#         form = SalesOrderForm(request.POST)
#         formset = SalesOrderItemFormSet(request.POST, prefix="items")
#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     order = form.save(commit=False)
#                     order.order_number = _generate_number("SO")
#                     order.status = "DRAFT"
#                     order.created_by = request.user
#                     order.save()
#                     _save_formset_items(formset, order, "sales_order")
#                     if not order.items.exists():
#                         raise ValidationError("Please add at least one product.")
#                 messages.success(request, f"Sales Order {order.order_number} created.")
#                 return redirect("sales_management:sales_order_detail", pk=order.pk)
#             except ValidationError as exc:
#                 form.add_error(None, exc)
#     else:
#         form = SalesOrderForm()
#         formset = SalesOrderItemFormSet(prefix="items")
#     return render(request, "sales_management/sales_order_form.html", {
#         "form": form, "formset": formset, "page_title": "Create Sales Order",
#     })


# @login_required
# def sales_order_detail(request, pk):
#     _require_sales_access(request.user)
#     order = get_object_or_404(SalesOrder.objects.select_related("customer"), pk=pk)
#     items = order.items.select_related("product").all()
#     reservations = StockReservation.objects.filter(
#         sales_order_item__sales_order=order
#     ).select_related("warehouse_stock", "sales_order_item")
#     delivery_challans = order.delivery_challans.prefetch_related("items").order_by("-challan_date")
#     invoices = order.invoices.order_by("-invoice_date")
#     return render(request, "sales_management/sales_order_detail.html", {
#         "order": order, "sales_order": order, "items": items,
#         "reservations": reservations, "delivery_challans": delivery_challans,
#         "challans": delivery_challans, "invoices": invoices,
#         "subtotal": order.subtotal, "total_tax": order.total_tax,
#         "grand_total": order.grand_total, "total_quantity": order.total_quantity,
#         "delivered_quantity": order.delivered_quantity, "pending_quantity": order.pending_quantity,
#     })


# @login_required
# def sales_order_edit(request, pk):
#     _require_sales_access(request.user)
#     order = get_object_or_404(SalesOrder, pk=pk)
#     if order.status not in ["DRAFT", "PENDING"]:
#         messages.error(request, "Only Draft or Pending Sales Orders can be edited.")
#         return redirect("sales_management:sales_order_detail", pk=order.pk)

#     if request.method == "POST":
#         form = SalesOrderForm(request.POST, instance=order)
#         formset = SalesOrderItemFormSet(request.POST, instance=order, prefix="items")
#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     form.save()
#                     _save_formset_items(formset, order, "sales_order")
#                     if not order.items.exists():
#                         raise ValidationError("A Sales Order must contain at least one item.")
#                 messages.success(request, "Sales Order updated.")
#                 return redirect("sales_management:sales_order_detail", pk=order.pk)
#             except ValidationError as exc:
#                 form.add_error(None, exc)
#     else:
#         form = SalesOrderForm(instance=order)
#         formset = SalesOrderItemFormSet(instance=order, prefix="items")
#     return render(request, "sales_management/sales_order_form.html", {
#         "form": form, "formset": formset, "order": order,
#         "sales_order": order, "page_title": "Edit Sales Order",
#     })


# @login_required
# def sales_order_approve(request, pk):
#     _require_sales_admin(request.user)
#     if request.method != "POST":
#         return redirect("sales_management:sales_order_detail", pk=pk)
#     try:
#         with transaction.atomic():
#             order = get_object_or_404(SalesOrder.objects.select_for_update(), pk=pk)
#             if order.status not in ["DRAFT", "PENDING"]:
#                 raise ValidationError("Only Draft or Pending Sales Orders can be approved.")
#             items = list(order.items.select_related("product"))
#             if not items:
#                 raise ValidationError("Cannot approve an order without products.")
#             required_by_product = defaultdict(lambda: ZERO)
#             for item in items:
#                 required_by_product[item.product_id] += item.quantity
#             stocks_by_product = {}
#             for product_id, required_quantity in required_by_product.items():
#                 stock = WarehouseStock.objects.select_for_update().filter(
#                     product_id=product_id, warehouse=order.warehouse
#                 ).first()
#                 if not stock:
#                     product = Product.objects.filter(pk=product_id).first()
#                     raise ValidationError(
#                         f"No stock record exists for {product or product_id} in {order.warehouse}."
#                     )
#                 if stock.available_to_sell < required_quantity:
#                     raise ValidationError(
#                         f"Insufficient stock for {stock.product}. "
#                         f"Required: {required_quantity}; Available: {stock.available_to_sell}."
#                     )
#                 stocks_by_product[product_id] = stock
#             for item in items:
#                 stock = stocks_by_product[item.product_id]
#                 stock.reserved_quantity += item.quantity
#                 stock.save(update_fields=["reserved_quantity"])
#                 StockReservation.objects.create(
#                     sales_order_item=item, warehouse_stock=stock,
#                     reserved_quantity=item.quantity,
#                     dispatched_quantity=ZERO, status="ACTIVE",
#                 )
#             order.status = "APPROVED"
#             order.approved_by = request.user
#             order.approved_at = timezone.now()
#             order.save(update_fields=["status", "approved_by", "approved_at", "updated_at"])
#         messages.success(request, f"Sales Order {order.order_number} approved and stock reserved.")
#     except ValidationError as exc:
#         messages.error(request, str(exc))
#     return redirect("sales_management:sales_order_detail", pk=pk)


# @login_required
# def sales_order_cancel(request, pk):
#     _require_sales_admin(request.user)
#     if request.method != "POST":
#         return redirect("sales_management:sales_order_detail", pk=pk)
#     try:
#         with transaction.atomic():
#             order = get_object_or_404(SalesOrder.objects.select_for_update(), pk=pk)
#             if order.status in ["DELIVERED", "CANCELLED"]:
#                 raise ValidationError("This Sales Order cannot be cancelled.")
#             reservations = StockReservation.objects.select_for_update().filter(
#                 sales_order_item__sales_order=order,
#                 status__in=["ACTIVE", "PARTIAL"],
#             ).select_related("warehouse_stock")
#             for reservation in reservations:
#                 remaining = reservation.remaining_quantity
#                 if remaining > ZERO:
#                     stock = reservation.warehouse_stock
#                     stock.reserved_quantity = max(stock.reserved_quantity - remaining, ZERO)
#                     stock.save(update_fields=["reserved_quantity"])
#                 reservation.status = "RELEASED"
#                 reservation.save(update_fields=["status", "updated_at"])
#             order.status = "CANCELLED"
#             order.save(update_fields=["status", "updated_at"])
#         messages.success(request, f"Sales Order {order.order_number} cancelled.")
#     except ValidationError as exc:
#         messages.error(request, str(exc))
#     return redirect("sales_management:sales_order_detail", pk=pk)


# # ============================================================
# # DELIVERY CHALLANS
# # ============================================================

# @login_required
# def delivery_challan_list(request):
#     _require_sales_access(request.user)
#     challans = DeliveryChallan.objects.select_related("customer", "sales_order")
#     search = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()
#     if search:
#         challans = challans.filter(
#             Q(challan_number__icontains=search) | Q(customer__company_name__icontains=search)
#             | Q(sales_order__order_number__icontains=search)
#         )
#     if status:
#         challans = challans.filter(status=status)
#     challans = challans.order_by("-challan_date", "-id")
#     return render(request, "sales_management/delivery_challan_list.html", {
#         "challans": challans, "delivery_challans": challans,
#         "search": search, "selected_status": status,
#     })


# @login_required
# def delivery_challan_create(request):
#     _require_sales_access(request.user)
#     selected_order = None
#     if request.method == "POST":
#         form = DeliveryChallanForm(request.POST)
#         if form.is_valid():
#             selected_order = form.cleaned_data.get("sales_order")
#         formset = _get_challan_item_formset(request, sales_order=selected_order)
#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     challan = form.save(commit=False)
#                     challan.challan_number = _generate_number("DC")
#                     challan.customer = challan.sales_order.customer
#                     challan.warehouse = challan.sales_order.warehouse
#                     challan.status = "DRAFT"
#                     challan.created_by = request.user
#                     challan.save()
#                     _save_formset_items(formset, challan, "delivery_challan", product_field=True)
#                     if not challan.items.exists():
#                         raise ValidationError("Please add at least one delivery item.")
#                 messages.success(request, f"Delivery Challan {challan.challan_number} created.")
#                 return redirect("sales_management:delivery_challan_detail", pk=challan.pk)
#             except ValidationError as exc:
#                 form.add_error(None, exc)
#     else:
#         form = DeliveryChallanForm()
#         formset = _get_challan_item_formset(request)
#     return render(request, "sales_management/delivery_challan_form.html", {
#         "form": form, "formset": formset,
#         "page_title": "Create Delivery Challan", "selected_order": selected_order,
#     })


# @login_required
# def delivery_challan_detail(request, pk):
#     _require_sales_access(request.user)
#     challan = get_object_or_404(
#         DeliveryChallan.objects.select_related("customer", "sales_order"), pk=pk
#     )
#     return render(request, "sales_management/delivery_challan_detail.html", {
#         "challan": challan, "delivery_challan": challan,
#         "items": challan.items.select_related("product", "sales_order_item"),
#         "total_quantity": challan.total_quantity,
#     })


# @login_required
# def delivery_challan_dispatch(request, pk):
#     _require_sales_access(request.user)
#     if request.method != "POST":
#         return redirect("sales_management:delivery_challan_detail", pk=pk)
#     try:
#         with transaction.atomic():
#             challan = get_object_or_404(DeliveryChallan.objects.select_for_update(), pk=pk)
#             if challan.status != "DRAFT":
#                 raise ValidationError("Only Draft Delivery Challans can be dispatched.")
#             order = SalesOrder.objects.select_for_update().get(pk=challan.sales_order_id)
#             if order.status not in ["APPROVED", "PARTIAL"]:
#                 raise ValidationError("The linked Sales Order is not approved for dispatch.")
#             items = list(challan.items.select_related("sales_order_item", "product"))
#             if not items:
#                 raise ValidationError("This Delivery Challan has no items.")
#             required_by_order_item = defaultdict(lambda: ZERO)
#             for item in items:
#                 required_by_order_item[item.sales_order_item_id] += item.quantity
#             reservation_map = {}
#             for order_item_id, required_quantity in required_by_order_item.items():
#                 reservations = list(
#                     StockReservation.objects.select_for_update().filter(
#                         sales_order_item_id=order_item_id,
#                         status__in=["ACTIVE", "PARTIAL"],
#                     ).select_related("warehouse_stock").order_by("id")
#                 )
#                 reserved_remaining = sum((r.remaining_quantity for r in reservations), ZERO)
#                 if reserved_remaining < required_quantity:
#                     raise ValidationError("Insufficient reserved quantity.")
#                 reservation_map[order_item_id] = reservations
#                 order_item = SalesOrderItem.objects.get(pk=order_item_id)
#                 other_dispatched = sum((
#                     row.quantity for row in DeliveryChallanItem.objects.filter(
#                         sales_order_item_id=order_item_id,
#                         delivery_challan__status="DISPATCHED",
#                     ).exclude(delivery_challan=challan)
#                 ), ZERO)
#                 if other_dispatched + required_quantity > order_item.quantity:
#                     raise ValidationError(
#                         f"Dispatch quantity exceeds the pending order quantity for {order_item.product}."
#                     )
#             challan.status = "DISPATCHED"
#             challan.dispatched_by = request.user
#             challan.dispatched_at = timezone.now()
#             challan.save(update_fields=["status", "dispatched_by", "dispatched_at", "updated_at"])
#             for order_item_id, required_quantity in required_by_order_item.items():
#                 remaining = required_quantity
#                 for reservation in reservation_map[order_item_id]:
#                     if remaining <= ZERO:
#                         break
#                     if reservation.remaining_quantity <= ZERO:
#                         continue
#                     consume = min(reservation.remaining_quantity, remaining)
#                     stock = reservation.warehouse_stock
#                     if stock.reserved_quantity < consume:
#                         raise ValidationError(f"Reserved stock inconsistent for {stock.product}.")
#                     stock.reserved_quantity -= consume
#                     stock.save(update_fields=["reserved_quantity"])
#                     reservation.dispatched_quantity += consume
#                     reservation.status = "CONSUMED" if reservation.remaining_quantity <= ZERO else "PARTIAL"
#                     reservation.save(update_fields=["dispatched_quantity", "status", "updated_at"])
#                     _create_stock_issue(
#                         stock=stock, quantity=consume, reference=challan.challan_number,
#                         notes=f"SO {order.order_number}; DC {challan.challan_number}",
#                     )
#                     remaining -= consume
#                 if remaining > ZERO:
#                     raise ValidationError("Could not consume the complete reserved quantity.")
#             _update_sales_order_status(order)
#         messages.success(request, f"Delivery Challan {challan.challan_number} dispatched.")
#     except ValidationError as exc:
#         messages.error(request, str(exc))
#     return redirect("sales_management:delivery_challan_detail", pk=pk)


# # ============================================================
# # SALES INVOICES
# # ============================================================

# @login_required
# def sales_invoice_list(request):
#     _require_sales_access(request.user)
#     invoices = SalesInvoice.objects.select_related("customer", "sales_order", "delivery_challan")
#     search = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()
#     if search:
#         invoices = invoices.filter(
#             Q(invoice_number__icontains=search) | Q(customer__company_name__icontains=search)
#             | Q(sales_order__order_number__icontains=search)
#         )
#     if status:
#         invoices = invoices.filter(status=status)
#     return render(request, "sales_management/sales_invoice_list.html", {
#         "invoices": invoices.order_by("-invoice_date", "-id"),
#         "search": search, "selected_status": status,
#     })


# @login_required
# def sales_invoice_create(request):
#     _require_sales_access(request.user)
#     selected_order = None
#     if request.method == "POST":
#         form = SalesInvoiceForm(request.POST)
#         if form.is_valid():
#             selected_order = form.cleaned_data.get("sales_order")
#         formset = _get_invoice_item_formset(request, sales_order=selected_order)
#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     invoice = form.save(commit=False)
#                     invoice.invoice_number = _generate_number("INV")
#                     invoice.customer = invoice.sales_order.customer
#                     invoice.status = "DRAFT"
#                     invoice.created_by = request.user
#                     invoice.save()
#                     _save_formset_items(formset, invoice, "sales_invoice", product_field=True)
#                     if not invoice.items.exists():
#                         raise ValidationError("Please add at least one invoice item.")
#                     for invoice_item in invoice.items.select_related("sales_order_item"):
#                         order_item = invoice_item.sales_order_item
#                         already = _get_order_item_invoiced_quantity(order_item, exclude_invoice=invoice)
#                         if already + invoice_item.quantity > order_item.quantity:
#                             raise ValidationError(
#                                 f"Invoice quantity exceeds remaining for {invoice_item.product}."
#                             )
#                 messages.success(request, f"Sales Invoice {invoice.invoice_number} created as Draft.")
#                 return redirect("sales_management:sales_invoice_detail", pk=invoice.pk)
#             except ValidationError as exc:
#                 form.add_error(None, exc)
#     else:
#         form = SalesInvoiceForm()
#         formset = _get_invoice_item_formset(request)
#     return render(request, "sales_management/sales_invoice_form.html", {
#         "form": form, "formset": formset,
#         "page_title": "Create Sales Invoice", "selected_order": selected_order,
#     })


# @login_required
# def sales_invoice_detail(request, pk):
#     _require_sales_access(request.user)
#     invoice = get_object_or_404(
#         SalesInvoice.objects.select_related("customer", "sales_order", "delivery_challan"), pk=pk
#     )
#     return render(request, "sales_management/sales_invoice_detail.html", {
#         "invoice": invoice, "sales_invoice": invoice,
#         "items": invoice.items.select_related("product", "sales_order_item"),
#         "subtotal": invoice.subtotal, "total_tax": invoice.total_tax,
#         "grand_total": invoice.grand_total, "balance_amount": invoice.balance_amount,
#     })


# @login_required
# def sales_invoice_issue(request, pk):
#     _require_sales_admin(request.user)
#     if request.method != "POST":
#         return redirect("sales_management:sales_invoice_detail", pk=pk)
#     try:
#         with transaction.atomic():
#             invoice = get_object_or_404(SalesInvoice.objects.select_for_update(), pk=pk)
#             if invoice.status != "DRAFT":
#                 raise ValidationError("Only Draft Sales Invoices can be issued.")
#             if not invoice.items.exists():
#                 raise ValidationError("Cannot issue an invoice without items.")
#             invoice.status = "ISSUED"
#             invoice.issued_at = timezone.now()
#             invoice.save(update_fields=["status", "issued_at", "updated_at"])
#             invoice.update_payment_status()
#         messages.success(request, f"Sales Invoice {invoice.invoice_number} issued.")
#     except ValidationError as exc:
#         messages.error(request, str(exc))
#     return redirect("sales_management:sales_invoice_detail", pk=pk)


# @login_required
# def sales_invoice_payment(request, pk):
#     _require_sales_access(request.user)
#     invoice = get_object_or_404(SalesInvoice.objects.select_related("customer"), pk=pk)
#     if invoice.status in ["DRAFT", "CANCELLED"]:
#         messages.error(request, "Payment cannot be recorded for Draft or Cancelled invoice.")
#         return redirect("sales_management:sales_invoice_detail", pk=invoice.pk)
#     if request.method == "POST":
#         form = SalesPaymentForm(request.POST, instance=invoice)
#         if form.is_valid():
#             with transaction.atomic():
#                 invoice = form.save(commit=False)
#                 invoice.update_payment_status()
#             messages.success(request, "Invoice payment updated.")
#             return redirect("sales_management:sales_invoice_detail", pk=invoice.pk)
#     else:
#         form = SalesPaymentForm(instance=invoice)
#     return render(request, "sales_management/sales_payment_form.html", {
#         "form": form, "invoice": invoice, "page_title": "Record Invoice Payment",
#     })


# @login_required
# def sales_invoice_cancel(request, pk):
#     _require_sales_admin(request.user)
#     if request.method != "POST":
#         return redirect("sales_management:sales_invoice_detail", pk=pk)
#     invoice = get_object_or_404(SalesInvoice, pk=pk)
#     if invoice.status == "CANCELLED":
#         messages.info(request, "This invoice is already cancelled.")
#     elif invoice.amount_received > MONEY_ZERO:
#         messages.error(request, "An invoice with received payments cannot be cancelled.")
#     else:
#         invoice.status = "CANCELLED"
#         invoice.save(update_fields=["status", "updated_at"])
#         messages.success(request, f"Sales Invoice {invoice.invoice_number} cancelled.")
#     return redirect("sales_management:sales_invoice_detail", pk=pk)


# # ============================================================
# # DELIVERY ORDERS
# # ============================================================

# @login_required
# def do_list(request):
#     _require_sales_access(request.user)
#     orders = DeliveryOrder.objects.select_related("customer")

#     profile = getattr(request.user, "profile", None)
#     is_warehouse_user = bool(profile and not profile.is_head_office)
#     if is_warehouse_user:
#         orders = orders.filter(warehouse=profile.location)

#     search = request.GET.get("q", "").strip()
#     status = request.GET.get("status", "").strip()
#     warehouse = request.GET.get("warehouse", "").strip()
#     billing = request.GET.get("billing", "").strip()

#     if search:
#         orders = orders.filter(
#             Q(do_number__icontains=search) | Q(customer__company_name__icontains=search)
#             | Q(customer_reference__icontains=search) | Q(billing_invoice_number__icontains=search)
#         )
#     if status:
#         orders = orders.filter(status=status)
#     if warehouse:
#         orders = orders.filter(warehouse=warehouse)
#     if billing:
#         orders = orders.filter(billing_option=billing)

#     orders = orders.order_by("-do_date", "-created_at")
#     return render(request, "sales_management/do_list.html", {
#         "orders": orders, "delivery_orders": orders,
#         "search": search, "selected_status": status,
#         "selected_warehouse": warehouse, "selected_billing": billing,
#         "is_warehouse_user": is_warehouse_user,
#     })


# @login_required
# def do_create(request):
#     _require_sales_admin(request.user)
#     if request.method == "POST":
#         form = DeliveryOrderHeadOfficeForm(request.POST, user=request.user)
#         formset = DeliveryOrderItemFormSet(request.POST, prefix="items")
#         if form.is_valid() and formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     order = form.save(commit=False)
#                     order.do_number = _generate_number("DO")
#                     order.status = "ASSIGNED"
#                     order.created_by = request.user
#                     order.save()
#                     _save_formset_items(formset, order, "delivery_order")
#                     if not order.items.exists():
#                         raise ValidationError("Please add at least one product.")
#                     DeliveryOrderActivity.objects.create(
#                         delivery_order=order, action="CREATED",
#                         description="Delivery Order created by Head Office.",
#                         performed_by=request.user,
#                     )
#                 messages.success(
#                     request,
#                     f"Delivery Order {order.do_number} created and assigned to {order.warehouse}.",
#                 )
#                 return redirect("sales_management:do_detail", pk=order.pk)
#             except ValidationError as exc:
#                 form.add_error(None, exc)
#     else:
#         form = DeliveryOrderHeadOfficeForm(user=request.user)
#         formset = DeliveryOrderItemFormSet(prefix="items")
    
#     # EXACT MATCH TO YOUR FILE EXPLORER: do_form.html
#     return render(request, "sales_management/do_form.html", {
#         "form": form, "formset": formset, "page_title": "Create Delivery Order",
#     })













# # @login_required
# # def do_detail(request, pk):
# #     _require_sales_access(request.user)
# #     delivery_order = get_object_or_404(DeliveryOrder.objects.select_related("customer"), pk=pk)
# #     items = delivery_order.items.select_related("product").prefetch_related("dispatch_batches")
# #     return render(request, "sales_management/do_detail.html", {
# #         "delivery_order": delivery_order, "items": items,
# #         "activities": delivery_order.activities.select_related("performed_by")[:50],
# #         "documents": delivery_order.documents.all(),
# #     })









# # @login_required
# # def do_detail(request, pk):
# #     _require_sales_access(request.user)
    
# #     delivery_order = get_object_or_404(DeliveryOrder.objects.select_related("customer"), pk=pk)
    
# #     # Prefetch batches so we can show them in the detail view
# #     items = delivery_order.items.select_related("product").prefetch_related("dispatch_batches")
    
# #     return render(request, "sales_management/do_detail.html", {
# #         "delivery_order": delivery_order, 
# #         "order": delivery_order, # <--- THIS FIXES THE ERROR
# #         "items": items,
# #         "activities": delivery_order.activities.select_related("performed_by")[:50],
# #         "documents": delivery_order.documents.all(),
# #         "total_quantity": delivery_order.total_quantity,
# #         "subtotal": delivery_order.subtotal,
# #         "total_tax": delivery_order.total_tax,
# #         "grand_total": delivery_order.grand_total,
# #     })














# @login_required
# def do_detail(request, pk):
#     _require_sales_access(request.user)
#     delivery_order = get_object_or_404(DeliveryOrder.objects.select_related("customer"), pk=pk)
#     items = delivery_order.items.select_related("product").prefetch_related("dispatch_batches")
    
#     # ADD THIS LINE:
#     billing_form = DeliveryOrderBillingForm(instance=delivery_order)
    
#     return render(request, "sales_management/do_detail.html", {
#         "delivery_order": delivery_order, 
#         "order": delivery_order, 
#         "items": items,
#         "activities": delivery_order.activities.select_related("performed_by")[:50],
#         "documents": delivery_order.documents.all(),
#         "total_quantity": delivery_order.total_quantity,
#         "subtotal": delivery_order.subtotal,
#         "total_tax": delivery_order.total_tax,
#         "grand_total": delivery_order.grand_total,
#         "billing_form": billing_form, # <-- ADD THIS
#     })













# # ============================================================
# # DO DISPATCH — MULTI-BATCH PER PRODUCT
# # ============================================================

# @login_required
# def do_dispatch(request, pk):
#     _require_sales_access(request.user)

#     delivery_order = get_object_or_404(
#         DeliveryOrder.objects.select_related("customer"), pk=pk
#     )

#     if delivery_order.status != "ASSIGNED":
#         messages.error(request, "Only assigned Delivery Orders can be dispatched.")
#         return redirect("sales_management:do_detail", pk=pk)

#     profile = getattr(request.user, "profile", None)
#     if profile and not profile.is_head_office:
#         if not profile.can_access_warehouse(delivery_order.warehouse):
#             raise PermissionDenied("You cannot dispatch this Delivery Order.")

#     items = list(delivery_order.items.select_related("product").order_by("id"))

#     # Build one batch formset per DeliveryOrderItem
#     batch_formsets = []
#     for item in items:
#         prefix = f"batches_{item.pk}"
#         if request.method == "POST":
#             fs = DeliveryOrderDispatchBatchFormSet(request.POST, instance=item, prefix=prefix)
#         else:
#             fs = DeliveryOrderDispatchBatchFormSet(instance=item, prefix=prefix)
#         batch_formsets.append((item, fs))

#     dispatch_form = DeliveryOrderDispatchForm(request.POST or None, instance=delivery_order)

#     if request.method == "POST":
#         all_valid = dispatch_form.is_valid()
#         for _, fs in batch_formsets:
#             if not fs.is_valid():
#                 all_valid = False

#         if all_valid:
#             try:
#                 with transaction.atomic():
#                     # Per-item: ensure at least one lot & total ≤ dispatch qty
#                     for item, fs in batch_formsets:
#                         total_batch_qty = ZERO
#                         has_row = False
#                         for form in fs.forms:
#                             if form.cleaned_data.get("DELETE"):
#                                 continue
#                             if not form.cleaned_data:
#                                 continue
#                             qty = form.cleaned_data.get("quantity")
#                             lot = form.cleaned_data.get("batch_lot_number")
#                             if lot and qty:
#                                 has_row = True
#                                 total_batch_qty += qty

#                         if not has_row:
#                             raise ValidationError(
#                                 f"Please add at least one batch/lot number for {item.product}."
#                             )
#                         if total_batch_qty > item.quantity:
#                             raise ValidationError(
#                                 f"Total batch quantity ({total_batch_qty}) exceeds "
#                                 f"dispatch quantity ({item.quantity}) for {item.product}."
#                             )

#                     # Save header dispatch fields
#                     dispatch_form.save(commit=False)
#                     delivery_order = dispatch_form.instance
#                     delivery_order.status = "DISPATCHED"
#                     delivery_order.dispatched_by = request.user
#                     delivery_order.dispatched_at = timezone.now()
#                     delivery_order.dispatch_details_updated_by = request.user
#                     delivery_order.dispatch_details_updated_at = timezone.now()
#                     delivery_order.save()

#                     # Save batch formsets
#                     for item, fs in batch_formsets:
#                         fs.instance = item
#                         fs.save()

#                     # Stock ledger: one issue per batch
#                     for item, fs in batch_formsets:
#                         for batch in item.dispatch_batches.all():
#                             stock = WarehouseStock.objects.select_for_update().filter(
#                                 product=item.product, warehouse=delivery_order.warehouse,
#                             ).first()
#                             if not stock:
#                                 raise ValidationError(
#                                     f"No stock record for {item.product} in {delivery_order.warehouse}."
#                                 )
#                             _create_stock_issue(
#                                 stock=stock, quantity=batch.quantity,
#                                 reference=delivery_order.do_number,
#                                 notes=f"Batch/Lot {batch.batch_lot_number} - {delivery_order.do_number}",
#                             )

#                     # Activity log
#                     breakdown = ", ".join(
#                         f"{item.product.code}: " + "; ".join(
#                             f"{b.batch_lot_number}={b.quantity}"
#                             for b in item.dispatch_batches.all()
#                         )
#                         for item in items
#                     )
#                     DeliveryOrderActivity.objects.create(
#                         delivery_order=delivery_order, action="DISPATCHED",
#                         description=f"Dispatched with batch/lot quantities: {breakdown}",
#                         performed_by=request.user,
#                     )

#                 messages.success(request, f"Delivery Order {delivery_order.do_number} dispatched.")
#                 return redirect("sales_management:do_detail", pk=pk)

#             except ValidationError as exc:
#                 messages.error(request, str(exc))

#     # EXACT MATCH TO YOUR FILE EXPLORER: do_dispatch_form.html
#     return render(request, "sales_management/do_dispatch_form.html", {
#         "delivery_order": delivery_order,
#         "dispatch_form": dispatch_form,
#         "batch_formsets": batch_formsets,
#     })


# @login_required
# def do_cancel(request, pk):
#     _require_sales_admin(request.user)
#     if request.method != "POST":
#         return redirect("sales_management:do_detail", pk=pk)
#     try:
#         with transaction.atomic():
#             delivery_order = get_object_or_404(DeliveryOrder.objects.select_for_update(), pk=pk)
#             if delivery_order.status != "ASSIGNED":
#                 raise ValidationError("Only assigned Delivery Orders can be cancelled.")
#             delivery_order.status = "CANCELLED"
#             delivery_order.save(update_fields=["status", "updated_at"])
#             DeliveryOrderActivity.objects.create(
#                 delivery_order=delivery_order, action="CANCELLED",
#                 description="Delivery Order cancelled.", performed_by=request.user,
#             )
#         messages.success(request, f"Delivery Order {delivery_order.do_number} cancelled.")
#     except ValidationError as exc:
#         messages.error(request, str(exc))
#     return redirect("sales_management:do_detail", pk=pk)


# @login_required
# def do_billing_update(request, pk):
#     _require_sales_access(request.user)
#     delivery_order = get_object_or_404(DeliveryOrder, pk=pk)
#     if request.method == "POST":
#         form = DeliveryOrderBillingForm(request.POST, instance=delivery_order)
#         if form.is_valid():
#             obj = form.save(commit=False)
#             obj.billing_updated_by = request.user
#             obj.billing_updated_at = timezone.now()
#             obj.save()
#             DeliveryOrderActivity.objects.create(
#                 delivery_order=obj, action="BILLING_UPDATED",
#                 description=f"Billing updated to {obj.billing_option}.",
#                 performed_by=request.user,
#             )
#             messages.success(request, "Billing details updated.")
#             return redirect("sales_management:do_detail", pk=pk)
#     else:
#         form = DeliveryOrderBillingForm(instance=delivery_order)
#     return render(request, "sales_management/delivery_order_billing_form.html", {
#         "form": form, "delivery_order": delivery_order,
#     })


# @login_required
# def do_document_checklist(request, pk):
#     _require_sales_access(request.user)
#     delivery_order = get_object_or_404(DeliveryOrder, pk=pk)
#     if request.method == "POST":
#         form = DeliveryOrderDocumentChecklistForm(request.POST, instance=delivery_order)
#         if form.is_valid():
#             obj = form.save(commit=False)
#             obj.document_checklist_updated_by = request.user
#             obj.document_checklist_updated_at = timezone.now()
#             obj.save()
#             DeliveryOrderActivity.objects.create(
#                 delivery_order=obj, action="DOCUMENTS_UPDATED",
#                 description="Document checklist updated.", performed_by=request.user,
#             )
#             messages.success(request, "Document checklist updated.")
#             return redirect("sales_management:do_detail", pk=pk)
#     else:
#         form = DeliveryOrderDocumentChecklistForm(instance=delivery_order)
#     return render(request, "sales_management/delivery_order_checklist_form.html", {
#         "form": form, "delivery_order": delivery_order,
#     })


# @login_required
# def do_document_upload(request, pk):
#     _require_sales_access(request.user)
#     delivery_order = get_object_or_404(DeliveryOrder, pk=pk)
#     if request.method == "POST":
#         form = DeliveryOrderDocumentForm(request.POST, request.FILES)
#         if form.is_valid():
#             doc = form.save(commit=False)
#             doc.delivery_order = delivery_order
#             doc.uploaded_by = request.user
#             doc.save()
#             DeliveryOrderActivity.objects.create(
#                 delivery_order=delivery_order, action="DOCUMENT_UPLOADED",
#                 description=f"Uploaded {doc.get_document_type_display()}.",
#                 performed_by=request.user,
#             )
#             messages.success(request, "Document uploaded.")
#             return redirect("sales_management:do_detail", pk=pk)
#     else:
#         form = DeliveryOrderDocumentForm()
#     return render(request, "sales_management/delivery_order_document_form.html", {
#         "form": form, "delivery_order": delivery_order,
#     })














# from django.shortcuts import get_object_or_404, render
# from django.contrib.auth.decorators import login_required
# from .models import DeliveryOrder

# @login_required
# def delivery_order_print(request, pk):
#     order = get_object_or_404(DeliveryOrder, pk=pk)
#     items = order.items.all()

#     total_qty = sum(float(i.quantity or 0) for i in items)
#     subtotal = sum(float(i.quantity or 0) * float(i.rate or 0) for i in items)
#     total_tax = sum(
#         (float(i.quantity or 0) * float(i.rate or 0)
#          * (1 - float(i.discount_percent or 0) / 100))
#         * float(i.gst_percent or 0) / 100
#         for i in items
#     )
#     grand_total = subtotal + total_tax

#     return render(request, "sales_management/delivery_order_print.html", {
#         "order": order,
#         "items": items,
#         "total_qty": total_qty,
#         "subtotal": subtotal,
#         "total_tax": total_tax,
#         "grand_total": grand_total,
#     })









#sales/views.py


import logging
from collections import defaultdict
from decimal import Decimal
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from products.models import Product, WarehouseStock, StockMovement

from .models import (
    Customer, SalesOrder, SalesOrderItem, StockReservation,
    DeliveryChallan, DeliveryChallanItem, SalesInvoice, SalesInvoiceItem,
    DeliveryOrder, DeliveryOrderItem, DeliveryOrderActivity,
    DeliveryOrderDispatchBatch,
)

from .forms import (
    CustomerForm, SalesOrderForm, SalesOrderItemFormSet,
    DeliveryChallanForm, DeliveryChallanItemFormSet,
    SalesInvoiceForm, SalesInvoiceItemFormSet, SalesPaymentForm,
    DeliveryOrderHeadOfficeForm, DeliveryOrderBillingForm,
    DeliveryOrderItemFormSet, DeliveryOrderDispatchForm,
    DeliveryOrderDispatchBatchFormSet,
    DeliveryOrderDocumentChecklistForm, DeliveryOrderDocumentForm,
)

logger = logging.getLogger(__name__)

ZERO = Decimal("0.000")
MONEY_ZERO = Decimal("0.00")


# ============================================================
# ROLES
# ============================================================

ADMIN_ROLES = {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "SALES_MANAGER"}
SALES_ROLES = ADMIN_ROLES | {
    "SALES_EXECUTIVE", "SALES_PERSON", "PURCHASE_MANAGER",
    "WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR",
}


def _user_role(user):
    if user.is_superuser:
        return "SYSTEM_ADMIN"
    profile = getattr(user, "profile", None)
    if not profile:
        return ""
    return str(getattr(profile, "role", "") or "").upper()


def _require_sales_access(user):
    role = _user_role(user)
    if role and role not in SALES_ROLES:
        raise PermissionDenied("You do not have permission to access Sales Management.")


def _require_sales_admin(user):
    role = _user_role(user)
    if role and role not in ADMIN_ROLES:
        raise PermissionDenied("You do not have permission to perform this action.")


def _generate_number(prefix):
    return f"{prefix}-{timezone.localdate():%Y%m%d}-{uuid4().hex[:8].upper()}"


def _generate_customer_code():
    codes = Customer.objects.filter(
        customer_code__startswith="AVG-CUS-"
    ).values_list("customer_code", flat=True)
    highest_number = 0
    for code in codes:
        try:
            highest_number = max(highest_number, int(code.split("-")[-1]))
        except (ValueError, IndexError):
            continue
    return f"AVG-CUS-{highest_number + 1:05d}"


def _save_formset_items(formset, parent, parent_field, product_field=False):
    objects = formset.save(commit=False)
    for deleted_object in formset.deleted_objects:
        deleted_object.delete()

    for obj in objects:
        setattr(obj, parent_field, parent)
        if product_field and hasattr(obj, "sales_order_item"):
            order_item = obj.sales_order_item
            obj.product = order_item.product
            if not obj.uom:
                obj.uom = order_item.uom or "KG"
        if hasattr(obj, "description") and not obj.description:
            product = getattr(obj, "product", None)
            if product:
                obj.description = getattr(product, "name", "") or str(product)
        if hasattr(obj, "uom") and not obj.uom:
            product = getattr(obj, "product", None)
            obj.uom = getattr(product, "base_uom", "KG") or "KG"
        obj.save()
    formset.save_m2m()


def _get_challan_item_formset(request, sales_order=None, instance=None):
    kwargs = {"instance": instance, "prefix": "items", "form_kwargs": {"sales_order": sales_order}}
    if request.method == "POST":
        return DeliveryChallanItemFormSet(request.POST, **kwargs)
    return DeliveryChallanItemFormSet(**kwargs)


def _get_invoice_item_formset(request, sales_order=None, instance=None):
    kwargs = {"instance": instance, "prefix": "items", "form_kwargs": {"sales_order": sales_order}}
    if request.method == "POST":
        return SalesInvoiceItemFormSet(request.POST, **kwargs)
    return SalesInvoiceItemFormSet(**kwargs)


def _update_sales_order_status(order):
    items = order.items.all()
    if not items.exists():
        return
    total_quantity = ZERO
    delivered_quantity = ZERO
    for item in items:
        total_quantity += item.quantity
        delivered_quantity += item.delivered_quantity
    if delivered_quantity <= ZERO:
        return
    order.status = "DELIVERED" if delivered_quantity >= total_quantity else "PARTIAL"
    order.save(update_fields=["status", "updated_at"])


def _get_order_item_invoiced_quantity(order_item, exclude_invoice=None):
    invoices = SalesInvoiceItem.objects.filter(
        sales_order_item=order_item,
        sales_invoice__status__in=["ISSUED", "PARTIAL", "PAID"],
    )
    if exclude_invoice:
        invoices = invoices.exclude(sales_invoice=exclude_invoice)
    return sum((item.quantity for item in invoices), ZERO)


def _create_stock_issue(stock, quantity, reference, notes):
    if quantity <= ZERO:
        return
    StockMovement.objects.create(
        warehouse_stock=stock,
        movement_type="SALES_ISSUE",
        quantity=quantity,
        reference=reference,
        notes=notes,
    )


# ============================================================
# DASHBOARD
# ============================================================

@login_required
def dashboard(request):
    _require_sales_access(request.user)
    return render(request, "sales_management/dashboard.html", {
        "active_customers": Customer.objects.filter(status="ACTIVE").count(),
        "total_customers": Customer.objects.count(),
        "total_orders": SalesOrder.objects.exclude(status="CANCELLED").count(),
        "pending_orders": SalesOrder.objects.filter(status__in=["DRAFT", "PENDING"]).count(),
        "total_dos": DeliveryOrder.objects.exclude(status="CANCELLED").count(),
        "total_delivery_orders": DeliveryOrder.objects.exclude(status="CANCELLED").count(),
        "assigned_dos": DeliveryOrder.objects.filter(status="ASSIGNED").count(),
        "dispatched_dos": DeliveryOrder.objects.filter(status="DISPATCHED").count(),
        "total_invoices": SalesInvoice.objects.exclude(status="CANCELLED").count(),
        "recent_orders": SalesOrder.objects.select_related("customer").order_by("-created_at")[:10],
        "recent_dos": DeliveryOrder.objects.select_related("customer").order_by("-created_at")[:10],
    })


# ============================================================
# CUSTOMERS
# ============================================================

@login_required
def customer_list(request):
    _require_sales_access(request.user)
    customers = Customer.objects.all()
    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if search:
        customers = customers.filter(
            Q(customer_code__icontains=search) | Q(company_name__icontains=search)
            | Q(contact_person__icontains=search) | Q(mobile__icontains=search)
            | Q(gstin__icontains=search)
        )
    if status:
        customers = customers.filter(status=status)
    return render(request, "sales_management/customer_list.html", {
        "customers": customers.order_by("company_name"),
        "search": search, "selected_status": status,
    })


@login_required
def customer_create(request):
    _require_sales_access(request.user)
    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    customer = form.save(commit=False)
                    if not customer.customer_code:
                        customer.customer_code = _generate_customer_code()
                    customer.save()
                messages.success(request, f"Customer {customer.company_name} created.")
                return redirect("sales_management:customer_list")
            except Exception:
                logger.exception("Customer creation failed.")
                form.add_error(None, "Customer could not be created.")
    else:
        form = CustomerForm()
    return render(request, "sales_management/customer_form.html", {"form": form, "page_title": "Add Customer"})


@login_required
def customer_edit(request, pk):
    _require_sales_access(request.user)
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer updated.")
            return redirect("sales_management:customer_detail", pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    return render(request, "sales_management/customer_form.html", {
        "form": form, "customer": customer, "page_title": "Edit Customer",
    })


@login_required
def customer_detail(request, pk):
    _require_sales_access(request.user)
    customer = get_object_or_404(Customer, pk=pk)
    return render(request, "sales_management/customer_detail.html", {
        "customer": customer,
        "delivery_orders": customer.delivery_orders.order_by("-do_date")[:20],
        "sales_orders": customer.sales_orders.order_by("-order_date")[:20],
        "invoices": customer.sales_invoices.order_by("-invoice_date")[:20],
    })


# ============================================================
# SALES ORDERS
# ============================================================

@login_required
def sales_order_list(request):
    _require_sales_access(request.user)
    orders = SalesOrder.objects.select_related("customer")
    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    warehouse = request.GET.get("warehouse", "").strip()
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) | Q(customer__company_name__icontains=search)
            | Q(customer_reference__icontains=search)
        )
    if status:
        orders = orders.filter(status=status)
    if warehouse:
        orders = orders.filter(warehouse=warehouse)
    orders = orders.order_by("-order_date", "-id")
    return render(request, "sales_management/sales_order_list.html", {
        "orders": orders, "sales_orders": orders,
        "search": search, "selected_status": status, "selected_warehouse": warehouse,
    })


@login_required
def sales_order_create(request):
    _require_sales_access(request.user)
    if request.method == "POST":
        form = SalesOrderForm(request.POST)
        formset = SalesOrderItemFormSet(request.POST, prefix="items")
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.order_number = _generate_number("SO")
                    order.status = "DRAFT"
                    order.created_by = request.user
                    order.save()
                    _save_formset_items(formset, order, "sales_order")
                    if not order.items.exists():
                        raise ValidationError("Please add at least one product.")
                messages.success(request, f"Sales Order {order.order_number} created.")
                return redirect("sales_management:sales_order_detail", pk=order.pk)
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = SalesOrderForm()
        formset = SalesOrderItemFormSet(prefix="items")
    return render(request, "sales_management/sales_order_form.html", {
        "form": form, "formset": formset, "page_title": "Create Sales Order",
    })


@login_required
def sales_order_detail(request, pk):
    _require_sales_access(request.user)
    order = get_object_or_404(SalesOrder.objects.select_related("customer"), pk=pk)
    items = order.items.select_related("product").all()
    reservations = StockReservation.objects.filter(
        sales_order_item__sales_order=order
    ).select_related("warehouse_stock", "sales_order_item")
    delivery_challans = order.delivery_challans.prefetch_related("items").order_by("-challan_date")
    invoices = order.invoices.order_by("-invoice_date")
    return render(request, "sales_management/sales_order_detail.html", {
        "order": order, "sales_order": order, "items": items,
        "reservations": reservations, "delivery_challans": delivery_challans,
        "challans": delivery_challans, "invoices": invoices,
        "subtotal": order.subtotal, "total_tax": order.total_tax,
        "grand_total": order.grand_total, "total_quantity": order.total_quantity,
        "delivered_quantity": order.delivered_quantity, "pending_quantity": order.pending_quantity,
    })


@login_required
def sales_order_edit(request, pk):
    _require_sales_access(request.user)
    order = get_object_or_404(SalesOrder, pk=pk)
    if order.status not in ["DRAFT", "PENDING"]:
        messages.error(request, "Only Draft or Pending Sales Orders can be edited.")
        return redirect("sales_management:sales_order_detail", pk=order.pk)

    if request.method == "POST":
        form = SalesOrderForm(request.POST, instance=order)
        formset = SalesOrderItemFormSet(request.POST, instance=order, prefix="items")
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                    _save_formset_items(formset, order, "sales_order")
                    if not order.items.exists():
                        raise ValidationError("A Sales Order must contain at least one item.")
                messages.success(request, "Sales Order updated.")
                return redirect("sales_management:sales_order_detail", pk=order.pk)
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = SalesOrderForm(instance=order)
        formset = SalesOrderItemFormSet(instance=order, prefix="items")
    return render(request, "sales_management/sales_order_form.html", {
        "form": form, "formset": formset, "order": order,
        "sales_order": order, "page_title": "Edit Sales Order",
    })


@login_required
def sales_order_approve(request, pk):
    _require_sales_admin(request.user)
    if request.method != "POST":
        return redirect("sales_management:sales_order_detail", pk=pk)
    try:
        with transaction.atomic():
            order = get_object_or_404(SalesOrder.objects.select_for_update(), pk=pk)
            if order.status not in ["DRAFT", "PENDING"]:
                raise ValidationError("Only Draft or Pending Sales Orders can be approved.")
            items = list(order.items.select_related("product"))
            if not items:
                raise ValidationError("Cannot approve an order without products.")
            required_by_product = defaultdict(lambda: ZERO)
            for item in items:
                required_by_product[item.product_id] += item.quantity
            stocks_by_product = {}
            for product_id, required_quantity in required_by_product.items():
                stock = WarehouseStock.objects.select_for_update().filter(
                    product_id=product_id, warehouse=order.warehouse
                ).first()
                if not stock:
                    product = Product.objects.filter(pk=product_id).first()
                    raise ValidationError(
                        f"No stock record exists for {product or product_id} in {order.warehouse}."
                    )
                if stock.available_to_sell < required_quantity:
                    raise ValidationError(
                        f"Insufficient stock for {stock.product}. "
                        f"Required: {required_quantity}; Available: {stock.available_to_sell}."
                    )
                stocks_by_product[product_id] = stock
            for item in items:
                stock = stocks_by_product[item.product_id]
                stock.reserved_quantity += item.quantity
                stock.save(update_fields=["reserved_quantity"])
                StockReservation.objects.create(
                    sales_order_item=item, warehouse_stock=stock,
                    reserved_quantity=item.quantity,
                    dispatched_quantity=ZERO, status="ACTIVE",
                )
            order.status = "APPROVED"
            order.approved_by = request.user
            order.approved_at = timezone.now()
            order.save(update_fields=["status", "approved_by", "approved_at", "updated_at"])
        messages.success(request, f"Sales Order {order.order_number} approved and stock reserved.")
    except ValidationError as exc:
        messages.error(request, str(exc))
    return redirect("sales_management:sales_order_detail", pk=pk)


@login_required
def sales_order_cancel(request, pk):
    _require_sales_admin(request.user)
    if request.method != "POST":
        return redirect("sales_management:sales_order_detail", pk=pk)
    try:
        with transaction.atomic():
            order = get_object_or_404(SalesOrder.objects.select_for_update(), pk=pk)
            if order.status in ["DELIVERED", "CANCELLED"]:
                raise ValidationError("This Sales Order cannot be cancelled.")
            reservations = StockReservation.objects.select_for_update().filter(
                sales_order_item__sales_order=order,
                status__in=["ACTIVE", "PARTIAL"],
            ).select_related("warehouse_stock")
            for reservation in reservations:
                remaining = reservation.remaining_quantity
                if remaining > ZERO:
                    stock = reservation.warehouse_stock
                    stock.reserved_quantity = max(stock.reserved_quantity - remaining, ZERO)
                    stock.save(update_fields=["reserved_quantity"])
                reservation.status = "RELEASED"
                reservation.save(update_fields=["status", "updated_at"])
            order.status = "CANCELLED"
            order.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Sales Order {order.order_number} cancelled.")
    except ValidationError as exc:
        messages.error(request, str(exc))
    return redirect("sales_management:sales_order_detail", pk=pk)


# ============================================================
# DELIVERY CHALLANS
# ============================================================

@login_required
def delivery_challan_list(request):
    _require_sales_access(request.user)
    challans = DeliveryChallan.objects.select_related("customer", "sales_order")
    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if search:
        challans = challans.filter(
            Q(challan_number__icontains=search) | Q(customer__company_name__icontains=search)
            | Q(sales_order__order_number__icontains=search)
        )
    if status:
        challans = challans.filter(status=status)
    challans = challans.order_by("-challan_date", "-id")
    return render(request, "sales_management/delivery_challan_list.html", {
        "challans": challans, "delivery_challans": challans,
        "search": search, "selected_status": status,
    })


@login_required
def delivery_challan_create(request):
    _require_sales_access(request.user)
    selected_order = None
    if request.method == "POST":
        form = DeliveryChallanForm(request.POST)
        if form.is_valid():
            selected_order = form.cleaned_data.get("sales_order")
        formset = _get_challan_item_formset(request, sales_order=selected_order)
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    challan = form.save(commit=False)
                    challan.challan_number = _generate_number("DC")
                    challan.customer = challan.sales_order.customer
                    challan.warehouse = challan.sales_order.warehouse
                    challan.status = "DRAFT"
                    challan.created_by = request.user
                    challan.save()
                    _save_formset_items(formset, challan, "delivery_challan", product_field=True)
                    if not challan.items.exists():
                        raise ValidationError("Please add at least one delivery item.")
                messages.success(request, f"Delivery Challan {challan.challan_number} created.")
                return redirect("sales_management:delivery_challan_detail", pk=challan.pk)
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = DeliveryChallanForm()
        formset = _get_challan_item_formset(request)
    return render(request, "sales_management/delivery_challan_form.html", {
        "form": form, "formset": formset,
        "page_title": "Create Delivery Challan", "selected_order": selected_order,
    })


@login_required
def delivery_challan_detail(request, pk):
    _require_sales_access(request.user)
    challan = get_object_or_404(
        DeliveryChallan.objects.select_related("customer", "sales_order"), pk=pk
    )
    return render(request, "sales_management/delivery_challan_detail.html", {
        "challan": challan, "delivery_challan": challan,
        "items": challan.items.select_related("product", "sales_order_item"),
        "total_quantity": challan.total_quantity,
    })


@login_required
def delivery_challan_dispatch(request, pk):
    _require_sales_access(request.user)
    if request.method != "POST":
        return redirect("sales_management:delivery_challan_detail", pk=pk)
    try:
        with transaction.atomic():
            challan = get_object_or_404(DeliveryChallan.objects.select_for_update(), pk=pk)
            if challan.status != "DRAFT":
                raise ValidationError("Only Draft Delivery Challans can be dispatched.")
            order = SalesOrder.objects.select_for_update().get(pk=challan.sales_order_id)
            if order.status not in ["APPROVED", "PARTIAL"]:
                raise ValidationError("The linked Sales Order is not approved for dispatch.")
            items = list(challan.items.select_related("sales_order_item", "product"))
            if not items:
                raise ValidationError("This Delivery Challan has no items.")
            required_by_order_item = defaultdict(lambda: ZERO)
            for item in items:
                required_by_order_item[item.sales_order_item_id] += item.quantity
            reservation_map = {}
            for order_item_id, required_quantity in required_by_order_item.items():
                reservations = list(
                    StockReservation.objects.select_for_update().filter(
                        sales_order_item_id=order_item_id,
                        status__in=["ACTIVE", "PARTIAL"],
                    ).select_related("warehouse_stock").order_by("id")
                )
                reserved_remaining = sum((r.remaining_quantity for r in reservations), ZERO)
                if reserved_remaining < required_quantity:
                    raise ValidationError("Insufficient reserved quantity.")
                reservation_map[order_item_id] = reservations
                order_item = SalesOrderItem.objects.get(pk=order_item_id)
                other_dispatched = sum((
                    row.quantity for row in DeliveryChallanItem.objects.filter(
                        sales_order_item_id=order_item_id,
                        delivery_challan__status="DISPATCHED",
                    ).exclude(delivery_challan=challan)
                ), ZERO)
                if other_dispatched + required_quantity > order_item.quantity:
                    raise ValidationError(
                        f"Dispatch quantity exceeds the pending order quantity for {order_item.product}."
                    )
            challan.status = "DISPATCHED"
            challan.dispatched_by = request.user
            challan.dispatched_at = timezone.now()
            challan.save(update_fields=["status", "dispatched_by", "dispatched_at", "updated_at"])
            for order_item_id, required_quantity in required_by_order_item.items():
                remaining = required_quantity
                for reservation in reservation_map[order_item_id]:
                    if remaining <= ZERO:
                        break
                    if reservation.remaining_quantity <= ZERO:
                        continue
                    consume = min(reservation.remaining_quantity, remaining)
                    stock = reservation.warehouse_stock
                    if stock.reserved_quantity < consume:
                        raise ValidationError(f"Reserved stock inconsistent for {stock.product}.")
                    stock.reserved_quantity -= consume
                    stock.save(update_fields=["reserved_quantity"])
                    reservation.dispatched_quantity += consume
                    reservation.status = "CONSUMED" if reservation.remaining_quantity <= ZERO else "PARTIAL"
                    reservation.save(update_fields=["dispatched_quantity", "status", "updated_at"])
                    _create_stock_issue(
                        stock=stock, quantity=consume, reference=challan.challan_number,
                        notes=f"SO {order.order_number}; DC {challan.challan_number}",
                    )
                    remaining -= consume
                if remaining > ZERO:
                    raise ValidationError("Could not consume the complete reserved quantity.")
            _update_sales_order_status(order)
        messages.success(request, f"Delivery Challan {challan.challan_number} dispatched.")
    except ValidationError as exc:
        messages.error(request, str(exc))
    return redirect("sales_management:delivery_challan_detail", pk=pk)


# ============================================================
# SALES INVOICES
# ============================================================

@login_required
def sales_invoice_list(request):
    _require_sales_access(request.user)
    invoices = SalesInvoice.objects.select_related("customer", "sales_order", "delivery_challan")
    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if search:
        invoices = invoices.filter(
            Q(invoice_number__icontains=search) | Q(customer__company_name__icontains=search)
            | Q(sales_order__order_number__icontains=search)
        )
    if status:
        invoices = invoices.filter(status=status)
    return render(request, "sales_management/sales_invoice_list.html", {
        "invoices": invoices.order_by("-invoice_date", "-id"),
        "search": search, "selected_status": status,
    })


@login_required
def sales_invoice_create(request):
    _require_sales_access(request.user)
    selected_order = None
    if request.method == "POST":
        form = SalesInvoiceForm(request.POST)
        if form.is_valid():
            selected_order = form.cleaned_data.get("sales_order")
        formset = _get_invoice_item_formset(request, sales_order=selected_order)
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    invoice = form.save(commit=False)
                    invoice.invoice_number = _generate_number("INV")
                    invoice.customer = invoice.sales_order.customer
                    invoice.status = "DRAFT"
                    invoice.created_by = request.user
                    invoice.save()
                    _save_formset_items(formset, invoice, "sales_invoice", product_field=True)
                    if not invoice.items.exists():
                        raise ValidationError("Please add at least one invoice item.")
                    for invoice_item in invoice.items.select_related("sales_order_item"):
                        order_item = invoice_item.sales_order_item
                        already = _get_order_item_invoiced_quantity(order_item, exclude_invoice=invoice)
                        if already + invoice_item.quantity > order_item.quantity:
                            raise ValidationError(
                                f"Invoice quantity exceeds remaining for {invoice_item.product}."
                            )
                messages.success(request, f"Sales Invoice {invoice.invoice_number} created as Draft.")
                return redirect("sales_management:sales_invoice_detail", pk=invoice.pk)
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = SalesInvoiceForm()
        formset = _get_invoice_item_formset(request)
    return render(request, "sales_management/sales_invoice_form.html", {
        "form": form, "formset": formset,
        "page_title": "Create Sales Invoice", "selected_order": selected_order,
    })


@login_required
def sales_invoice_detail(request, pk):
    _require_sales_access(request.user)
    invoice = get_object_or_404(
        SalesInvoice.objects.select_related("customer", "sales_order", "delivery_challan"), pk=pk
    )
    return render(request, "sales_management/sales_invoice_detail.html", {
        "invoice": invoice, "sales_invoice": invoice,
        "items": invoice.items.select_related("product", "sales_order_item"),
        "subtotal": invoice.subtotal, "total_tax": invoice.total_tax,
        "grand_total": invoice.grand_total, "balance_amount": invoice.balance_amount,
    })


@login_required
def sales_invoice_issue(request, pk):
    _require_sales_admin(request.user)
    if request.method != "POST":
        return redirect("sales_management:sales_invoice_detail", pk=pk)
    try:
        with transaction.atomic():
            invoice = get_object_or_404(SalesInvoice.objects.select_for_update(), pk=pk)
            if invoice.status != "DRAFT":
                raise ValidationError("Only Draft Sales Invoices can be issued.")
            if not invoice.items.exists():
                raise ValidationError("Cannot issue an invoice without items.")
            invoice.status = "ISSUED"
            invoice.issued_at = timezone.now()
            invoice.save(update_fields=["status", "issued_at", "updated_at"])
            invoice.update_payment_status()
        messages.success(request, f"Sales Invoice {invoice.invoice_number} issued.")
    except ValidationError as exc:
        messages.error(request, str(exc))
    return redirect("sales_management:sales_invoice_detail", pk=pk)


@login_required
def sales_invoice_payment(request, pk):
    _require_sales_access(request.user)
    invoice = get_object_or_404(SalesInvoice.objects.select_related("customer"), pk=pk)
    if invoice.status in ["DRAFT", "CANCELLED"]:
        messages.error(request, "Payment cannot be recorded for Draft or Cancelled invoice.")
        return redirect("sales_management:sales_invoice_detail", pk=invoice.pk)
    if request.method == "POST":
        form = SalesPaymentForm(request.POST, instance=invoice)
        if form.is_valid():
            with transaction.atomic():
                invoice = form.save(commit=False)
                invoice.update_payment_status()
            messages.success(request, "Invoice payment updated.")
            return redirect("sales_management:sales_invoice_detail", pk=invoice.pk)
    else:
        form = SalesPaymentForm(instance=invoice)
    return render(request, "sales_management/sales_payment_form.html", {
        "form": form, "invoice": invoice, "page_title": "Record Invoice Payment",
    })


@login_required
def sales_invoice_cancel(request, pk):
    _require_sales_admin(request.user)
    if request.method != "POST":
        return redirect("sales_management:sales_invoice_detail", pk=pk)
    invoice = get_object_or_404(SalesInvoice, pk=pk)
    if invoice.status == "CANCELLED":
        messages.info(request, "This invoice is already cancelled.")
    elif invoice.amount_received > MONEY_ZERO:
        messages.error(request, "An invoice with received payments cannot be cancelled.")
    else:
        invoice.status = "CANCELLED"
        invoice.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Sales Invoice {invoice.invoice_number} cancelled.")
    return redirect("sales_management:sales_invoice_detail", pk=pk)


# ============================================================
# DELIVERY ORDERS
# ============================================================

@login_required
def do_list(request):
    _require_sales_access(request.user)
    orders = DeliveryOrder.objects.select_related("customer")

    profile = getattr(request.user, "profile", None)
    is_warehouse_user = bool(profile and not profile.is_head_office)
    if is_warehouse_user:
        orders = orders.filter(warehouse=profile.location)

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    warehouse = request.GET.get("warehouse", "").strip()
    billing = request.GET.get("billing", "").strip()

    if search:
        orders = orders.filter(
            Q(do_number__icontains=search) | Q(customer__company_name__icontains=search)
            | Q(customer_reference__icontains=search) | Q(billing_invoice_number__icontains=search)
        )
    if status:
        orders = orders.filter(status=status)
    if warehouse:
        orders = orders.filter(warehouse=warehouse)
    if billing:
        orders = orders.filter(billing_option=billing)

    orders = orders.order_by("-do_date", "-created_at")
    return render(request, "sales_management/do_list.html", {
        "orders": orders, "delivery_orders": orders,
        "search": search, "selected_status": status,
        "selected_warehouse": warehouse, "selected_billing": billing,
        "is_warehouse_user": is_warehouse_user,
    })


@login_required
def do_create(request):
    _require_sales_admin(request.user)
    if request.method == "POST":
        form = DeliveryOrderHeadOfficeForm(request.POST, user=request.user)
        formset = DeliveryOrderItemFormSet(request.POST, prefix="items")
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.do_number = _generate_number("DO")
                    order.status = "ASSIGNED"
                    order.created_by = request.user
                    order.save()
                    _save_formset_items(formset, order, "delivery_order")
                    if not order.items.exists():
                        raise ValidationError("Please add at least one product.")
                    DeliveryOrderActivity.objects.create(
                        delivery_order=order, action="CREATED",
                        description="Delivery Order created by Head Office.",
                        performed_by=request.user,
                    )
                messages.success(
                    request,
                    f"Delivery Order {order.do_number} created and assigned to {order.warehouse}.",
                )
                return redirect("sales_management:do_detail", pk=order.pk)
            except ValidationError as exc:
                form.add_error(None, exc)
    else:
        form = DeliveryOrderHeadOfficeForm(user=request.user)
        formset = DeliveryOrderItemFormSet(prefix="items")

    return render(request, "sales_management/do_form.html", {
        "form": form, "formset": formset, "page_title": "Create Delivery Order",
    })


@login_required
def do_detail(request, pk):
    _require_sales_access(request.user)
    delivery_order = get_object_or_404(DeliveryOrder.objects.select_related("customer"), pk=pk)
    items = delivery_order.items.select_related("product").prefetch_related("dispatch_batches")
    
    # Pass the billing form for the inline update
    billing_form = DeliveryOrderBillingForm(instance=delivery_order)
    
    return render(request, "sales_management/do_detail.html", {
        "delivery_order": delivery_order, 
        "order": delivery_order, 
        "items": items,
        "activities": delivery_order.activities.select_related("performed_by")[:50],
        "documents": delivery_order.documents.all(),
        "total_quantity": delivery_order.total_quantity,
        "subtotal": delivery_order.subtotal,
        "total_tax": delivery_order.total_tax,
        "grand_total": delivery_order.grand_total,
        "billing_form": billing_form,
    })


@login_required
def do_dispatch(request, pk):
    _require_sales_access(request.user)

    delivery_order = get_object_or_404(
        DeliveryOrder.objects.select_related("customer"), pk=pk
    )

    if delivery_order.status != "ASSIGNED":
        messages.error(request, "Only assigned Delivery Orders can be dispatched.")
        return redirect("sales_management:do_detail", pk=pk)

    profile = getattr(request.user, "profile", None)
    if profile and not profile.is_head_office:
        if not profile.can_access_warehouse(delivery_order.warehouse):
            raise PermissionDenied("You cannot dispatch this Delivery Order.")

    items = list(delivery_order.items.select_related("product").order_by("id"))

    # Build one batch formset per DeliveryOrderItem
    batch_formsets = []
    for item in items:
        prefix = f"batches_{item.pk}"
        if request.method == "POST":
            fs = DeliveryOrderDispatchBatchFormSet(request.POST, instance=item, prefix=prefix)
        else:
            fs = DeliveryOrderDispatchBatchFormSet(instance=item, prefix=prefix)
        batch_formsets.append((item, fs))

    dispatch_form = DeliveryOrderDispatchForm(request.POST or None, instance=delivery_order)

    if request.method == "POST":
        all_valid = dispatch_form.is_valid()
        for _, fs in batch_formsets:
            if not fs.is_valid():
                all_valid = False

        if all_valid:
            try:
                with transaction.atomic():
                    # Per-item: ensure at least one lot & total ≤ dispatch qty
                    for item, fs in batch_formsets:
                        total_batch_qty = ZERO
                        has_row = False
                        for form in fs.forms:
                            if form.cleaned_data.get("DELETE"):
                                continue
                            if not form.cleaned_data:
                                continue
                            qty = form.cleaned_data.get("quantity")
                            lot = form.cleaned_data.get("batch_lot_number")
                            if lot and qty:
                                has_row = True
                                total_batch_qty += qty

                        if not has_row:
                            raise ValidationError(
                                f"Please add at least one batch/lot number for {item.product}."
                            )
                        if total_batch_qty > item.quantity:
                            raise ValidationError(
                                f"Total batch quantity ({total_batch_qty}) exceeds "
                                f"dispatch quantity ({item.quantity}) for {item.product}."
                            )

                    # Save header dispatch fields
                    dispatch_form.save(commit=False)
                    delivery_order = dispatch_form.instance
                    delivery_order.status = "DISPATCHED"
                    delivery_order.dispatched_by = request.user
                    delivery_order.dispatched_at = timezone.now()
                    delivery_order.dispatch_details_updated_by = request.user
                    delivery_order.dispatch_details_updated_at = timezone.now()
                    delivery_order.save()

                    # Save batch formsets
                    for item, fs in batch_formsets:
                        fs.instance = item
                        fs.save()

                    # Stock ledger: one issue per batch
                    for item, fs in batch_formsets:
                        for batch in item.dispatch_batches.all():
                            stock = WarehouseStock.objects.select_for_update().filter(
                                product=item.product, warehouse=delivery_order.warehouse,
                            ).first()
                            if not stock:
                                raise ValidationError(
                                    f"No stock record for {item.product} in {delivery_order.warehouse}."
                                )
                            _create_stock_issue(
                                stock=stock, quantity=batch.quantity,
                                reference=delivery_order.do_number,
                                notes=f"Batch/Lot {batch.batch_lot_number} - {delivery_order.do_number}",
                            )

                    # Activity log
                    breakdown = ", ".join(
                        f"{item.product.code}: " + "; ".join(
                            f"{b.batch_lot_number}={b.quantity}"
                            for b in item.dispatch_batches.all()
                        )
                        for item in items
                    )
                    DeliveryOrderActivity.objects.create(
                        delivery_order=delivery_order, action="DISPATCHED",
                        description=f"Dispatched with batch/lot quantities: {breakdown}",
                        performed_by=request.user,
                    )

                messages.success(request, f"Delivery Order {delivery_order.do_number} dispatched.")
                return redirect("sales_management:do_detail", pk=pk)

            except ValidationError as exc:
                messages.error(request, str(exc))

    return render(request, "sales_management/do_dispatch_form.html", {
        "delivery_order": delivery_order,
        "dispatch_form": dispatch_form,
        "batch_formsets": batch_formsets,
    })


@login_required
def do_cancel(request, pk):
    _require_sales_admin(request.user)
    if request.method != "POST":
        return redirect("sales_management:do_detail", pk=pk)
    try:
        with transaction.atomic():
            delivery_order = get_object_or_404(DeliveryOrder.objects.select_for_update(), pk=pk)
            if delivery_order.status != "ASSIGNED":
                raise ValidationError("Only assigned Delivery Orders can be cancelled.")
            delivery_order.status = "CANCELLED"
            delivery_order.save(update_fields=["status", "updated_at"])
            DeliveryOrderActivity.objects.create(
                delivery_order=delivery_order, action="CANCELLED",
                description="Delivery Order cancelled.", performed_by=request.user,
            )
        messages.success(request, f"Delivery Order {delivery_order.do_number} cancelled.")
    except ValidationError as exc:
        messages.error(request, str(exc))
    return redirect("sales_management:do_detail", pk=pk)


@login_required
def do_billing_update(request, pk):
    _require_sales_access(request.user)
    delivery_order = get_object_or_404(DeliveryOrder, pk=pk)
    if request.method == "POST":
        form = DeliveryOrderBillingForm(request.POST, instance=delivery_order)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.billing_updated_by = request.user
            obj.billing_updated_at = timezone.now()
            obj.save()
            DeliveryOrderActivity.objects.create(
                delivery_order=obj, action="BILLING_UPDATED",
                description=f"Billing updated to {obj.billing_option}.",
                performed_by=request.user,
            )
            messages.success(request, "Billing details updated.")
            return redirect("sales_management:do_detail", pk=pk)
    else:
        form = DeliveryOrderBillingForm(instance=delivery_order)
    return render(request, "sales_management/delivery_order_billing_form.html", {
        "form": form, "delivery_order": delivery_order,
    })


@login_required
def do_document_checklist(request, pk):
    _require_sales_access(request.user)
    delivery_order = get_object_or_404(DeliveryOrder, pk=pk)
    if request.method == "POST":
        form = DeliveryOrderDocumentChecklistForm(request.POST, instance=delivery_order)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.document_checklist_updated_by = request.user
            obj.document_checklist_updated_at = timezone.now()
            obj.save()
            DeliveryOrderActivity.objects.create(
                delivery_order=obj, action="DOCUMENTS_UPDATED",
                description="Document checklist updated.", performed_by=request.user,
            )
            messages.success(request, "Document checklist updated.")
            return redirect("sales_management:do_detail", pk=pk)
    else:
        form = DeliveryOrderDocumentChecklistForm(instance=delivery_order)
    return render(request, "sales_management/delivery_order_checklist_form.html", {
        "form": form, "delivery_order": delivery_order,
    })


@login_required
def do_document_upload(request, pk):
    _require_sales_access(request.user)
    delivery_order = get_object_or_404(DeliveryOrder, pk=pk)
    if request.method == "POST":
        form = DeliveryOrderDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.delivery_order = delivery_order
            doc.uploaded_by = request.user
            doc.save()
            DeliveryOrderActivity.objects.create(
                delivery_order=delivery_order, action="DOCUMENT_UPLOADED",
                description=f"Uploaded {doc.get_document_type_display()}.",
                performed_by=request.user,
            )
            messages.success(request, "Document uploaded.")
            return redirect("sales_management:do_detail", pk=pk)
    else:
        form = DeliveryOrderDocumentForm()
    return render(request, "sales_management/delivery_order_document_form.html", {
        "form": form, "delivery_order": delivery_order,
    })


# ============================================================
# PRINTABLE DELIVERY ORDER
# ============================================================

@login_required
def delivery_order_print(request, pk):
    _require_sales_access(request.user)
    
    order = get_object_or_404(DeliveryOrder.objects.select_related("customer"), pk=pk)
    items = order.items.select_related("product").prefetch_related("dispatch_batches")

    total_qty = ZERO
    subtotal = MONEY_ZERO
    total_tax = MONEY_ZERO

    for item in items:
        total_qty += item.quantity
        subtotal += item.line_subtotal
        total_tax += item.tax_amount

    grand_total = subtotal + total_tax

    return render(request, "sales_management/do_print.html", {
        "order": order,
        "items": items,
        "total_qty": total_qty,
        "subtotal": subtotal,
        "total_tax": total_tax,
        "grand_total": grand_total,
    })
















# ============================================================
# PRINTABLE DELIVERY ORDER
# ============================================================

@login_required
def do_print(request, pk):
    _require_sales_access(request.user)
    
    order = get_object_or_404(DeliveryOrder.objects.select_related("customer"), pk=pk)
    items = order.items.select_related("product").prefetch_related("dispatch_batches")

    total_qty = ZERO
    subtotal = MONEY_ZERO
    total_tax = MONEY_ZERO

    for item in items:
        total_qty += item.quantity
        subtotal += item.line_subtotal
        total_tax += item.tax_amount

    grand_total = subtotal + total_tax

    return render(request, "sales_management/do_print.html", {
        "order": order,
        "items": items,
        "total_qty": total_qty,
        "subtotal": subtotal,
        "total_tax": total_tax,
        "grand_total": grand_total,
    })










