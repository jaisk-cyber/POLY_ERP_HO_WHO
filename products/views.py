








# # # # # # # from decimal import Decimal

# # # # # # # from django.contrib import messages
# # # # # # # from django.contrib.auth.decorators import login_required
# # # # # # # from django.core.exceptions import PermissionDenied
# # # # # # # from django.db import transaction
# # # # # # # from django.db.models import Q, Prefetch
# # # # # # # from django.db.models.deletion import ProtectedError
# # # # # # # from django.shortcuts import get_object_or_404, redirect, render

# # # # # # # from .forms import ProductForm
# # # # # # # from .models import Product, WarehouseStock







# # # # # # # ADMIN_ROLES = {
# # # # # # #     "SYSTEM_ADMIN",
# # # # # # #     "HEAD_OFFICE_ADMIN",
# # # # # # # }

# # # # # # # PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
# # # # # # #     "PURCHASE_MANAGER",
# # # # # # # }

# # # # # # # WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES


# # # # # # # # --------------------------------------------------
# # # # # # # # USER AND PERMISSION HELPERS
# # # # # # # # --------------------------------------------------

# # # # # # # def _profile(user):
# # # # # # #     try:
# # # # # # #         profile = user.profile
# # # # # # #         if profile.is_active:
# # # # # # #             return profile
# # # # # # #     except Exception:
# # # # # # #         pass

# # # # # # #     return None


# # # # # # # def _allowed_warehouses(user):
# # # # # # #     """
# # # # # # #     System Administrator and Head Office Admin:
# # # # # # #         All warehouses.

# # # # # # #     Other active users:
# # # # # # #         Their assigned physical warehouse only.
# # # # # # #     """

# # # # # # #     if user.is_superuser:
# # # # # # #         return [value for value, label in WAREHOUSE_CHOICES]

# # # # # # #     profile = _profile(user)

# # # # # # #     if not profile:
# # # # # # #         return []

# # # # # # #     if profile.role in ADMIN_ROLES:
# # # # # # #         return [value for value, label in WAREHOUSE_CHOICES]

# # # # # # #     physical_warehouses = [
# # # # # # #         value for value, label in WAREHOUSE_CHOICES
# # # # # # #     ]

# # # # # # #     if profile.location in physical_warehouses:
# # # # # # #         return [profile.location]

# # # # # # #     return []


# # # # # # # def _require_active_user(user):
# # # # # # #     if user.is_superuser:
# # # # # # #         return

# # # # # # #     if not _profile(user):
# # # # # # #         raise PermissionDenied(
# # # # # # #             "Your account is inactive or your user profile is missing."
# # # # # # #         )


# # # # # # # def _require_product_edit(user):
# # # # # # #     _require_active_user(user)

# # # # # # #     if user.is_superuser:
# # # # # # #         return

# # # # # # #     profile = _profile(user)

# # # # # # #     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
# # # # # # #         raise PermissionDenied(
# # # # # # #             "You do not have permission to manage Product Master."
# # # # # # #         )


# # # # # # # def _visible_products(user):
# # # # # # #     """
# # # # # # #     Return only products available to the user's warehouse.
# # # # # # #     Admin users can see all products.
# # # # # # #     """

# # # # # # #     _require_active_user(user)

# # # # # # #     if user.is_superuser:
# # # # # # #         return Product.objects.all()

# # # # # # #     profile = _profile(user)

# # # # # # #     if profile and profile.role in ADMIN_ROLES:
# # # # # # #         return Product.objects.all()

# # # # # # #     allowed = _allowed_warehouses(user)

# # # # # # #     if not allowed:
# # # # # # #         return Product.objects.none()

# # # # # # #     return Product.objects.filter(
# # # # # # #         Q(warehouse__in=allowed)
# # # # # # #         | Q(warehouse_stocks__warehouse__in=allowed)
# # # # # # #     ).distinct()


# # # # # # # # --------------------------------------------------
# # # # # # # # WAREHOUSE STOCK SYNCHRONIZATION
# # # # # # # # --------------------------------------------------

# # # # # # # def _sync_warehouse_stock(product):
# # # # # # #     """
# # # # # # #     Create or update the Product's default warehouse stock record.

# # # # # # #     Important:
# # # # # # #     - Opening stock is copied only when the stock record is first created.
# # # # # # #     - Existing opening stock is not overwritten after ledger movements.
# # # # # # #     - Minimum and reorder levels can be updated.
# # # # # # #     """

# # # # # # #     warehouse = product.warehouse

# # # # # # #     if not warehouse:
# # # # # # #         return

# # # # # # #     stock, created = WarehouseStock.objects.get_or_create(
# # # # # # #         product=product,
# # # # # # #         warehouse=warehouse,
# # # # # # #         defaults={
# # # # # # #             "opening_stock": product.opening_stock or Decimal("0"),
# # # # # # #             "minimum_stock": product.minimum_stock or Decimal("0"),
# # # # # # #             "reorder_quantity": product.reorder_quantity or Decimal("0"),
# # # # # # #         },
# # # # # # #     )

# # # # # # #     if created:
# # # # # # #         return

# # # # # # #     stock.minimum_stock = (
# # # # # # #         product.minimum_stock or Decimal("0")
# # # # # # #     )

# # # # # # #     stock.reorder_quantity = (
# # # # # # #         product.reorder_quantity or Decimal("0")
# # # # # # #     )

# # # # # # #     # Never overwrite the opening balance once movements exist.
# # # # # # #     if not stock.movements.exists():
# # # # # # #         stock.opening_stock = (
# # # # # # #             product.opening_stock or Decimal("0")
# # # # # # #         )

# # # # # # #     stock.save(
# # # # # # #         update_fields=[
# # # # # # #             "minimum_stock",
# # # # # # #             "reorder_quantity",
# # # # # # #             "opening_stock",
# # # # # # #             "updated_at",
# # # # # # #         ]
# # # # # # #     )


# # # # # # # # --------------------------------------------------
# # # # # # # # PRODUCT LIST
# # # # # # # # --------------------------------------------------

# # # # # # # @login_required
# # # # # # # def product_list(request):

# # # # # # #     _require_active_user(request.user)

# # # # # # #     query = request.GET.get("q", "").strip()

# # # # # # #     core_group = request.GET.get("core_group", "").strip()
# # # # # # #     brand = request.GET.get("brand", "").strip()
# # # # # # #     grade = request.GET.get("grade", "").strip()
# # # # # # #     condition = request.GET.get("condition", "").strip()
# # # # # # #     form_value = request.GET.get("form", "").strip()
# # # # # # #     colour = request.GET.get("colour", "").strip()
# # # # # # #     warehouse = request.GET.get("warehouse", "").strip()
# # # # # # #     status = request.GET.get("status", "").strip()

# # # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # # #     products = _visible_products(
# # # # # # #         request.user
# # # # # # #     ).prefetch_related(
# # # # # # #         Prefetch(
# # # # # # #             "warehouse_stocks",
# # # # # # #             queryset=WarehouseStock.objects.filter(
# # # # # # #                 warehouse__in=allowed
# # # # # # #             ),
# # # # # # #             to_attr="visible_warehouse_stocks",
# # # # # # #         )
# # # # # # #     )

# # # # # # #     if query:
# # # # # # #         products = products.filter(
# # # # # # #             Q(code__icontains=query)
# # # # # # #             | Q(name__icontains=query)
# # # # # # #             | Q(core_group__icontains=query)
# # # # # # #             | Q(brand__icontains=query)
# # # # # # #             | Q(manufacturer__icontains=query)
# # # # # # #             | Q(grade__icontains=query)
# # # # # # #             | Q(condition__icontains=query)
# # # # # # #             | Q(form__icontains=query)
# # # # # # #             | Q(colour__icontains=query)
# # # # # # #             | Q(batch_lot_number__icontains=query)
# # # # # # #         )

# # # # # # #     if core_group:
# # # # # # #         products = products.filter(core_group=core_group)

# # # # # # #     if brand:
# # # # # # #         products = products.filter(brand=brand)

# # # # # # #     if grade:
# # # # # # #         products = products.filter(grade=grade)

# # # # # # #     if condition:
# # # # # # #         products = products.filter(condition=condition)

# # # # # # #     if form_value:
# # # # # # #         products = products.filter(form=form_value)

# # # # # # #     if colour:
# # # # # # #         products = products.filter(colour=colour)

# # # # # # #     if warehouse:
# # # # # # #         if warehouse in allowed:
# # # # # # #             products = products.filter(
# # # # # # #                 Q(warehouse=warehouse)
# # # # # # #                 | Q(warehouse_stocks__warehouse=warehouse)
# # # # # # #             ).distinct()
# # # # # # #         else:
# # # # # # #             products = products.none()

# # # # # # #     if status:
# # # # # # #         products = products.filter(status=status)

# # # # # # #     products = products.order_by("code")

# # # # # # #     visible = _visible_products(request.user)

# # # # # # #     profile = _profile(request.user)

# # # # # # #     can_edit_products = (
# # # # # # #         request.user.is_superuser
# # # # # # #         or (
# # # # # # #             profile
# # # # # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # # # # #         )
# # # # # # #     )

# # # # # # #     context = {
# # # # # # #         "products": products,
# # # # # # #         "query": query,

# # # # # # #         # Filter dropdown data
# # # # # # #         "core_groups": (
# # # # # # #             visible.exclude(core_group="")
# # # # # # #             .values_list("core_group", flat=True)
# # # # # # #             .distinct()
# # # # # # #             .order_by("core_group")
# # # # # # #         ),

# # # # # # #         "brands": (
# # # # # # #             visible.exclude(brand="")
# # # # # # #             .values_list("brand", flat=True)
# # # # # # #             .distinct()
# # # # # # #             .order_by("brand")
# # # # # # #         ),

# # # # # # #         "grades": (
# # # # # # #             visible.exclude(grade="")
# # # # # # #             .values_list("grade", flat=True)
# # # # # # #             .distinct()
# # # # # # #             .order_by("grade")
# # # # # # #         ),

# # # # # # #         "colours": (
# # # # # # #             visible.exclude(colour="")
# # # # # # #             .values_list("colour", flat=True)
# # # # # # #             .distinct()
# # # # # # #             .order_by("colour")
# # # # # # #         ),

# # # # # # #         "condition_choices": Product.CONDITION_CHOICES,
# # # # # # #         "form_choices": Product.FORM_CHOICES,

# # # # # # #         "warehouse_choices": [
# # # # # # #             (value, label)
# # # # # # #             for value, label in WAREHOUSE_CHOICES
# # # # # # #             if value in allowed
# # # # # # #         ],

# # # # # # #         "status_choices": Product.STATUS_CHOICES,

# # # # # # #         # Selected filter values
# # # # # # #         "selected_core_group": core_group,
# # # # # # #         "selected_brand": brand,
# # # # # # #         "selected_grade": grade,
# # # # # # #         "selected_condition": condition,
# # # # # # #         "selected_form": form_value,
# # # # # # #         "selected_colour": colour,
# # # # # # #         "selected_warehouse": warehouse,
# # # # # # #         "selected_status": status,

# # # # # # #         "can_edit_products": can_edit_products,
# # # # # # #     }

# # # # # # #     return render(
# # # # # # #         request,
# # # # # # #         "products/product_list.html",
# # # # # # #         context,
# # # # # # #     )


# # # # # # # # --------------------------------------------------
# # # # # # # # CREATE PRODUCT
# # # # # # # # --------------------------------------------------

# # # # # # # @login_required
# # # # # # # def product_create(request):

# # # # # # #     _require_product_edit(request.user)

# # # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # # #     initial_data = {
# # # # # # #         "condition": "Virgin",
# # # # # # #         "form": "Pellets / Granules",
# # # # # # #         "status": "Active",
# # # # # # #         "base_uom": "KG",
# # # # # # #         "opening_stock": 0,
# # # # # # #         "minimum_stock": 0,
# # # # # # #         "reorder_quantity": 0,
# # # # # # #         "available_to_sell": 0,
# # # # # # #         "batch_tracking": True,
# # # # # # #         "qc_required": True,
# # # # # # #     }

# # # # # # #     if len(allowed) == 1:
# # # # # # #         initial_data["warehouse"] = allowed[0]

# # # # # # #     form = ProductForm(
# # # # # # #         request.POST or None,
# # # # # # #         allowed_warehouses=allowed,
# # # # # # #         initial=initial_data,
# # # # # # #     )

# # # # # # #     if request.method == "POST" and form.is_valid():

# # # # # # #         with transaction.atomic():

# # # # # # #             product = form.save()

# # # # # # #             _sync_warehouse_stock(product)

# # # # # # #         messages.success(
# # # # # # #             request,
# # # # # # #             f"Product {product.code} created successfully.",
# # # # # # #         )

# # # # # # #         return redirect(
# # # # # # #             "product_detail",
# # # # # # #             pk=product.pk,
# # # # # # #         )

# # # # # # #     return render(
# # # # # # #         request,
# # # # # # #         "products/product_form.html",
# # # # # # #         {
# # # # # # #             "form": form,
# # # # # # #             "page_title": "Add Product",
# # # # # # #             "is_edit": False,
# # # # # # #         },
# # # # # # #     )


# # # # # # # # --------------------------------------------------
# # # # # # # # EDIT PRODUCT
# # # # # # # # --------------------------------------------------

# # # # # # # @login_required
# # # # # # # def product_edit(request, pk):

# # # # # # #     _require_product_edit(request.user)

# # # # # # #     product = get_object_or_404(
# # # # # # #         _visible_products(request.user),
# # # # # # #         pk=pk,
# # # # # # #     )

# # # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # # #     form = ProductForm(
# # # # # # #         request.POST or None,
# # # # # # #         instance=product,
# # # # # # #         allowed_warehouses=allowed,
# # # # # # #     )

# # # # # # #     if request.method == "POST" and form.is_valid():

# # # # # # #         with transaction.atomic():

# # # # # # #             product = form.save()

# # # # # # #             _sync_warehouse_stock(product)

# # # # # # #         messages.success(
# # # # # # #             request,
# # # # # # #             f"Product {product.code} updated successfully.",
# # # # # # #         )

# # # # # # #         return redirect(
# # # # # # #             "product_detail",
# # # # # # #             pk=product.pk,
# # # # # # #         )

# # # # # # #     return render(
# # # # # # #         request,
# # # # # # #         "products/product_form.html",
# # # # # # #         {
# # # # # # #             "form": form,
# # # # # # #             "product": product,
# # # # # # #             "page_title": f"Edit {product.code}",
# # # # # # #             "is_edit": True,
# # # # # # #         },
# # # # # # #     )


# # # # # # # # --------------------------------------------------
# # # # # # # # PRODUCT DETAIL
# # # # # # # # --------------------------------------------------

# # # # # # # @login_required
# # # # # # # def product_detail(request, pk):

# # # # # # #     product = get_object_or_404(
# # # # # # #         _visible_products(request.user),
# # # # # # #         pk=pk,
# # # # # # #     )

# # # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # # #     stock_rows = (
# # # # # # #         product.warehouse_stocks
# # # # # # #         .filter(warehouse__in=allowed)
# # # # # # #         .order_by("warehouse")
# # # # # # #     )

# # # # # # #     profile = _profile(request.user)

# # # # # # #     can_edit_products = (
# # # # # # #         request.user.is_superuser
# # # # # # #         or (
# # # # # # #             profile
# # # # # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # # # # #         )
# # # # # # #     )

# # # # # # #     return render(
# # # # # # #         request,
# # # # # # #         "products/product_detail.html",
# # # # # # #         {
# # # # # # #             "product": product,
# # # # # # #             "stock_rows": stock_rows,
# # # # # # #             "can_edit_products": can_edit_products,
# # # # # # #         },
# # # # # # #     )


# # # # # # # # --------------------------------------------------
# # # # # # # # DELETE PRODUCT
# # # # # # # # --------------------------------------------------

# # # # # # # @login_required
# # # # # # # def product_delete(request, pk):

# # # # # # #     _require_product_edit(request.user)

# # # # # # #     product = get_object_or_404(
# # # # # # #         _visible_products(request.user),
# # # # # # #         pk=pk,
# # # # # # #     )

# # # # # # #     if request.method == "POST":

# # # # # # #         code = product.code

# # # # # # #         try:
# # # # # # #             product.delete()

# # # # # # #             messages.success(
# # # # # # #                 request,
# # # # # # #                 f"Product {code} deleted successfully.",
# # # # # # #             )

# # # # # # #         except ProtectedError:

# # # # # # #             messages.error(
# # # # # # #                 request,
# # # # # # #                 (
# # # # # # #                     "This product is linked to stock or purchase "
# # # # # # #                     "records and cannot be deleted."
# # # # # # #                 ),
# # # # # # #             )

# # # # # # #         return redirect("product_list")

# # # # # # #     return render(
# # # # # # #         request,
# # # # # # #         "products/product_confirm_delete.html",
# # # # # # #         {
# # # # # # #             "product": product,
# # # # # # #         },
# # # # # # #     )




















# # # # # # import re
# # # # # # from decimal import Decimal

# # # # # # from django.contrib import messages
# # # # # # from django.contrib.auth.decorators import login_required
# # # # # # from django.core.exceptions import PermissionDenied
# # # # # # from django.db import transaction
# # # # # # from django.db.models import Q, Prefetch
# # # # # # from django.db.models.deletion import ProtectedError
# # # # # # from django.shortcuts import get_object_or_404, redirect, render

# # # # # # from .forms import ProductForm
# # # # # # from .models import Product, WarehouseStock


# # # # # # ADMIN_ROLES = {
# # # # # #     "SYSTEM_ADMIN",
# # # # # #     "HEAD_OFFICE_ADMIN",
# # # # # # }

# # # # # # PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
# # # # # #     "PURCHASE_MANAGER",
# # # # # # }

# # # # # # WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES

# # # # # # WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

# # # # # # STOCK_STATUS_CHOICES = [
# # # # # #     ("IN_STOCK", "In Stock"),
# # # # # #     ("LOW_STOCK", "Low Stock"),
# # # # # #     ("OUT_OF_STOCK", "Out of Stock"),
# # # # # # ]


# # # # # # # ==================================================
# # # # # # # USER AND PERMISSION HELPERS
# # # # # # # ==================================================

# # # # # # def _profile(user):

# # # # # #     try:
# # # # # #         profile = user.profile

# # # # # #         if profile.is_active:
# # # # # #             return profile

# # # # # #     except Exception:
# # # # # #         pass

# # # # # #     return None


# # # # # # def _allowed_warehouses(user):

# # # # # #     if user.is_superuser:
# # # # # #         return [
# # # # # #             value for value, label in WAREHOUSE_CHOICES
# # # # # #         ]

# # # # # #     profile = _profile(user)

# # # # # #     if not profile:
# # # # # #         return []

# # # # # #     if profile.role in ADMIN_ROLES:
# # # # # #         return [
# # # # # #             value for value, label in WAREHOUSE_CHOICES
# # # # # #         ]

# # # # # #     physical_warehouses = [
# # # # # #         value for value, label in WAREHOUSE_CHOICES
# # # # # #     ]

# # # # # #     if profile.location in physical_warehouses:
# # # # # #         return [profile.location]

# # # # # #     return []


# # # # # # def _require_active_user(user):

# # # # # #     if user.is_superuser:
# # # # # #         return

# # # # # #     if not _profile(user):
# # # # # #         raise PermissionDenied(
# # # # # #             "Your account is inactive or your user profile is missing."
# # # # # #         )


# # # # # # def _require_product_edit(user):

# # # # # #     _require_active_user(user)

# # # # # #     if user.is_superuser:
# # # # # #         return

# # # # # #     profile = _profile(user)

# # # # # #     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
# # # # # #         raise PermissionDenied(
# # # # # #             "You do not have permission to manage Product Master."
# # # # # #         )


# # # # # # def _visible_products(user):

# # # # # #     _require_active_user(user)

# # # # # #     if user.is_superuser:
# # # # # #         return Product.objects.all()

# # # # # #     profile = _profile(user)

# # # # # #     if profile and profile.role in ADMIN_ROLES:
# # # # # #         return Product.objects.all()

# # # # # #     allowed = _allowed_warehouses(user)

# # # # # #     if not allowed:
# # # # # #         return Product.objects.none()

# # # # # #     return Product.objects.filter(
# # # # # #         Q(warehouse__in=allowed)
# # # # # #         | Q(warehouse_stocks__warehouse__in=allowed)
# # # # # #     ).distinct()


# # # # # # # ==================================================
# # # # # # # AUTOMATIC AVG PRODUCT CODE
# # # # # # # ==================================================

# # # # # # def _generate_product_code():

# # # # # #     """
# # # # # #     Generate sequential AVG product codes.

# # # # # #     Examples:
# # # # # #         AVG-000001
# # # # # #         AVG-000002
# # # # # #         AVG-000003

# # # # # #     Existing product codes are not changed.
# # # # # #     """

# # # # # #     prefix = "AVG-"

# # # # # #     existing_codes = Product.objects.filter(
# # # # # #         code__startswith=prefix
# # # # # #     ).values_list(
# # # # # #         "code",
# # # # # #         flat=True,
# # # # # #     )

# # # # # #     highest_number = 0

# # # # # #     for code in existing_codes:

# # # # # #         match = re.fullmatch(
# # # # # #             r"AVG-(\d+)",
# # # # # #             code,
# # # # # #             flags=re.IGNORECASE,
# # # # # #         )

# # # # # #         if match:
# # # # # #             number = int(match.group(1))
# # # # # #             highest_number = max(highest_number, number)

# # # # # #     next_number = highest_number + 1

# # # # # #     return f"{prefix}{next_number:06d}"


# # # # # # # ==================================================
# # # # # # # STOCK CALCULATION
# # # # # # # ==================================================

# # # # # # def _get_stock_summary(stock_rows):

# # # # # #     total_current = Decimal("0")
# # # # # #     total_available = Decimal("0")
# # # # # #     total_minimum = Decimal("0")

# # # # # #     for stock in stock_rows:

# # # # # #         movements = getattr(
# # # # # #             stock,
# # # # # #             "list_movements",
# # # # # #             None,
# # # # # #         )

# # # # # #         if movements is not None:

# # # # # #             received = sum(
# # # # # #                 (
# # # # # #                     movement.quantity
# # # # # #                     for movement in movements
# # # # # #                     if movement.movement_type in (
# # # # # #                         "PURCHASE_RECEIPT",
# # # # # #                         "ADJUSTMENT_IN",
# # # # # #                         "TRANSFER_IN",
# # # # # #                     )
# # # # # #                 ),
# # # # # #                 Decimal("0"),
# # # # # #             )

# # # # # #             issued = sum(
# # # # # #                 (
# # # # # #                     movement.quantity
# # # # # #                     for movement in movements
# # # # # #                     if movement.movement_type in (
# # # # # #                         "SALES_ISSUE",
# # # # # #                         "ADJUSTMENT_OUT",
# # # # # #                         "TRANSFER_OUT",
# # # # # #                     )
# # # # # #                 ),
# # # # # #                 Decimal("0"),
# # # # # #             )

# # # # # #             current = (
# # # # # #                 stock.opening_stock
# # # # # #                 + received
# # # # # #                 - issued
# # # # # #             )

# # # # # #             available = max(
# # # # # #                 current
# # # # # #                 - stock.reserved_quantity
# # # # # #                 - stock.qc_hold_quantity,
# # # # # #                 Decimal("0"),
# # # # # #             )

# # # # # #         else:

# # # # # #             current = stock.current_stock
# # # # # #             available = stock.available_to_sell

# # # # # #         total_current += current
# # # # # #         total_available += available
# # # # # #         total_minimum += stock.minimum_stock

# # # # # #     if total_available <= 0:
# # # # # #         stock_status = "OUT_OF_STOCK"

# # # # # #     elif total_available <= total_minimum:
# # # # # #         stock_status = "LOW_STOCK"

# # # # # #     else:
# # # # # #         stock_status = "IN_STOCK"

# # # # # #     return {
# # # # # #         "current_stock": total_current,
# # # # # #         "available_stock": total_available,
# # # # # #         "minimum_stock": total_minimum,
# # # # # #         "stock_status": stock_status,
# # # # # #     }


# # # # # # # ==================================================
# # # # # # # WAREHOUSE STOCK SYNCHRONIZATION
# # # # # # # ==================================================

# # # # # # def _sync_warehouse_stock(product):

# # # # # #     warehouse = product.warehouse

# # # # # #     if not warehouse:
# # # # # #         return

# # # # # #     stock, created = WarehouseStock.objects.get_or_create(
# # # # # #         product=product,
# # # # # #         warehouse=warehouse,
# # # # # #         defaults={
# # # # # #             "opening_stock": (
# # # # # #                 product.opening_stock or Decimal("0")
# # # # # #             ),
# # # # # #             "minimum_stock": (
# # # # # #                 product.minimum_stock or Decimal("0")
# # # # # #             ),
# # # # # #             "reorder_quantity": (
# # # # # #                 product.reorder_quantity or Decimal("0")
# # # # # #             ),
# # # # # #         },
# # # # # #     )

# # # # # #     if created:
# # # # # #         return

# # # # # #     stock.minimum_stock = (
# # # # # #         product.minimum_stock or Decimal("0")
# # # # # #     )

# # # # # #     stock.reorder_quantity = (
# # # # # #         product.reorder_quantity or Decimal("0")
# # # # # #     )

# # # # # #     # Do not overwrite opening stock after ledger movements.
# # # # # #     if not stock.movements.exists():

# # # # # #         stock.opening_stock = (
# # # # # #             product.opening_stock or Decimal("0")
# # # # # #         )

# # # # # #     stock.save(
# # # # # #         update_fields=[
# # # # # #             "minimum_stock",
# # # # # #             "reorder_quantity",
# # # # # #             "opening_stock",
# # # # # #             "updated_at",
# # # # # #         ]
# # # # # #     )


# # # # # # # ==================================================
# # # # # # # PRODUCT LIST
# # # # # # # ==================================================

# # # # # # @login_required
# # # # # # def product_list(request):

# # # # # #     _require_active_user(request.user)

# # # # # #     query = request.GET.get("q", "").strip()

# # # # # #     material_type = request.GET.get(
# # # # # #         "material_type", ""
# # # # # #     ).strip()

# # # # # #     stock_status = request.GET.get(
# # # # # #         "stock_status", ""
# # # # # #     ).strip()

# # # # # #     core_group = request.GET.get("core_group", "").strip()
# # # # # #     brand = request.GET.get("brand", "").strip()
# # # # # #     grade = request.GET.get("grade", "").strip()
# # # # # #     condition = request.GET.get("condition", "").strip()
# # # # # #     form_value = request.GET.get("form", "").strip()
# # # # # #     colour = request.GET.get("colour", "").strip()
# # # # # #     warehouse = request.GET.get("warehouse", "").strip()
# # # # # #     status = request.GET.get("status", "").strip()

# # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # #     visible = _visible_products(request.user)

# # # # # #     # Prefetch only stock belonging to allowed warehouses.
# # # # # #     stock_queryset = WarehouseStock.objects.filter(
# # # # # #         warehouse__in=allowed
# # # # # #     ).prefetch_related(
# # # # # #         Prefetch(
# # # # # #             "movements",
# # # # # #             to_attr="list_movements",
# # # # # #         )
# # # # # #     )

# # # # # #     products = visible.prefetch_related(
# # # # # #         Prefetch(
# # # # # #             "warehouse_stocks",
# # # # # #             queryset=stock_queryset,
# # # # # #             to_attr="visible_warehouse_stocks",
# # # # # #         )
# # # # # #     )

# # # # # #     # Search.
# # # # # #     if query:

# # # # # #         products = products.filter(
# # # # # #             Q(code__icontains=query)
# # # # # #             | Q(name__icontains=query)
# # # # # #             | Q(material_type__icontains=query)
# # # # # #             | Q(core_group__icontains=query)
# # # # # #             | Q(brand__icontains=query)
# # # # # #             | Q(manufacturer__icontains=query)
# # # # # #             | Q(grade__icontains=query)
# # # # # #             | Q(condition__icontains=query)
# # # # # #             | Q(form__icontains=query)
# # # # # #             | Q(colour__icontains=query)
# # # # # #             | Q(batch_lot_number__icontains=query)
# # # # # #         )

# # # # # #     # Product filters.
# # # # # #     if material_type:
# # # # # #         products = products.filter(
# # # # # #             material_type=material_type
# # # # # #         )

# # # # # #     if core_group:
# # # # # #         products = products.filter(
# # # # # #             core_group=core_group
# # # # # #         )

# # # # # #     if brand:
# # # # # #         products = products.filter(
# # # # # #             brand=brand
# # # # # #         )

# # # # # #     if grade:
# # # # # #         products = products.filter(
# # # # # #             grade=grade
# # # # # #         )

# # # # # #     if condition:
# # # # # #         products = products.filter(
# # # # # #             condition=condition
# # # # # #         )

# # # # # #     if form_value:
# # # # # #         products = products.filter(
# # # # # #             form=form_value
# # # # # #         )

# # # # # #     if colour:
# # # # # #         products = products.filter(
# # # # # #             colour=colour
# # # # # #         )

# # # # # #     if warehouse:

# # # # # #         if warehouse in allowed:

# # # # # #             products = products.filter(
# # # # # #                 Q(warehouse=warehouse)
# # # # # #                 | Q(warehouse_stocks__warehouse=warehouse)
# # # # # #             ).distinct()

# # # # # #         else:
# # # # # #             products = products.none()

# # # # # #     if status:
# # # # # #         products = products.filter(
# # # # # #             status=status
# # # # # #         )

# # # # # #     products = products.order_by("code").distinct()

# # # # # #     product_rows = []

# # # # # #     for product in products:

# # # # # #         stock_rows = list(
# # # # # #             getattr(
# # # # # #                 product,
# # # # # #                 "visible_warehouse_stocks",
# # # # # #                 [],
# # # # # #             )
# # # # # #         )

# # # # # #         # If one warehouse is selected, show its balance only.
# # # # # #         if warehouse:

# # # # # #             stock_rows = [
# # # # # #                 stock
# # # # # #                 for stock in stock_rows
# # # # # #                 if stock.warehouse == warehouse
# # # # # #             ]

# # # # # #         stock_summary = _get_stock_summary(stock_rows)

# # # # # #         product.current_stock_display = (
# # # # # #             stock_summary["current_stock"]
# # # # # #         )

# # # # # #         product.available_stock_display = (
# # # # # #             stock_summary["available_stock"]
# # # # # #         )

# # # # # #         product.minimum_stock_display = (
# # # # # #             stock_summary["minimum_stock"]
# # # # # #         )

# # # # # #         product.calculated_stock_status = (
# # # # # #             stock_summary["stock_status"]
# # # # # #         )

# # # # # #         # Display warehouse corresponding to the stock calculation.
# # # # # #         if warehouse:

# # # # # #             product.list_warehouse_display = (
# # # # # #                 WAREHOUSE_LABELS.get(warehouse, warehouse)
# # # # # #             )

# # # # # #         elif len(stock_rows) == 1:

# # # # # #             product.list_warehouse_display = (
# # # # # #                 WAREHOUSE_LABELS.get(
# # # # # #                     stock_rows[0].warehouse,
# # # # # #                     stock_rows[0].warehouse,
# # # # # #                 )
# # # # # #             )

# # # # # #         elif len(stock_rows) > 1:

# # # # # #             product.list_warehouse_display = "Multiple Warehouses"

# # # # # #         else:

# # # # # #             product.list_warehouse_display = (
# # # # # #                 product.get_warehouse_display()
# # # # # #             )

# # # # # #         # Apply stock status filter after ledger calculation.
# # # # # #         if (
# # # # # #             stock_status
# # # # # #             and product.calculated_stock_status != stock_status
# # # # # #         ):
# # # # # #             continue

# # # # # #         product_rows.append(product)

# # # # # #     # Summary counts.
# # # # # #     active_count = sum(
# # # # # #         1 for product in product_rows
# # # # # #         if product.status == "Active"
# # # # # #     )

# # # # # #     inactive_count = sum(
# # # # # #         1 for product in product_rows
# # # # # #         if product.status == "Inactive"
# # # # # #     )

# # # # # #     profile = _profile(request.user)

# # # # # #     can_edit_products = (
# # # # # #         request.user.is_superuser
# # # # # #         or (
# # # # # #             profile
# # # # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # # # #         )
# # # # # #     )

# # # # # #     context = {
# # # # # #         "products": product_rows,
# # # # # #         "query": query,

# # # # # #         "active_count": active_count,
# # # # # #         "inactive_count": inactive_count,

# # # # # #         "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
# # # # # #         "stock_status_choices": STOCK_STATUS_CHOICES,

# # # # # #         "core_groups": (
# # # # # #             visible.exclude(core_group="")
# # # # # #             .values_list(
# # # # # #                 "core_group",
# # # # # #                 flat=True,
# # # # # #             )
# # # # # #             .distinct()
# # # # # #             .order_by("core_group")
# # # # # #         ),

# # # # # #         "brands": (
# # # # # #             visible.exclude(brand="")
# # # # # #             .values_list(
# # # # # #                 "brand",
# # # # # #                 flat=True,
# # # # # #             )
# # # # # #             .distinct()
# # # # # #             .order_by("brand")
# # # # # #         ),

# # # # # #         "grades": (
# # # # # #             visible.exclude(grade="")
# # # # # #             .values_list(
# # # # # #                 "grade",
# # # # # #                 flat=True,
# # # # # #             )
# # # # # #             .distinct()
# # # # # #             .order_by("grade")
# # # # # #         ),

# # # # # #         "colours": (
# # # # # #             visible.exclude(colour="")
# # # # # #             .values_list(
# # # # # #                 "colour",
# # # # # #                 flat=True,
# # # # # #             )
# # # # # #             .distinct()
# # # # # #             .order_by("colour")
# # # # # #         ),

# # # # # #         "condition_choices": Product.CONDITION_CHOICES,
# # # # # #         "form_choices": Product.FORM_CHOICES,

# # # # # #         "warehouse_choices": [
# # # # # #             (value, label)
# # # # # #             for value, label in WAREHOUSE_CHOICES
# # # # # #             if value in allowed
# # # # # #         ],

# # # # # #         "status_choices": Product.STATUS_CHOICES,

# # # # # #         "selected_material_type": material_type,
# # # # # #         "selected_stock_status": stock_status,
# # # # # #         "selected_core_group": core_group,
# # # # # #         "selected_brand": brand,
# # # # # #         "selected_grade": grade,
# # # # # #         "selected_condition": condition,
# # # # # #         "selected_form": form_value,
# # # # # #         "selected_colour": colour,
# # # # # #         "selected_warehouse": warehouse,
# # # # # #         "selected_status": status,

# # # # # #         "can_edit_products": can_edit_products,
# # # # # #     }

# # # # # #     return render(
# # # # # #         request,
# # # # # #         "products/product_list.html",
# # # # # #         context,
# # # # # #     )


# # # # # # # ==================================================
# # # # # # # CREATE PRODUCT
# # # # # # # ==================================================

# # # # # # @login_required
# # # # # # def product_create(request):

# # # # # #     _require_product_edit(request.user)

# # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # #     initial_data = {
# # # # # #         "condition": "Virgin",
# # # # # #         "form": "Pellets / Granules",
# # # # # #         "status": "Active",
# # # # # #         "base_uom": "KG",
# # # # # #         "opening_stock": 0,
# # # # # #         "minimum_stock": 0,
# # # # # #         "reorder_quantity": 0,
# # # # # #         "batch_tracking": True,
# # # # # #         "qc_required": True,
# # # # # #     }

# # # # # #     if len(allowed) == 1:
# # # # # #         initial_data["warehouse"] = allowed[0]

# # # # # #     form = ProductForm(
# # # # # #         request.POST or None,
# # # # # #         allowed_warehouses=allowed,
# # # # # #         initial=initial_data,
# # # # # #     )

# # # # # #     if request.method == "POST" and form.is_valid():

# # # # # #         with transaction.atomic():

# # # # # #             product = form.save(commit=False)

# # # # # #             # Automatically generate the next AVG code.
# # # # # #             product.code = _generate_product_code()

# # # # # #             product.save()

# # # # # #             form.save_m2m()

# # # # # #             _sync_warehouse_stock(product)

# # # # # #         messages.success(
# # # # # #             request,
# # # # # #             f"Product {product.code} created successfully.",
# # # # # #         )

# # # # # #         return redirect(
# # # # # #             "product_detail",
# # # # # #             pk=product.pk,
# # # # # #         )

# # # # # #     return render(
# # # # # #         request,
# # # # # #         "products/product_form.html",
# # # # # #         {
# # # # # #             "form": form,
# # # # # #             "page_title": "Add Product",
# # # # # #             "is_edit": False,
# # # # # #         },
# # # # # #     )


# # # # # # # ==================================================
# # # # # # # EDIT PRODUCT
# # # # # # # ==================================================

# # # # # # @login_required
# # # # # # def product_edit(request, pk):

# # # # # #     _require_product_edit(request.user)

# # # # # #     product = get_object_or_404(
# # # # # #         _visible_products(request.user),
# # # # # #         pk=pk,
# # # # # #     )

# # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # #     form = ProductForm(
# # # # # #         request.POST or None,
# # # # # #         instance=product,
# # # # # #         allowed_warehouses=allowed,
# # # # # #     )

# # # # # #     if request.method == "POST" and form.is_valid():

# # # # # #         with transaction.atomic():

# # # # # #             product = form.save()

# # # # # #             # Existing product code remains unchanged.
# # # # # #             _sync_warehouse_stock(product)

# # # # # #         messages.success(
# # # # # #             request,
# # # # # #             f"Product {product.code} updated successfully.",
# # # # # #         )

# # # # # #         return redirect(
# # # # # #             "product_detail",
# # # # # #             pk=product.pk,
# # # # # #         )

# # # # # #     return render(
# # # # # #         request,
# # # # # #         "products/product_form.html",
# # # # # #         {
# # # # # #             "form": form,
# # # # # #             "product": product,
# # # # # #             "page_title": f"Edit {product.code}",
# # # # # #             "is_edit": True,
# # # # # #         },
# # # # # #     )


# # # # # # # ==================================================
# # # # # # # PRODUCT DETAIL
# # # # # # # ==================================================

# # # # # # @login_required
# # # # # # def product_detail(request, pk):

# # # # # #     _require_active_user(request.user)

# # # # # #     product = get_object_or_404(
# # # # # #         _visible_products(request.user),
# # # # # #         pk=pk,
# # # # # #     )

# # # # # #     allowed = _allowed_warehouses(request.user)

# # # # # #     stock_rows = (
# # # # # #         product.warehouse_stocks
# # # # # #         .filter(warehouse__in=allowed)
# # # # # #         .order_by("warehouse")
# # # # # #     )

# # # # # #     profile = _profile(request.user)

# # # # # #     can_edit_products = (
# # # # # #         request.user.is_superuser
# # # # # #         or (
# # # # # #             profile
# # # # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # # # #         )
# # # # # #     )

# # # # # #     return render(
# # # # # #         request,
# # # # # #         "products/product_detail.html",
# # # # # #         {
# # # # # #             "product": product,
# # # # # #             "stock_rows": stock_rows,
# # # # # #             "can_edit_products": can_edit_products,
# # # # # #         },
# # # # # #     )


# # # # # # # ==================================================
# # # # # # # DELETE PRODUCT
# # # # # # # ==================================================

# # # # # # @login_required
# # # # # # def product_delete(request, pk):

# # # # # #     _require_product_edit(request.user)

# # # # # #     product = get_object_or_404(
# # # # # #         _visible_products(request.user),
# # # # # #         pk=pk,
# # # # # #     )

# # # # # #     if request.method == "POST":

# # # # # #         code = product.code

# # # # # #         try:

# # # # # #             product.delete()

# # # # # #             messages.success(
# # # # # #                 request,
# # # # # #                 f"Product {code} deleted successfully.",
# # # # # #             )

# # # # # #         except ProtectedError:

# # # # # #             messages.error(
# # # # # #                 request,
# # # # # #                 (
# # # # # #                     "This product is linked to stock or purchase "
# # # # # #                     "records and cannot be deleted."
# # # # # #                 ),
# # # # # #             )

# # # # # #         return redirect("product_list")

# # # # # #     return render(
# # # # # #         request,
# # # # # #         "products/product_confirm_delete.html",
# # # # # #         {
# # # # # #             "product": product,
# # # # # #         },
# # # # # #     )















# # # # # import logging
# # # # # import re
# # # # # from decimal import Decimal

# # # # # from django.contrib import messages
# # # # # from django.contrib.auth.decorators import login_required
# # # # # from django.core.exceptions import PermissionDenied
# # # # # from django.db import IntegrityError, transaction
# # # # # from django.db.models import Q, Prefetch
# # # # # from django.db.models.deletion import ProtectedError
# # # # # from django.shortcuts import get_object_or_404, redirect, render

# # # # # from .forms import ProductForm
# # # # # from .models import Product, WarehouseStock


# # # # # logger = logging.getLogger(__name__)


# # # # # # ==================================================
# # # # # # CONSTANTS
# # # # # # ==================================================

# # # # # ADMIN_ROLES = {
# # # # #     "SYSTEM_ADMIN",
# # # # #     "HEAD_OFFICE_ADMIN",
# # # # # }

# # # # # PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
# # # # #     "PURCHASE_MANAGER",
# # # # # }

# # # # # WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES
# # # # # WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

# # # # # STOCK_STATUS_CHOICES = [
# # # # #     ("IN_STOCK", "In Stock"),
# # # # #     ("LOW_STOCK", "Low Stock"),
# # # # #     ("OUT_OF_STOCK", "Out of Stock"),
# # # # # ]

# # # # # ZERO = Decimal("0")


# # # # # # ==================================================
# # # # # # USER AND PERMISSION HELPERS
# # # # # # ==================================================

# # # # # def _profile(user):
# # # # #     try:
# # # # #         profile = user.profile

# # # # #         if profile and profile.is_active:
# # # # #             return profile

# # # # #     except Exception:
# # # # #         return None

# # # # #     return None


# # # # # def _allowed_warehouses(user):

# # # # #     if user.is_superuser:
# # # # #         return [
# # # # #             value for value, label in WAREHOUSE_CHOICES
# # # # #         ]

# # # # #     profile = _profile(user)

# # # # #     if not profile:
# # # # #         return []

# # # # #     if profile.role in ADMIN_ROLES:
# # # # #         return [
# # # # #             value for value, label in WAREHOUSE_CHOICES
# # # # #         ]

# # # # #     physical_warehouses = [
# # # # #         value for value, label in WAREHOUSE_CHOICES
# # # # #     ]

# # # # #     if profile.location in physical_warehouses:
# # # # #         return [profile.location]

# # # # #     return []


# # # # # def _require_active_user(user):

# # # # #     if user.is_superuser:
# # # # #         return

# # # # #     if not _profile(user):
# # # # #         raise PermissionDenied(
# # # # #             "Your account is inactive or your user profile is missing."
# # # # #         )


# # # # # def _require_product_edit(user):

# # # # #     _require_active_user(user)

# # # # #     if user.is_superuser:
# # # # #         return

# # # # #     profile = _profile(user)

# # # # #     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
# # # # #         raise PermissionDenied(
# # # # #             "You do not have permission to manage Product Master."
# # # # #         )


# # # # # def _visible_products(user):

# # # # #     _require_active_user(user)

# # # # #     if user.is_superuser:
# # # # #         return Product.objects.all()

# # # # #     profile = _profile(user)

# # # # #     if profile and profile.role in ADMIN_ROLES:
# # # # #         return Product.objects.all()

# # # # #     allowed = _allowed_warehouses(user)

# # # # #     if not allowed:
# # # # #         return Product.objects.none()

# # # # #     return Product.objects.filter(
# # # # #         Q(warehouse__in=allowed)
# # # # #         | Q(warehouse_stocks__warehouse__in=allowed)
# # # # #     ).distinct()


# # # # # # ==================================================
# # # # # # AUTOMATIC AVG PRODUCT CODE
# # # # # # ==================================================

# # # # # def _generate_product_code():

# # # # #     """
# # # # #     Generate sequential AVG product codes.

# # # # #     Examples:
# # # # #         AVG-000001
# # # # #         AVG-000002
# # # # #         AVG-000003

# # # # #     Existing product codes are never changed.
# # # # #     """

# # # # #     prefix = "AVG-"

# # # # #     existing_codes = Product.objects.filter(
# # # # #         code__startswith=prefix
# # # # #     ).values_list(
# # # # #         "code",
# # # # #         flat=True,
# # # # #     )

# # # # #     highest_number = 0

# # # # #     for code in existing_codes:

# # # # #         match = re.fullmatch(
# # # # #             r"AVG-(\d+)",
# # # # #             code,
# # # # #             flags=re.IGNORECASE,
# # # # #         )

# # # # #         if match:
# # # # #             highest_number = max(
# # # # #                 highest_number,
# # # # #                 int(match.group(1)),
# # # # #             )

# # # # #     return f"{prefix}{highest_number + 1:06d}"


# # # # # # ==================================================
# # # # # # STOCK CALCULATION
# # # # # # ==================================================

# # # # # def _get_stock_summary(stock_rows):

# # # # #     total_current = ZERO
# # # # #     total_available = ZERO
# # # # #     total_minimum = ZERO

# # # # #     for stock in stock_rows:

# # # # #         movements = getattr(
# # # # #             stock,
# # # # #             "list_movements",
# # # # #             None,
# # # # #         )

# # # # #         if movements is not None:

# # # # #             received = sum(
# # # # #                 (
# # # # #                     movement.quantity
# # # # #                     for movement in movements
# # # # #                     if movement.movement_type in (
# # # # #                         "PURCHASE_RECEIPT",
# # # # #                         "ADJUSTMENT_IN",
# # # # #                         "TRANSFER_IN",
# # # # #                     )
# # # # #                 ),
# # # # #                 ZERO,
# # # # #             )

# # # # #             issued = sum(
# # # # #                 (
# # # # #                     movement.quantity
# # # # #                     for movement in movements
# # # # #                     if movement.movement_type in (
# # # # #                         "SALES_ISSUE",
# # # # #                         "ADJUSTMENT_OUT",
# # # # #                         "TRANSFER_OUT",
# # # # #                     )
# # # # #                 ),
# # # # #                 ZERO,
# # # # #             )

# # # # #             current = (
# # # # #                 stock.opening_stock
# # # # #                 + received
# # # # #                 - issued
# # # # #             )

# # # # #             available = max(
# # # # #                 current
# # # # #                 - stock.reserved_quantity
# # # # #                 - stock.qc_hold_quantity,
# # # # #                 ZERO,
# # # # #             )

# # # # #         else:

# # # # #             current = stock.current_stock
# # # # #             available = stock.available_to_sell

# # # # #         total_current += current
# # # # #         total_available += available
# # # # #         total_minimum += stock.minimum_stock

# # # # #     if total_available <= ZERO:
# # # # #         stock_status = "OUT_OF_STOCK"

# # # # #     elif total_available <= total_minimum:
# # # # #         stock_status = "LOW_STOCK"

# # # # #     else:
# # # # #         stock_status = "IN_STOCK"

# # # # #     return {
# # # # #         "current_stock": total_current,
# # # # #         "available_stock": total_available,
# # # # #         "minimum_stock": total_minimum,
# # # # #         "stock_status": stock_status,
# # # # #     }


# # # # # # ==================================================
# # # # # # WAREHOUSE STOCK SYNCHRONIZATION
# # # # # # ==================================================

# # # # # def _sync_warehouse_stock(product):

# # # # #     warehouse = product.warehouse

# # # # #     if not warehouse:
# # # # #         return

# # # # #     stock, created = WarehouseStock.objects.get_or_create(
# # # # #         product=product,
# # # # #         warehouse=warehouse,
# # # # #         defaults={
# # # # #             "opening_stock": (
# # # # #                 product.opening_stock or ZERO
# # # # #             ),
# # # # #             "minimum_stock": (
# # # # #                 product.minimum_stock or ZERO
# # # # #             ),
# # # # #             "reorder_quantity": (
# # # # #                 product.reorder_quantity or ZERO
# # # # #             ),
# # # # #         },
# # # # #     )

# # # # #     if created:
# # # # #         return

# # # # #     stock.minimum_stock = (
# # # # #         product.minimum_stock or ZERO
# # # # #     )

# # # # #     stock.reorder_quantity = (
# # # # #         product.reorder_quantity or ZERO
# # # # #     )

# # # # #     # Opening stock can only be synchronized
# # # # #     # when no stock movements exist.
# # # # #     if not stock.movements.exists():

# # # # #         stock.opening_stock = (
# # # # #             product.opening_stock or ZERO
# # # # #         )

# # # # #     stock.save(
# # # # #         update_fields=[
# # # # #             "minimum_stock",
# # # # #             "reorder_quantity",
# # # # #             "opening_stock",
# # # # #             "updated_at",
# # # # #         ]
# # # # #     )


# # # # # # ==================================================
# # # # # # PRODUCT LIST
# # # # # # ==================================================

# # # # # @login_required
# # # # # def product_list(request):

# # # # #     _require_active_user(request.user)

# # # # #     query = request.GET.get("q", "").strip()

# # # # #     material_type = request.GET.get(
# # # # #         "material_type", ""
# # # # #     ).strip()

# # # # #     stock_status = request.GET.get(
# # # # #         "stock_status", ""
# # # # #     ).strip()

# # # # #     core_group = request.GET.get("core_group", "").strip()
# # # # #     brand = request.GET.get("brand", "").strip()
# # # # #     grade = request.GET.get("grade", "").strip()
# # # # #     condition = request.GET.get("condition", "").strip()
# # # # #     form_value = request.GET.get("form", "").strip()
# # # # #     colour = request.GET.get("colour", "").strip()
# # # # #     warehouse = request.GET.get("warehouse", "").strip()
# # # # #     status = request.GET.get("status", "").strip()

# # # # #     allowed = _allowed_warehouses(request.user)

# # # # #     visible = _visible_products(request.user)

# # # # #     stock_queryset = WarehouseStock.objects.filter(
# # # # #         warehouse__in=allowed
# # # # #     ).prefetch_related(
# # # # #         Prefetch(
# # # # #             "movements",
# # # # #             to_attr="list_movements",
# # # # #         )
# # # # #     )

# # # # #     products = visible.prefetch_related(
# # # # #         Prefetch(
# # # # #             "warehouse_stocks",
# # # # #             queryset=stock_queryset,
# # # # #             to_attr="visible_warehouse_stocks",
# # # # #         )
# # # # #     )

# # # # #     # Search
# # # # #     if query:

# # # # #         products = products.filter(
# # # # #             Q(code__icontains=query)
# # # # #             | Q(name__icontains=query)
# # # # #             | Q(material_type__icontains=query)
# # # # #             | Q(core_group__icontains=query)
# # # # #             | Q(brand__icontains=query)
# # # # #             | Q(manufacturer__icontains=query)
# # # # #             | Q(grade__icontains=query)
# # # # #             | Q(condition__icontains=query)
# # # # #             | Q(form__icontains=query)
# # # # #             | Q(colour__icontains=query)
# # # # #             | Q(batch_lot_number__icontains=query)
# # # # #         )

# # # # #     # Product filters
# # # # #     if material_type:
# # # # #         products = products.filter(
# # # # #             material_type=material_type
# # # # #         )

# # # # #     if core_group:
# # # # #         products = products.filter(
# # # # #             core_group=core_group
# # # # #         )

# # # # #     if brand:
# # # # #         products = products.filter(
# # # # #             brand=brand
# # # # #         )

# # # # #     if grade:
# # # # #         products = products.filter(
# # # # #             grade=grade
# # # # #         )

# # # # #     if condition:
# # # # #         products = products.filter(
# # # # #             condition=condition
# # # # #         )

# # # # #     if form_value:
# # # # #         products = products.filter(
# # # # #             form=form_value
# # # # #         )

# # # # #     if colour:
# # # # #         products = products.filter(
# # # # #             colour=colour
# # # # #         )

# # # # #     if warehouse:

# # # # #         if warehouse in allowed:

# # # # #             products = products.filter(
# # # # #                 Q(warehouse=warehouse)
# # # # #                 | Q(warehouse_stocks__warehouse=warehouse)
# # # # #             ).distinct()

# # # # #         else:
# # # # #             products = products.none()

# # # # #     if status:
# # # # #         products = products.filter(
# # # # #             status=status
# # # # #         )

# # # # #     products = products.order_by("code").distinct()

# # # # #     product_rows = []

# # # # #     for product in products:

# # # # #         stock_rows = list(
# # # # #             getattr(
# # # # #                 product,
# # # # #                 "visible_warehouse_stocks",
# # # # #                 [],
# # # # #             )
# # # # #         )

# # # # #         if warehouse:

# # # # #             stock_rows = [
# # # # #                 stock
# # # # #                 for stock in stock_rows
# # # # #                 if stock.warehouse == warehouse
# # # # #             ]

# # # # #         stock_summary = _get_stock_summary(stock_rows)

# # # # #         product.current_stock_display = (
# # # # #             stock_summary["current_stock"]
# # # # #         )

# # # # #         product.available_stock_display = (
# # # # #             stock_summary["available_stock"]
# # # # #         )

# # # # #         product.minimum_stock_display = (
# # # # #             stock_summary["minimum_stock"]
# # # # #         )

# # # # #         product.calculated_stock_status = (
# # # # #             stock_summary["stock_status"]
# # # # #         )

# # # # #         if warehouse:

# # # # #             product.list_warehouse_display = (
# # # # #                 WAREHOUSE_LABELS.get(
# # # # #                     warehouse,
# # # # #                     warehouse,
# # # # #                 )
# # # # #             )

# # # # #         elif len(stock_rows) == 1:

# # # # #             product.list_warehouse_display = (
# # # # #                 WAREHOUSE_LABELS.get(
# # # # #                     stock_rows[0].warehouse,
# # # # #                     stock_rows[0].warehouse,
# # # # #                 )
# # # # #             )

# # # # #         elif len(stock_rows) > 1:

# # # # #             product.list_warehouse_display = (
# # # # #                 "Multiple Warehouses"
# # # # #             )

# # # # #         else:

# # # # #             product.list_warehouse_display = (
# # # # #                 product.get_warehouse_display()
# # # # #             )

# # # # #         if (
# # # # #             stock_status
# # # # #             and product.calculated_stock_status != stock_status
# # # # #         ):
# # # # #             continue

# # # # #         product_rows.append(product)

# # # # #     # Summary counts
# # # # #     active_count = sum(
# # # # #         1
# # # # #         for product in product_rows
# # # # #         if product.status == "Active"
# # # # #     )

# # # # #     inactive_count = sum(
# # # # #         1
# # # # #         for product in product_rows
# # # # #         if product.status == "Inactive"
# # # # #     )

# # # # #     profile = _profile(request.user)

# # # # #     can_edit_products = (
# # # # #         request.user.is_superuser
# # # # #         or (
# # # # #             profile
# # # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # # #         )
# # # # #     )

# # # # #     context = {
# # # # #         "products": product_rows,
# # # # #         "query": query,

# # # # #         "active_count": active_count,
# # # # #         "inactive_count": inactive_count,

# # # # #         "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
# # # # #         "stock_status_choices": STOCK_STATUS_CHOICES,

# # # # #         "core_groups": (
# # # # #             visible.exclude(core_group="")
# # # # #             .values_list(
# # # # #                 "core_group",
# # # # #                 flat=True,
# # # # #             )
# # # # #             .distinct()
# # # # #             .order_by("core_group")
# # # # #         ),

# # # # #         "brands": (
# # # # #             visible.exclude(brand="")
# # # # #             .values_list(
# # # # #                 "brand",
# # # # #                 flat=True,
# # # # #             )
# # # # #             .distinct()
# # # # #             .order_by("brand")
# # # # #         ),

# # # # #         "grades": (
# # # # #             visible.exclude(grade="")
# # # # #             .values_list(
# # # # #                 "grade",
# # # # #                 flat=True,
# # # # #             )
# # # # #             .distinct()
# # # # #             .order_by("grade")
# # # # #         ),

# # # # #         "colours": (
# # # # #             visible.exclude(colour="")
# # # # #             .values_list(
# # # # #                 "colour",
# # # # #                 flat=True,
# # # # #             )
# # # # #             .distinct()
# # # # #             .order_by("colour")
# # # # #         ),

# # # # #         "condition_choices": Product.CONDITION_CHOICES,
# # # # #         "form_choices": Product.FORM_CHOICES,

# # # # #         "warehouse_choices": [
# # # # #             (value, label)
# # # # #             for value, label in WAREHOUSE_CHOICES
# # # # #             if value in allowed
# # # # #         ],

# # # # #         "status_choices": Product.STATUS_CHOICES,

# # # # #         "selected_material_type": material_type,
# # # # #         "selected_stock_status": stock_status,
# # # # #         "selected_core_group": core_group,
# # # # #         "selected_brand": brand,
# # # # #         "selected_grade": grade,
# # # # #         "selected_condition": condition,
# # # # #         "selected_form": form_value,
# # # # #         "selected_colour": colour,
# # # # #         "selected_warehouse": warehouse,
# # # # #         "selected_status": status,

# # # # #         "can_edit_products": can_edit_products,
# # # # #     }

# # # # #     return render(
# # # # #         request,
# # # # #         "products/product_list.html",
# # # # #         context,
# # # # #     )


# # # # # # ==================================================
# # # # # # CREATE PRODUCT
# # # # # # ==================================================

# # # # # @login_required
# # # # # def product_create(request):

# # # # #     _require_product_edit(request.user)

# # # # #     allowed = _allowed_warehouses(request.user)

# # # # #     initial_data = {
# # # # #         "condition": "Virgin",
# # # # #         "form": "Pellets / Granules",
# # # # #         "status": "Active",
# # # # #         "base_uom": "KG",
# # # # #         "opening_stock": 0,
# # # # #         "minimum_stock": 0,
# # # # #         "reorder_quantity": 0,
# # # # #         "batch_tracking": True,
# # # # #         "qc_required": True,
# # # # #     }

# # # # #     if len(allowed) == 1:
# # # # #         initial_data["warehouse"] = allowed[0]

# # # # #     if request.method == "POST":

# # # # #         form = ProductForm(
# # # # #             request.POST,
# # # # #             allowed_warehouses=allowed,
# # # # #             initial=initial_data,
# # # # #         )

# # # # #         if form.is_valid():

# # # # #             try:

# # # # #                 with transaction.atomic():

# # # # #                     product = form.save(commit=False)

# # # # #                     product.code = _generate_product_code()

# # # # #                     product.save()

# # # # #                     form.save_m2m()

# # # # #                     _sync_warehouse_stock(product)

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     (
# # # # #                         f"Product {product.code} "
# # # # #                         "created successfully."
# # # # #                     ),
# # # # #                 )

# # # # #                 return redirect(
# # # # #                     "product_detail",
# # # # #                     pk=product.pk,
# # # # #                 )

# # # # #             except IntegrityError:

# # # # #                 logger.exception(
# # # # #                     "Product creation integrity error."
# # # # #                 )

# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Product could not be created because of a database conflict. Please try again.",
# # # # #                 )

# # # # #             except Exception:

# # # # #                 logger.exception(
# # # # #                     "Product creation failed."
# # # # #                 )

# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Product creation failed. Please check the server error log.",
# # # # #                 )

# # # # #     else:

# # # # #         form = ProductForm(
# # # # #             allowed_warehouses=allowed,
# # # # #             initial=initial_data,
# # # # #         )

# # # # #     return render(
# # # # #         request,
# # # # #         "products/product_form.html",
# # # # #         {
# # # # #             "form": form,
# # # # #             "page_title": "Add Product",
# # # # #             "is_edit": False,
# # # # #         },
# # # # #     )


# # # # # # ==================================================
# # # # # # EDIT PRODUCT
# # # # # # ==================================================

# # # # # @login_required
# # # # # def product_edit(request, pk):

# # # # #     _require_product_edit(request.user)

# # # # #     product = get_object_or_404(
# # # # #         _visible_products(request.user),
# # # # #         pk=pk,
# # # # #     )

# # # # #     allowed = _allowed_warehouses(request.user)

# # # # #     if request.method == "POST":

# # # # #         form = ProductForm(
# # # # #             request.POST,
# # # # #             instance=product,
# # # # #             allowed_warehouses=allowed,
# # # # #         )

# # # # #         if form.is_valid():

# # # # #             try:

# # # # #                 with transaction.atomic():

# # # # #                     # Reload the current database record.
# # # # #                     updated_product = Product.objects.select_for_update().get(
# # # # #                         pk=product.pk
# # # # #                     )

# # # # #                     # Bind validated form data to the latest record.
# # # # #                     form.instance = updated_product

# # # # #                     updated_product = form.save(commit=False)

# # # # #                     # Never change the existing product code.
# # # # #                     updated_product.code = product.code

# # # # #                     # Save all editable fields, including status.
# # # # #                     updated_product.save()

# # # # #                     # Save any many-to-many form fields.
# # # # #                     form.save_m2m()

# # # # #                     # Synchronize warehouse stock.
# # # # #                     _sync_warehouse_stock(updated_product)

# # # # #                 messages.success(
# # # # #                     request,
# # # # #                     (
# # # # #                         f"Product {updated_product.code} "
# # # # #                         "updated successfully."
# # # # #                     ),
# # # # #                 )

# # # # #                 return redirect(
# # # # #                     "product_detail",
# # # # #                     pk=updated_product.pk,
# # # # #                 )

# # # # #             except IntegrityError:

# # # # #                 logger.exception(
# # # # #                     "Product update integrity error for product %s.",
# # # # #                     pk,
# # # # #                 )

# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Product update failed because of a database integrity conflict.",
# # # # #                 )

# # # # #             except Exception:

# # # # #                 logger.exception(
# # # # #                     "Product update failed for product %s.",
# # # # #                     pk,
# # # # #                 )

# # # # #                 messages.error(
# # # # #                     request,
# # # # #                     "Product update failed. Please check the server error log.",
# # # # #                 )

# # # # #         else:

# # # # #             messages.error(
# # # # #                 request,
# # # # #                 "Product was not updated. Please correct the highlighted form errors.",
# # # # #             )

# # # # #     else:

# # # # #         form = ProductForm(
# # # # #             instance=product,
# # # # #             allowed_warehouses=allowed,
# # # # #         )

# # # # #     return render(
# # # # #         request,
# # # # #         "products/product_form.html",
# # # # #         {
# # # # #             "form": form,
# # # # #             "product": product,
# # # # #             "page_title": f"Edit {product.code}",
# # # # #             "is_edit": True,
# # # # #         },
# # # # #     )


# # # # # # ==================================================
# # # # # # PRODUCT DETAIL
# # # # # # ==================================================

# # # # # @login_required
# # # # # def product_detail(request, pk):

# # # # #     _require_active_user(request.user)

# # # # #     product = get_object_or_404(
# # # # #         _visible_products(request.user),
# # # # #         pk=pk,
# # # # #     )

# # # # #     allowed = _allowed_warehouses(request.user)

# # # # #     stock_rows = (
# # # # #         product.warehouse_stocks
# # # # #         .filter(warehouse__in=allowed)
# # # # #         .order_by("warehouse")
# # # # #     )

# # # # #     profile = _profile(request.user)

# # # # #     can_edit_products = (
# # # # #         request.user.is_superuser
# # # # #         or (
# # # # #             profile
# # # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # # #         )
# # # # #     )

# # # # #     return render(
# # # # #         request,
# # # # #         "products/product_detail.html",
# # # # #         {
# # # # #             "product": product,
# # # # #             "stock_rows": stock_rows,
# # # # #             "can_edit_products": can_edit_products,
# # # # #         },
# # # # #     )


# # # # # # ==================================================
# # # # # # DELETE PRODUCT
# # # # # # ==================================================

# # # # # @login_required
# # # # # def product_delete(request, pk):

# # # # #     _require_product_edit(request.user)

# # # # #     product = get_object_or_404(
# # # # #         _visible_products(request.user),
# # # # #         pk=pk,
# # # # #     )

# # # # #     if request.method == "POST":

# # # # #         code = product.code

# # # # #         try:

# # # # #             with transaction.atomic():
# # # # #                 product.delete()

# # # # #             messages.success(
# # # # #                 request,
# # # # #                 f"Product {code} deleted successfully.",
# # # # #             )

# # # # #         except ProtectedError:

# # # # #             messages.error(
# # # # #                 request,
# # # # #                 (
# # # # #                     "This product is linked to stock or purchase "
# # # # #                     "records and cannot be deleted."
# # # # #                 ),
# # # # #             )

# # # # #         except Exception:

# # # # #             logger.exception(
# # # # #                 "Product deletion failed for product %s.",
# # # # #                 pk,
# # # # #             )

# # # # #             messages.error(
# # # # #                 request,
# # # # #                 "Product deletion failed. Please check the server error log.",
# # # # #             )

# # # # #         return redirect("product_list")

# # # # #     return render(
# # # # #         request,
# # # # #         "products/product_confirm_delete.html",
# # # # #         {
# # # # #             "product": product,
# # # # #         },
# # # # #     )












# # # # import logging
# # # # import re
# # # # from decimal import Decimal

# # # # from django.contrib import messages
# # # # from django.contrib.auth.decorators import login_required
# # # # from django.core.exceptions import PermissionDenied
# # # # from django.db import IntegrityError, transaction
# # # # from django.db.models import Q, Prefetch
# # # # from django.db.models.deletion import ProtectedError
# # # # from django.shortcuts import get_object_or_404, redirect, render

# # # # from .forms import ProductForm, WarehouseStockFormSet
# # # # from .models import Product, WarehouseStock


# # # # logger = logging.getLogger(__name__)


# # # # # ==================================================
# # # # # CONSTANTS
# # # # # ==================================================

# # # # ADMIN_ROLES = {
# # # #     "SYSTEM_ADMIN",
# # # #     "HEAD_OFFICE_ADMIN",
# # # # }

# # # # PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
# # # #     "PURCHASE_MANAGER",
# # # # }

# # # # WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES
# # # # WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

# # # # STOCK_STATUS_CHOICES = [
# # # #     ("IN_STOCK", "In Stock"),
# # # #     ("LOW_STOCK", "Low Stock"),
# # # #     ("OUT_OF_STOCK", "Out of Stock"),
# # # # ]

# # # # ZERO = Decimal("0")


# # # # # ==================================================
# # # # # USER AND PERMISSION HELPERS
# # # # # ==================================================

# # # # def _profile(user):
# # # #     try:
# # # #         profile = user.profile

# # # #         if profile and profile.is_active:
# # # #             return profile

# # # #     except Exception:
# # # #         return None

# # # #     return None


# # # # def _allowed_warehouses(user):

# # # #     if user.is_superuser:
# # # #         return [
# # # #             value for value, label in WAREHOUSE_CHOICES
# # # #         ]

# # # #     profile = _profile(user)

# # # #     if not profile:
# # # #         return []

# # # #     if profile.role in ADMIN_ROLES:
# # # #         return [
# # # #             value for value, label in WAREHOUSE_CHOICES
# # # #         ]

# # # #     physical_warehouses = [
# # # #         value for value, label in WAREHOUSE_CHOICES
# # # #     ]

# # # #     if profile.location in physical_warehouses:
# # # #         return [profile.location]

# # # #     return []


# # # # def _require_active_user(user):

# # # #     if user.is_superuser:
# # # #         return

# # # #     if not _profile(user):
# # # #         raise PermissionDenied(
# # # #             "Your account is inactive or your user profile is missing."
# # # #         )


# # # # def _require_product_edit(user):

# # # #     _require_active_user(user)

# # # #     if user.is_superuser:
# # # #         return

# # # #     profile = _profile(user)

# # # #     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
# # # #         raise PermissionDenied(
# # # #             "You do not have permission to manage Product Master."
# # # #         )


# # # # def _visible_products(user):

# # # #     _require_active_user(user)

# # # #     if user.is_superuser:
# # # #         return Product.objects.all()

# # # #     profile = _profile(user)

# # # #     if profile and profile.role in ADMIN_ROLES:
# # # #         return Product.objects.all()

# # # #     allowed = _allowed_warehouses(user)

# # # #     if not allowed:
# # # #         return Product.objects.none()

# # # #     return Product.objects.filter(
# # # #         Q(warehouse__in=allowed)
# # # #         | Q(warehouse_stocks__warehouse__in=allowed)
# # # #     ).distinct()


# # # # # ==================================================
# # # # # AUTOMATIC AVG PRODUCT CODE
# # # # # ==================================================

# # # # def _generate_product_code():

# # # #     prefix = "AVG-"

# # # #     existing_codes = Product.objects.filter(
# # # #         code__startswith=prefix
# # # #     ).values_list(
# # # #         "code",
# # # #         flat=True,
# # # #     )

# # # #     highest_number = 0

# # # #     for code in existing_codes:

# # # #         match = re.fullmatch(
# # # #             r"AVG-(\d+)",
# # # #             code,
# # # #             flags=re.IGNORECASE,
# # # #         )

# # # #         if match:
# # # #             highest_number = max(
# # # #                 highest_number,
# # # #                 int(match.group(1)),
# # # #             )

# # # #     return f"{prefix}{highest_number + 1:06d}"


# # # # # ==================================================
# # # # # STOCK CALCULATION
# # # # # ==================================================

# # # # def _get_stock_summary(stock_rows):

# # # #     total_current = ZERO
# # # #     total_available = ZERO
# # # #     total_minimum = ZERO

# # # #     for stock in stock_rows:

# # # #         movements = getattr(
# # # #             stock,
# # # #             "list_movements",
# # # #             None,
# # # #         )

# # # #         if movements is not None:

# # # #             received = sum(
# # # #                 (
# # # #                     movement.quantity
# # # #                     for movement in movements
# # # #                     if movement.movement_type in (
# # # #                         "PURCHASE_RECEIPT",
# # # #                         "ADJUSTMENT_IN",
# # # #                         "TRANSFER_IN",
# # # #                     )
# # # #                 ),
# # # #                 ZERO,
# # # #             )

# # # #             issued = sum(
# # # #                 (
# # # #                     movement.quantity
# # # #                     for movement in movements
# # # #                     if movement.movement_type in (
# # # #                         "SALES_ISSUE",
# # # #                         "ADJUSTMENT_OUT",
# # # #                         "TRANSFER_OUT",
# # # #                     )
# # # #                 ),
# # # #                 ZERO,
# # # #             )

# # # #             current = (
# # # #                 stock.opening_stock
# # # #                 + received
# # # #                 - issued
# # # #             )

# # # #             available = max(
# # # #                 current
# # # #                 - stock.reserved_quantity
# # # #                 - stock.qc_hold_quantity,
# # # #                 ZERO,
# # # #             )

# # # #         else:

# # # #             current = stock.current_stock
# # # #             available = stock.available_to_sell

# # # #         total_current += current
# # # #         total_available += available
# # # #         total_minimum += stock.minimum_stock

# # # #     if total_available <= ZERO:
# # # #         stock_status = "OUT_OF_STOCK"

# # # #     elif total_available <= total_minimum:
# # # #         stock_status = "LOW_STOCK"

# # # #     else:
# # # #         stock_status = "IN_STOCK"

# # # #     return {
# # # #         "current_stock": total_current,
# # # #         "available_stock": total_available,
# # # #         "minimum_stock": total_minimum,
# # # #         "stock_status": stock_status,
# # # #     }


# # # # # ==================================================
# # # # # WAREHOUSE STOCK SYNCHRONIZATION
# # # # # ==================================================

# # # # def _sync_warehouse_stock(product):

# # # #     warehouse = product.warehouse

# # # #     if not warehouse:
# # # #         return

# # # #     stock, created = WarehouseStock.objects.get_or_create(
# # # #         product=product,
# # # #         warehouse=warehouse,
# # # #         defaults={
# # # #             "opening_stock": (
# # # #                 product.opening_stock or ZERO
# # # #             ),
# # # #             "minimum_stock": (
# # # #                 product.minimum_stock or ZERO
# # # #             ),
# # # #             "reorder_quantity": (
# # # #                 product.reorder_quantity or ZERO
# # # #             ),
# # # #         },
# # # #     )

# # # #     if created:
# # # #         return

# # # #     stock.minimum_stock = (
# # # #         product.minimum_stock or ZERO
# # # #     )

# # # #     stock.reorder_quantity = (
# # # #         product.reorder_quantity or ZERO
# # # #     )

# # # #     # Opening stock can only be synchronized
# # # #     # when no stock movements exist.
# # # #     if not stock.movements.exists():

# # # #         stock.opening_stock = (
# # # #             product.opening_stock or ZERO
# # # #         )

# # # #     stock.save(
# # # #         update_fields=[
# # # #             "minimum_stock",
# # # #             "reorder_quantity",
# # # #             "opening_stock",
# # # #             "updated_at",
# # # #         ]
# # # #     )


# # # # # ==================================================
# # # # # PRODUCT LIST
# # # # # ==================================================

# # # # @login_required
# # # # def product_list(request):

# # # #     _require_active_user(request.user)

# # # #     query = request.GET.get("q", "").strip()

# # # #     material_type = request.GET.get(
# # # #         "material_type", ""
# # # #     ).strip()

# # # #     stock_status = request.GET.get(
# # # #         "stock_status", ""
# # # #     ).strip()

# # # #     core_group = request.GET.get("core_group", "").strip()
# # # #     brand = request.GET.get("brand", "").strip()
# # # #     grade = request.GET.get("grade", "").strip()
# # # #     condition = request.GET.get("condition", "").strip()
# # # #     form_value = request.GET.get("form", "").strip()
# # # #     colour = request.GET.get("colour", "").strip()
# # # #     warehouse = request.GET.get("warehouse", "").strip()
# # # #     status = request.GET.get("status", "").strip()

# # # #     allowed = _allowed_warehouses(request.user)

# # # #     visible = _visible_products(request.user)

# # # #     stock_queryset = WarehouseStock.objects.filter(
# # # #         warehouse__in=allowed
# # # #     ).prefetch_related(
# # # #         Prefetch(
# # # #             "movements",
# # # #             to_attr="list_movements",
# # # #         )
# # # #     )

# # # #     products = visible.prefetch_related(
# # # #         Prefetch(
# # # #             "warehouse_stocks",
# # # #             queryset=stock_queryset,
# # # #             to_attr="visible_warehouse_stocks",
# # # #         )
# # # #     )

# # # #     # Search
# # # #     if query:

# # # #         products = products.filter(
# # # #             Q(code__icontains=query)
# # # #             | Q(name__icontains=query)
# # # #             | Q(material_type__icontains=query)
# # # #             | Q(core_group__icontains=query)
# # # #             | Q(brand__icontains=query)
# # # #             | Q(manufacturer__icontains=query)
# # # #             | Q(grade__icontains=query)
# # # #             | Q(condition__icontains=query)
# # # #             | Q(form__icontains=query)
# # # #             | Q(colour__icontains=query)
# # # #             | Q(batch_lot_number__icontains=query)
# # # #         )

# # # #     # Product filters
# # # #     if material_type:
# # # #         products = products.filter(
# # # #             material_type=material_type
# # # #         )

# # # #     if core_group:
# # # #         products = products.filter(
# # # #             core_group=core_group
# # # #         )

# # # #     if brand:
# # # #         products = products.filter(
# # # #             brand=brand
# # # #         )

# # # #     if grade:
# # # #         products = products.filter(
# # # #             grade=grade
# # # #         )

# # # #     if condition:
# # # #         products = products.filter(
# # # #             condition=condition
# # # #         )

# # # #     if form_value:
# # # #         products = products.filter(
# # # #             form=form_value
# # # #         )

# # # #     if colour:
# # # #         products = products.filter(
# # # #             colour=colour
# # # #         )

# # # #     if warehouse:

# # # #         if warehouse in allowed:

# # # #             products = products.filter(
# # # #                 Q(warehouse=warehouse)
# # # #                 | Q(warehouse_stocks__warehouse=warehouse)
# # # #             ).distinct()

# # # #         else:
# # # #             products = products.none()

# # # #     if status:
# # # #         products = products.filter(
# # # #             status=status
# # # #         )

# # # #     products = products.order_by("code").distinct()

# # # #     product_rows = []

# # # #     for product in products:

# # # #         stock_rows = list(
# # # #             getattr(
# # # #                 product,
# # # #                 "visible_warehouse_stocks",
# # # #                 [],
# # # #             )
# # # #         )

# # # #         if warehouse:

# # # #             stock_rows = [
# # # #                 stock
# # # #                 for stock in stock_rows
# # # #                 if stock.warehouse == warehouse
# # # #             ]

# # # #         stock_summary = _get_stock_summary(stock_rows)

# # # #         product.current_stock_display = (
# # # #             stock_summary["current_stock"]
# # # #         )

# # # #         product.available_stock_display = (
# # # #             stock_summary["available_stock"]
# # # #         )

# # # #         product.minimum_stock_display = (
# # # #             stock_summary["minimum_stock"]
# # # #         )

# # # #         product.calculated_stock_status = (
# # # #             stock_summary["stock_status"]
# # # #         )

# # # #         if warehouse:

# # # #             product.list_warehouse_display = (
# # # #                 WAREHOUSE_LABELS.get(
# # # #                     warehouse,
# # # #                     warehouse,
# # # #                 )
# # # #             )

# # # #         elif len(stock_rows) == 1:

# # # #             product.list_warehouse_display = (
# # # #                 WAREHOUSE_LABELS.get(
# # # #                     stock_rows[0].warehouse,
# # # #                     stock_rows[0].warehouse,
# # # #                 )
# # # #             )

# # # #         elif len(stock_rows) > 1:

# # # #             product.list_warehouse_display = (
# # # #                 "Multiple Warehouses"
# # # #             )

# # # #         else:

# # # #             product.list_warehouse_display = (
# # # #                 product.get_warehouse_display()
# # # #             )

# # # #         if (
# # # #             stock_status
# # # #             and product.calculated_stock_status != stock_status
# # # #         ):
# # # #             continue

# # # #         product_rows.append(product)

# # # #     # Summary counts
# # # #     active_count = sum(
# # # #         1
# # # #         for product in product_rows
# # # #         if product.status == "Active"
# # # #     )

# # # #     inactive_count = sum(
# # # #         1
# # # #         for product in product_rows
# # # #         if product.status == "Inactive"
# # # #     )

# # # #     profile = _profile(request.user)

# # # #     can_edit_products = (
# # # #         request.user.is_superuser
# # # #         or (
# # # #             profile
# # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # #         )
# # # #     )

# # # #     context = {
# # # #         "products": product_rows,
# # # #         "query": query,

# # # #         "active_count": active_count,
# # # #         "inactive_count": inactive_count,

# # # #         "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
# # # #         "stock_status_choices": STOCK_STATUS_CHOICES,

# # # #         "core_groups": (
# # # #             visible.exclude(core_group="")
# # # #             .values_list(
# # # #                 "core_group",
# # # #                 flat=True,
# # # #             )
# # # #             .distinct()
# # # #             .order_by("core_group")
# # # #         ),

# # # #         "brands": (
# # # #             visible.exclude(brand="")
# # # #             .values_list(
# # # #                 "brand",
# # # #                 flat=True,
# # # #             )
# # # #             .distinct()
# # # #             .order_by("brand")
# # # #         ),

# # # #         "grades": (
# # # #             visible.exclude(grade="")
# # # #             .values_list(
# # # #                 "grade",
# # # #                 flat=True,
# # # #             )
# # # #             .distinct()
# # # #             .order_by("grade")
# # # #         ),

# # # #         "colours": (
# # # #             visible.exclude(colour="")
# # # #             .values_list(
# # # #                 "colour",
# # # #                 flat=True,
# # # #             )
# # # #             .distinct()
# # # #             .order_by("colour")
# # # #         ),

# # # #         "condition_choices": Product.CONDITION_CHOICES,
# # # #         "form_choices": Product.FORM_CHOICES,

# # # #         "warehouse_choices": [
# # # #             (value, label)
# # # #             for value, label in WAREHOUSE_CHOICES
# # # #             if value in allowed
# # # #         ],

# # # #         "status_choices": Product.STATUS_CHOICES,

# # # #         "selected_material_type": material_type,
# # # #         "selected_stock_status": stock_status,
# # # #         "selected_core_group": core_group,
# # # #         "selected_brand": brand,
# # # #         "selected_grade": grade,
# # # #         "selected_condition": condition,
# # # #         "selected_form": form_value,
# # # #         "selected_colour": colour,
# # # #         "selected_warehouse": warehouse,
# # # #         "selected_status": status,

# # # #         "can_edit_products": can_edit_products,
# # # #     }

# # # #     return render(
# # # #         request,
# # # #         "products/product_list.html",
# # # #         context,
# # # #     )


# # # # # ==================================================
# # # # # CREATE PRODUCT
# # # # # ==================================================

# # # # @login_required
# # # # def product_create(request):

# # # #     _require_product_edit(request.user)

# # # #     allowed = _allowed_warehouses(request.user)

# # # #     initial_data = {
# # # #         "condition": "Virgin",
# # # #         "form": "Pellets / Granules",
# # # #         "status": "Active",
# # # #         "base_uom": "KG",
# # # #         "opening_stock": 0,
# # # #         "minimum_stock": 0,
# # # #         "reorder_quantity": 0,
# # # #         "batch_tracking": True,
# # # #         "qc_required": True,
# # # #     }

# # # #     if len(allowed) == 1:
# # # #         initial_data["warehouse"] = allowed[0]

# # # #     if request.method == "POST":

# # # #         form = ProductForm(
# # # #             request.POST,
# # # #             allowed_warehouses=allowed,
# # # #             initial=initial_data,
# # # #         )

# # # #         stock_formset = WarehouseStockFormSet(
# # # #             request.POST,
# # # #             prefix="stock",
# # # #         )

# # # #         if form.is_valid() and stock_formset.is_valid():

# # # #             try:

# # # #                 with transaction.atomic():

# # # #                     product = form.save(commit=False)

# # # #                     product.code = _generate_product_code()

# # # #                     product.save()

# # # #                     form.save_m2m()

# # # #                     stock_formset.instance = product
# # # #                     stock_formset.save()

# # # #                     _sync_warehouse_stock(product)

# # # #                 messages.success(
# # # #                     request,
# # # #                     (
# # # #                         f"Product {product.code} "
# # # #                         "created successfully."
# # # #                     ),
# # # #                 )

# # # #                 return redirect(
# # # #                     "product_detail",
# # # #                     pk=product.pk,
# # # #                 )

# # # #             except IntegrityError:

# # # #                 logger.exception(
# # # #                     "Product creation integrity error."
# # # #                 )

# # # #                 messages.error(
# # # #                     request,
# # # #                     "Product could not be created because of a database conflict. Please try again.",
# # # #                 )

# # # #             except Exception:

# # # #                 logger.exception(
# # # #                     "Product creation failed."
# # # #                 )

# # # #                 messages.error(
# # # #                     request,
# # # #                     "Product creation failed. Please check the server error log.",
# # # #                 )

# # # #     else:

# # # #         form = ProductForm(
# # # #             allowed_warehouses=allowed,
# # # #             initial=initial_data,
# # # #         )

# # # #         stock_formset = WarehouseStockFormSet(prefix="stock")

# # # #     return render(
# # # #         request,
# # # #         "products/product_form.html",
# # # #         {
# # # #             "form": form,
# # # #             "stock_formset": stock_formset,
# # # #             "page_title": "Add Product",
# # # #             "is_edit": False,
# # # #         },
# # # #     )


# # # # # ==================================================
# # # # # EDIT PRODUCT
# # # # # ==================================================

# # # # @login_required
# # # # def product_edit(request, pk):

# # # #     _require_product_edit(request.user)

# # # #     product = get_object_or_404(
# # # #         _visible_products(request.user),
# # # #         pk=pk,
# # # #     )

# # # #     allowed = _allowed_warehouses(request.user)

# # # #     if request.method == "POST":

# # # #         form = ProductForm(
# # # #             request.POST,
# # # #             instance=product,
# # # #             allowed_warehouses=allowed,
# # # #         )

# # # #         stock_formset = WarehouseStockFormSet(
# # # #             request.POST,
# # # #             instance=product,
# # # #             prefix="stock",
# # # #         )

# # # #         if form.is_valid() and stock_formset.is_valid():

# # # #             try:

# # # #                 with transaction.atomic():

# # # #                     # Reload the current database record.
# # # #                     updated_product = Product.objects.select_for_update().get(
# # # #                         pk=product.pk
# # # #                     )

# # # #                     # Bind validated form data to the latest record.
# # # #                     form.instance = updated_product

# # # #                     updated_product = form.save(commit=False)

# # # #                     # Never change the existing product code.
# # # #                     updated_product.code = product.code

# # # #                     # Save all editable fields, including status.
# # # #                     updated_product.save()

# # # #                     # Save any many-to-many form fields.
# # # #                     form.save_m2m()

# # # #                     # Save per-warehouse stock rows.
# # # #                     stock_formset.instance = updated_product
# # # #                     stock_formset.save()

# # # #                     # Synchronize the default warehouse stock row.
# # # #                     _sync_warehouse_stock(updated_product)

# # # #                 messages.success(
# # # #                     request,
# # # #                     (
# # # #                         f"Product {updated_product.code} "
# # # #                         "updated successfully."
# # # #                     ),
# # # #                 )

# # # #                 return redirect(
# # # #                     "product_detail",
# # # #                     pk=updated_product.pk,
# # # #                 )

# # # #             except IntegrityError:

# # # #                 logger.exception(
# # # #                     "Product update integrity error for product %s.",
# # # #                     pk,
# # # #                 )

# # # #                 messages.error(
# # # #                     request,
# # # #                     "Product update failed because of a database integrity conflict.",
# # # #                 )

# # # #             except Exception:

# # # #                 logger.exception(
# # # #                     "Product update failed for product %s.",
# # # #                     pk,
# # # #                 )

# # # #                 messages.error(
# # # #                     request,
# # # #                     "Product update failed. Please check the server error log.",
# # # #                 )

# # # #         else:

# # # #             messages.error(
# # # #                 request,
# # # #                 "Product was not updated. Please correct the highlighted form errors.",
# # # #             )

# # # #     else:

# # # #         form = ProductForm(
# # # #             instance=product,
# # # #             allowed_warehouses=allowed,
# # # #         )

# # # #         stock_formset = WarehouseStockFormSet(
# # # #             instance=product,
# # # #             prefix="stock",
# # # #         )

# # # #     return render(
# # # #         request,
# # # #         "products/product_form.html",
# # # #         {
# # # #             "form": form,
# # # #             "stock_formset": stock_formset,
# # # #             "product": product,
# # # #             "page_title": f"Edit {product.code}",
# # # #             "is_edit": True,
# # # #         },
# # # #     )


# # # # # ==================================================
# # # # # PRODUCT DETAIL
# # # # # ==================================================

# # # # @login_required
# # # # def product_detail(request, pk):

# # # #     _require_active_user(request.user)

# # # #     product = get_object_or_404(
# # # #         _visible_products(request.user),
# # # #         pk=pk,
# # # #     )

# # # #     allowed = _allowed_warehouses(request.user)

# # # #     stock_rows = (
# # # #         product.warehouse_stocks
# # # #         .filter(warehouse__in=allowed)
# # # #         .order_by("warehouse")
# # # #     )

# # # #     profile = _profile(request.user)

# # # #     can_edit_products = (
# # # #         request.user.is_superuser
# # # #         or (
# # # #             profile
# # # #             and profile.role in PRODUCT_EDIT_ROLES
# # # #         )
# # # #     )

# # # #     return render(
# # # #         request,
# # # #         "products/product_detail.html",
# # # #         {
# # # #             "product": product,
# # # #             "stock_rows": stock_rows,
# # # #             "can_edit_products": can_edit_products,
# # # #         },
# # # #     )


# # # # # ==================================================
# # # # # DELETE PRODUCT
# # # # # ==================================================

# # # # @login_required
# # # # def product_delete(request, pk):

# # # #     _require_product_edit(request.user)

# # # #     product = get_object_or_404(
# # # #         _visible_products(request.user),
# # # #         pk=pk,
# # # #     )

# # # #     if request.method == "POST":

# # # #         code = product.code

# # # #         try:

# # # #             with transaction.atomic():
# # # #                 product.delete()

# # # #             messages.success(
# # # #                 request,
# # # #                 f"Product {code} deleted successfully.",
# # # #             )

# # # #         except ProtectedError:

# # # #             messages.error(
# # # #                 request,
# # # #                 (
# # # #                     "This product is linked to stock or purchase "
# # # #                     "records and cannot be deleted."
# # # #                 ),
# # # #             )

# # # #         except Exception:

# # # #             logger.exception(
# # # #                 "Product deletion failed for product %s.",
# # # #                 pk,
# # # #             )

# # # #             messages.error(
# # # #                 request,
# # # #                 "Product deletion failed. Please check the server error log.",
# # # #             )

# # # #         return redirect("product_list")

# # # #     return render(
# # # #         request,
# # # #         "products/product_confirm_delete.html",
# # # #         {
# # # #             "product": product,
# # # #         },
# # # #     )











# # #  #products/views.py


# # # import logging
# # # import re
# # # from decimal import Decimal

# # # from django.contrib import messages
# # # from django.contrib.auth.decorators import login_required
# # # from django.core.exceptions import PermissionDenied
# # # from django.db import IntegrityError, transaction
# # # from django.db.models import Q, Prefetch
# # # from django.db.models.deletion import ProtectedError
# # # from django.shortcuts import get_object_or_404, redirect, render

# # # from .forms import ProductForm, WarehouseStockFormSet
# # # from .models import Product, WarehouseStock


# # # logger = logging.getLogger(__name__)


# # # # ==================================================
# # # # CONSTANTS
# # # # ==================================================

# # # ADMIN_ROLES = {
# # #     "SYSTEM_ADMIN",
# # #     "HEAD_OFFICE_ADMIN",
# # # }

# # # PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
# # #     "PURCHASE_MANAGER",
# # # }

# # # WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES
# # # WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

# # # STOCK_STATUS_CHOICES = [
# # #     ("IN_STOCK", "In Stock"),
# # #     ("LOW_STOCK", "Low Stock"),
# # #     ("OUT_OF_STOCK", "Out of Stock"),
# # # ]

# # # ZERO = Decimal("0")


# # # # ==================================================
# # # # USER & PERMISSION HELPERS
# # # # ==================================================

# # # def _profile(user):
# # #     try:
# # #         profile = user.profile
# # #         if profile and profile.is_active:
# # #             return profile
# # #     except Exception:
# # #         return None
# # #     return None


# # # def _allowed_warehouses(user):
# # #     if user.is_superuser:
# # #         return [value for value, label in WAREHOUSE_CHOICES]

# # #     profile = _profile(user)
# # #     if not profile:
# # #         return []

# # #     if profile.role in ADMIN_ROLES:
# # #         return [value for value, label in WAREHOUSE_CHOICES]

# # #     physical_warehouses = [value for value, label in WAREHOUSE_CHOICES]
# # #     if profile.location in physical_warehouses:
# # #         return [profile.location]

# # #     return []


# # # def _require_active_user(user):
# # #     if user.is_superuser:
# # #         return
# # #     if not _profile(user):
# # #         raise PermissionDenied(
# # #             "Your account is inactive or your user profile is missing."
# # #         )


# # # def _require_product_edit(user):
# # #     _require_active_user(user)
# # #     if user.is_superuser:
# # #         return
# # #     profile = _profile(user)
# # #     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
# # #         raise PermissionDenied(
# # #             "You do not have permission to manage Product Master."
# # #         )


# # # def _visible_products(user):
# # #     _require_active_user(user)
# # #     if user.is_superuser:
# # #         return Product.objects.all()

# # #     profile = _profile(user)
# # #     if profile and profile.role in ADMIN_ROLES:
# # #         return Product.objects.all()

# # #     allowed = _allowed_warehouses(user)
# # #     if not allowed:
# # #         return Product.objects.none()

# # #     return Product.objects.filter(
# # #         Q(warehouse__in=allowed)
# # #         | Q(warehouse_stocks__warehouse__in=allowed)
# # #     ).distinct()


# # # # ==================================================
# # # # AUTOMATIC AVG PRODUCT CODE
# # # # ==================================================

# # # def _generate_product_code():
# # #     prefix = "AVG-"
# # #     existing_codes = Product.objects.filter(
# # #         code__startswith=prefix
# # #     ).values_list("code", flat=True)

# # #     highest_number = 0
# # #     for code in existing_codes:
# # #         match = re.fullmatch(r"AVG-(\d+)", code, flags=re.IGNORECASE)
# # #         if match:
# # #             highest_number = max(highest_number, int(match.group(1)))

# # #     return f"{prefix}{highest_number + 1:06d}"


# # # # ==================================================
# # # # STOCK CALCULATION
# # # # ==================================================

# # # def _get_stock_summary(stock_rows):
# # #     total_current = ZERO
# # #     total_available = ZERO
# # #     total_minimum = ZERO

# # #     for stock in stock_rows:
# # #         movements = getattr(stock, "list_movements", None)

# # #         if movements is not None:
# # #             received = sum(
# # #                 (
# # #                     m.quantity for m in movements
# # #                     if m.movement_type in (
# # #                         "PURCHASE_RECEIPT",
# # #                         "ADJUSTMENT_IN",
# # #                         "TRANSFER_IN",
# # #                     )
# # #                 ),
# # #                 ZERO,
# # #             )
# # #             issued = sum(
# # #                 (
# # #                     m.quantity for m in movements
# # #                     if m.movement_type in (
# # #                         "SALES_ISSUE",
# # #                         "ADJUSTMENT_OUT",
# # #                         "TRANSFER_OUT",
# # #                     )
# # #                 ),
# # #                 ZERO,
# # #             )
# # #             current = stock.opening_stock + received - issued
# # #             available = max(
# # #                 current - stock.reserved_quantity - stock.qc_hold_quantity,
# # #                 ZERO,
# # #             )
# # #         else:
# # #             current = stock.current_stock
# # #             available = stock.available_to_sell

# # #         total_current += current
# # #         total_available += available
# # #         total_minimum += stock.minimum_stock

# # #     if total_available <= ZERO:
# # #         stock_status = "OUT_OF_STOCK"
# # #     elif total_available <= total_minimum:
# # #         stock_status = "LOW_STOCK"
# # #     else:
# # #         stock_status = "IN_STOCK"

# # #     return {
# # #         "current_stock": total_current,
# # #         "available_stock": total_available,
# # #         "minimum_stock": total_minimum,
# # #         "stock_status": stock_status,
# # #     }


# # # # ==================================================
# # # # WAREHOUSE STOCK SYNC
# # # # ==================================================

# # # def _sync_warehouse_stock(product):
# # #     warehouse = product.warehouse
# # #     if not warehouse:
# # #         return

# # #     stock, created = WarehouseStock.objects.get_or_create(
# # #         product=product,
# # #         warehouse=warehouse,
# # #         defaults={
# # #             "opening_stock": product.opening_stock or ZERO,
# # #             "minimum_stock": product.minimum_stock or ZERO,
# # #             "reorder_quantity": product.reorder_quantity or ZERO,
# # #         },
# # #     )

# # #     if created:
# # #         return

# # #     stock.minimum_stock = product.minimum_stock or ZERO
# # #     stock.reorder_quantity = product.reorder_quantity or ZERO

# # #     if not stock.movements.exists():
# # #         stock.opening_stock = product.opening_stock or ZERO

# # #     stock.save(update_fields=[
# # #         "minimum_stock",
# # #         "reorder_quantity",
# # #         "opening_stock",
# # #         "updated_at",
# # #     ])


# # # # ==================================================
# # # # PRODUCT LIST
# # # # ==================================================

# # # @login_required
# # # def product_list(request):
# # #     _require_active_user(request.user)

# # #     query = request.GET.get("q", "").strip()
# # #     material_type = request.GET.get("material_type", "").strip()
# # #     stock_status = request.GET.get("stock_status", "").strip()
# # #     core_group = request.GET.get("core_group", "").strip()
# # #     brand = request.GET.get("brand", "").strip()
# # #     grade = request.GET.get("grade", "").strip()
# # #     condition = request.GET.get("condition", "").strip()
# # #     form_value = request.GET.get("form", "").strip()
# # #     colour = request.GET.get("colour", "").strip()
# # #     warehouse = request.GET.get("warehouse", "").strip()
# # #     status = request.GET.get("status", "").strip()

# # #     allowed = _allowed_warehouses(request.user)
# # #     visible = _visible_products(request.user)

# # #     stock_queryset = WarehouseStock.objects.filter(
# # #         warehouse__in=allowed
# # #     ).prefetch_related(
# # #         Prefetch("movements", to_attr="list_movements")
# # #     )

# # #     products = visible.prefetch_related(
# # #         Prefetch(
# # #             "warehouse_stocks",
# # #             queryset=stock_queryset,
# # #             to_attr="visible_warehouse_stocks",
# # #         )
# # #     )

# # #     if query:
# # #         products = products.filter(
# # #             Q(code__icontains=query)
# # #             | Q(name__icontains=query)
# # #             | Q(material_type__icontains=query)
# # #             | Q(core_group__icontains=query)
# # #             | Q(brand__icontains=query)
# # #             | Q(manufacturer__icontains=query)
# # #             | Q(grade__icontains=query)
# # #             | Q(condition__icontains=query)
# # #             | Q(form__icontains=query)
# # #             | Q(colour__icontains=query)
# # #             | Q(batch_lot_number__icontains=query)
# # #         )

# # #     if material_type:
# # #         products = products.filter(material_type=material_type)
# # #     if core_group:
# # #         products = products.filter(core_group=core_group)
# # #     if brand:
# # #         products = products.filter(brand=brand)
# # #     if grade:
# # #         products = products.filter(grade=grade)
# # #     if condition:
# # #         products = products.filter(condition=condition)
# # #     if form_value:
# # #         products = products.filter(form=form_value)
# # #     if colour:
# # #         products = products.filter(colour=colour)

# # #     if warehouse:
# # #         if warehouse in allowed:
# # #             products = products.filter(
# # #                 Q(warehouse=warehouse)
# # #                 | Q(warehouse_stocks__warehouse=warehouse)
# # #             ).distinct()
# # #         else:
# # #             products = products.none()

# # #     if status:
# # #         products = products.filter(status=status)

# # #     products = products.order_by("code").distinct()

# # #     product_rows = []
# # #     for product in products:
# # #         stock_rows = list(
# # #             getattr(product, "visible_warehouse_stocks", [])
# # #         )
# # #         if warehouse:
# # #             stock_rows = [
# # #                 s for s in stock_rows if s.warehouse == warehouse
# # #             ]

# # #         stock_summary = _get_stock_summary(stock_rows)
# # #         product.current_stock_display = stock_summary["current_stock"]
# # #         product.available_stock_display = stock_summary["available_stock"]
# # #         product.minimum_stock_display = stock_summary["minimum_stock"]
# # #         product.calculated_stock_status = stock_summary["stock_status"]

# # #         if warehouse:
# # #             product.list_warehouse_display = WAREHOUSE_LABELS.get(
# # #                 warehouse, warehouse
# # #             )
# # #         elif len(stock_rows) == 1:
# # #             product.list_warehouse_display = WAREHOUSE_LABELS.get(
# # #                 stock_rows[0].warehouse, stock_rows[0].warehouse
# # #             )
# # #         elif len(stock_rows) > 1:
# # #             product.list_warehouse_display = "Multiple Warehouses"
# # #         else:
# # #             product.list_warehouse_display = product.get_warehouse_display()

# # #         if stock_status and product.calculated_stock_status != stock_status:
# # #             continue

# # #         product_rows.append(product)

# # #     active_count = sum(1 for p in product_rows if p.status == "Active")
# # #     inactive_count = sum(1 for p in product_rows if p.status == "Inactive")

# # #     profile = _profile(request.user)
# # #     can_edit_products = (
# # #         request.user.is_superuser
# # #         or (profile and profile.role in PRODUCT_EDIT_ROLES)
# # #     )

# # #     context = {
# # #         "products": product_rows,
# # #         "query": query,
# # #         "active_count": active_count,
# # #         "inactive_count": inactive_count,
# # #         "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
# # #         "stock_status_choices": STOCK_STATUS_CHOICES,
# # #         "core_groups": (
# # #             visible.exclude(core_group="")
# # #             .values_list("core_group", flat=True)
# # #             .distinct().order_by("core_group")
# # #         ),
# # #         "brands": (
# # #             visible.exclude(brand="")
# # #             .values_list("brand", flat=True)
# # #             .distinct().order_by("brand")
# # #         ),
# # #         "grades": (
# # #             visible.exclude(grade="")
# # #             .values_list("grade", flat=True)
# # #             .distinct().order_by("grade")
# # #         ),
# # #         "colours": (
# # #             visible.exclude(colour="")
# # #             .values_list("colour", flat=True)
# # #             .distinct().order_by("colour")
# # #         ),
# # #         "condition_choices": Product.CONDITION_CHOICES,
# # #         "form_choices": Product.FORM_CHOICES,
# # #         "warehouse_choices": [
# # #             (v, l) for v, l in WAREHOUSE_CHOICES if v in allowed
# # #         ],
# # #         "status_choices": Product.STATUS_CHOICES,
# # #         "selected_material_type": material_type,
# # #         "selected_stock_status": stock_status,
# # #         "selected_core_group": core_group,
# # #         "selected_brand": brand,
# # #         "selected_grade": grade,
# # #         "selected_condition": condition,
# # #         "selected_form": form_value,
# # #         "selected_colour": colour,
# # #         "selected_warehouse": warehouse,
# # #         "selected_status": status,
# # #         "can_edit_products": can_edit_products,
# # #     }

# # #     return render(request, "products/product_list.html", context)


# # # # ==================================================
# # # # CREATE PRODUCT
# # # # ==================================================

# # # @login_required
# # # def product_create(request):
# # #     _require_product_edit(request.user)
# # #     allowed = _allowed_warehouses(request.user)

# # #     initial_data = {
# # #         "condition": "Virgin",
# # #         "form": "Pellets / Granules",
# # #         "status": "Active",
# # #         "base_uom": "KG",
# # #         "opening_stock": 0,
# # #         "minimum_stock": 0,
# # #         "reorder_quantity": 0,
# # #         "batch_tracking": True,
# # #         "qc_required": True,
# # #     }

# # #     if len(allowed) == 1:
# # #         initial_data["warehouse"] = allowed[0]

# # #     if request.method == "POST":
# # #         form = ProductForm(
# # #             request.POST,
# # #             allowed_warehouses=allowed,
# # #             initial=initial_data,
# # #         )
# # #         stock_formset = WarehouseStockFormSet(
# # #             request.POST,
# # #             prefix="stock",
# # #         )

# # #         if form.is_valid() and stock_formset.is_valid():
# # #             try:
# # #                 with transaction.atomic():
# # #                     product = form.save(commit=False)
# # #                     product.code = _generate_product_code()
# # #                     product.save()
# # #                     form.save_m2m()

# # #                     stock_formset.instance = product
# # #                     stock_formset.save()

# # #                     _sync_warehouse_stock(product)

# # #                 messages.success(
# # #                     request,
# # #                     f"Product {product.code} created successfully.",
# # #                 )
# # #                 return redirect("product_detail", pk=product.pk)

# # #             except IntegrityError:
# # #                 logger.exception("Product creation integrity error.")
# # #                 messages.error(
# # #                     request,
# # #                     "Product could not be created because of a database "
# # #                     "conflict. Please try again.",
# # #                 )
# # #             except Exception:
# # #                 logger.exception("Product creation failed.")
# # #                 messages.error(
# # #                     request,
# # #                     "Product creation failed. Please check the server error log.",
# # #                 )
# # #     else:
# # #         form = ProductForm(
# # #             allowed_warehouses=allowed,
# # #             initial=initial_data,
# # #         )
# # #         stock_formset = WarehouseStockFormSet(prefix="stock")

# # #     return render(
# # #         request,
# # #         "products/product_form.html",
# # #         {
# # #             "form": form,
# # #             "stock_formset": stock_formset,
# # #             "page_title": "Add Product",
# # #             "is_edit": False,
# # #         },
# # #     )


# # # # ==================================================
# # # # EDIT PRODUCT  (FIXED — saves ALL fields)
# # # # ==================================================

# # # @login_required
# # # def product_edit(request, pk):
# # #     _require_product_edit(request.user)

# # #     product = get_object_or_404(
# # #         _visible_products(request.user),
# # #         pk=pk,
# # #     )

# # #     allowed = _allowed_warehouses(request.user)

# # #     if request.method == "POST":
# # #         form = ProductForm(
# # #             request.POST,
# # #             instance=product,
# # #             allowed_warehouses=allowed,
# # #         )
# # #         stock_formset = WarehouseStockFormSet(
# # #             request.POST,
# # #             instance=product,
# # #             prefix="stock",
# # #         )

# # #         if form.is_valid() and stock_formset.is_valid():
# # #             try:
# # #                 with transaction.atomic():
# # #                     # Save form directly on the fetched product instance.
# # #                     # DO NOT re-fetch / reassign form.instance here —
# # #                     # that drops optional fields in Django.
# # #                     updated_product = form.save(commit=False)
# # #                     updated_product.code = product.code
# # #                     updated_product.save()

# # #                     form.save_m2m()

# # #                     # Save warehouse rows on the same saved product.
# # #                     stock_formset.instance = updated_product
# # #                     stock_formset.save()

# # #                     # Sync default warehouse record from product fields.
# # #                     _sync_warehouse_stock(updated_product)

# # #                 messages.success(
# # #                     request,
# # #                     f"Product {updated_product.code} updated successfully.",
# # #                 )
# # #                 return redirect("product_detail", pk=updated_product.pk)

# # #             except IntegrityError:
# # #                 logger.exception(
# # #                     "Product update integrity error for product %s.", pk,
# # #                 )
# # #                 messages.error(
# # #                     request,
# # #                     "Product update failed because of a database "
# # #                     "integrity conflict.",
# # #                 )
# # #             except Exception:
# # #                 logger.exception(
# # #                     "Product update failed for product %s.", pk,
# # #                 )
# # #                 messages.error(
# # #                     request,
# # #                     "Product update failed. Please check the server error log.",
# # #                 )
# # #         else:
# # #             messages.error(
# # #                 request,
# # #                 "Product was not updated. Please correct the highlighted "
# # #                 "form errors.",
# # #             )
# # #     else:
# # #         form = ProductForm(
# # #             instance=product,
# # #             allowed_warehouses=allowed,
# # #         )
# # #         stock_formset = WarehouseStockFormSet(
# # #             instance=product,
# # #             prefix="stock",
# # #         )

# # #     return render(
# # #         request,
# # #         "products/product_form.html",
# # #         {
# # #             "form": form,
# # #             "stock_formset": stock_formset,
# # #             "product": product,
# # #             "page_title": f"Edit {product.code}",
# # #             "is_edit": True,
# # #         },
# # #     )


# # # # ==================================================
# # # # PRODUCT DETAIL
# # # # ==================================================

# # # @login_required
# # # def product_detail(request, pk):
# # #     _require_active_user(request.user)

# # #     product = get_object_or_404(
# # #         _visible_products(request.user),
# # #         pk=pk,
# # #     )

# # #     allowed = _allowed_warehouses(request.user)
# # #     stock_rows = (
# # #         product.warehouse_stocks
# # #         .filter(warehouse__in=allowed)
# # #         .order_by("warehouse")
# # #     )

# # #     profile = _profile(request.user)
# # #     can_edit_products = (
# # #         request.user.is_superuser
# # #         or (profile and profile.role in PRODUCT_EDIT_ROLES)
# # #     )

# # #     return render(
# # #         request,
# # #         "products/product_detail.html",
# # #         {
# # #             "product": product,
# # #             "stock_rows": stock_rows,
# # #             "can_edit_products": can_edit_products,
# # #         },
# # #     )


# # # # ==================================================
# # # # DELETE PRODUCT
# # # # ==================================================

# # # @login_required
# # # def product_delete(request, pk):
# # #     _require_product_edit(request.user)

# # #     product = get_object_or_404(
# # #         _visible_products(request.user),
# # #         pk=pk,
# # #     )

# # #     if request.method == "POST":
# # #         code = product.code
# # #         try:
# # #             with transaction.atomic():
# # #                 product.delete()
# # #             messages.success(
# # #                 request,
# # #                 f"Product {code} deleted successfully.",
# # #             )
# # #         except ProtectedError:
# # #             messages.error(
# # #                 request,
# # #                 "This product is linked to stock or purchase records "
# # #                 "and cannot be deleted.",
# # #             )
# # #         except Exception:
# # #             logger.exception(
# # #                 "Product deletion failed for product %s.", pk,
# # #             )
# # #             messages.error(
# # #                 request,
# # #                 "Product deletion failed. Please check the server error log.",
# # #             )
# # #         return redirect("product_list")

# # #     return render(
# # #         request,
# # #         "products/product_confirm_delete.html",
# # #         {"product": product},
# # #     )













# # # # ==================================================
# # # # ROOT DASHBOARD (landing page after login)
# # # # ==================================================

# # # from django.shortcuts import render
# # # from django.contrib.auth.decorators import login_required
# # # from django.db.models import Count, Sum, Q
# # # from django.utils import timezone


# # # @login_required
# # # def root_dashboard(request):
# # #     """
# # #     Home page shown right after login.
# # #     Shows summary cards for Products, Purchasing, Sales
# # #     plus the shared navbar.
# # #     """
# # #     _require_active_user(request.user)

# # #     # ---- lazy imports to avoid circular imports ----
# # #     from products.models import Product, WarehouseStock
# # #     try:
# # #         from purchase_management.models import (
# # #             PurchaseOrder, GoodsReceipt, Supplier,
# # #         )
# # #     except Exception:
# # #         PurchaseOrder = GoodsReceipt = Supplier = None
# # #     try:
# # #         from sales.models import (
# # #             Customer, SalesOrder, DeliveryOrder, SalesInvoice,
# # #         )
# # #     except Exception:
# # #         Customer = SalesOrder = DeliveryOrder = SalesInvoice = None

# # #     profile = _profile(request.user)
# # #     role = profile.role if profile else ""
# # #     is_admin = request.user.is_superuser or role in ADMIN_ROLES

# # #     # ---------- Product summary ----------
# # #     visible = _visible_products(request.user)
# # #     product_stats = {
# # #         "total": visible.count(),
# # #         "active": visible.filter(status="Active").count(),
# # #         "low_stock": 0,
# # #         "out_of_stock": 0,
# # #     }

# # #     # ---------- Purchase summary ----------
# # #     purchase_stats = {
# # #         "suppliers": 0,
# # #         "open_pos": 0,
# # #         "pending_grns": 0,
# # #         "completed_grns": 0,
# # #     }
# # #     if PurchaseOrder is not None:
# # #         purchase_stats["suppliers"] = Supplier.objects.filter(
# # #             is_active=True
# # #         ).count()
# # #         purchase_stats["open_pos"] = PurchaseOrder.objects.filter(
# # #             status__in=["OPEN", "PARTIAL"]
# # #         ).count()
# # #         purchase_stats["pending_grns"] = GoodsReceipt.objects.filter(
# # #             status__in=["PENDING", "RECEIVING"]
# # #         ).count()
# # #         purchase_stats["completed_grns"] = GoodsReceipt.objects.filter(
# # #             status="COMPLETED"
# # #         ).count()

# # #     # ---------- Sales summary ----------
# # #     sales_stats = {
# # #         "customers": 0,
# # #         "open_orders": 0,
# # #         "delivery_orders": 0,
# # #         "invoices": 0,
# # #     }
# # #     if Customer is not None:
# # #         sales_stats["customers"] = Customer.objects.filter(
# # #             status="ACTIVE"
# # #         ).count()
# # #         sales_stats["open_orders"] = SalesOrder.objects.exclude(
# # #             status__in=["DELIVERED", "CANCELLED"]
# # #         ).count()
# # #         sales_stats["delivery_orders"] = DeliveryOrder.objects.exclude(
# # #             status="CANCELLED"
# # #         ).count()
# # #         sales_stats["invoices"] = SalesInvoice.objects.exclude(
# # #             status="CANCELLED"
# # #         ).count()

# # #     context = {
# # #         "page_title": "Dashboard",
# # #         "profile": profile,
# # #         "role": role,
# # #         "is_admin": is_admin,
# # #         "product_stats": product_stats,
# # #         "purchase_stats": purchase_stats,
# # #         "sales_stats": sales_stats,
# # #         # nav helpers
# # #         "can_view_products": True,
# # #         "can_view_purchase": PurchaseOrder is not None,
# # #         "can_view_sales": Customer is not None,
# # #     }
# # #     return render(request, "products/dashboard.html", context)


















# # #======================================dashboard update ====================================================










# #  #products/views.py


# # import logging
# # import re
# # from decimal import Decimal

# # from django.contrib import messages
# # from django.contrib.auth.decorators import login_required
# # from django.core.exceptions import PermissionDenied
# # from django.db import IntegrityError, transaction
# # from django.db.models import Q, Prefetch
# # from django.db.models.deletion import ProtectedError
# # from django.shortcuts import get_object_or_404, redirect, render

# # from .forms import ProductForm, WarehouseStockFormSet
# # from .models import Product, WarehouseStock


# # logger = logging.getLogger(__name__)


# # # ==================================================
# # # CONSTANTS
# # # ==================================================

# # ADMIN_ROLES = {
# #     "SYSTEM_ADMIN",
# #     "HEAD_OFFICE_ADMIN",
# # }

# # PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
# #     "PURCHASE_MANAGER",
# # }

# # WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES
# # WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

# # STOCK_STATUS_CHOICES = [
# #     ("IN_STOCK", "In Stock"),
# #     ("LOW_STOCK", "Low Stock"),
# #     ("OUT_OF_STOCK", "Out of Stock"),
# # ]

# # ZERO = Decimal("0")


# # # ==================================================
# # # USER & PERMISSION HELPERS
# # # ==================================================

# # def _profile(user):
# #     try:
# #         profile = user.profile
# #         if profile and profile.is_active:
# #             return profile
# #     except Exception:
# #         return None
# #     return None


# # def _allowed_warehouses(user):
# #     if user.is_superuser:
# #         return [value for value, label in WAREHOUSE_CHOICES]

# #     profile = _profile(user)
# #     if not profile:
# #         return []

# #     if profile.role in ADMIN_ROLES:
# #         return [value for value, label in WAREHOUSE_CHOICES]

# #     physical_warehouses = [value for value, label in WAREHOUSE_CHOICES]
# #     if profile.location in physical_warehouses:
# #         return [profile.location]

# #     return []


# # def _require_active_user(user):
# #     if user.is_superuser:
# #         return
# #     if not _profile(user):
# #         raise PermissionDenied(
# #             "Your account is inactive or your user profile is missing."
# #         )


# # def _require_product_edit(user):
# #     _require_active_user(user)
# #     if user.is_superuser:
# #         return
# #     profile = _profile(user)
# #     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
# #         raise PermissionDenied(
# #             "You do not have permission to manage Product Master."
# #         )


# # def _visible_products(user):
# #     _require_active_user(user)
# #     if user.is_superuser:
# #         return Product.objects.all()

# #     profile = _profile(user)
# #     if profile and profile.role in ADMIN_ROLES:
# #         return Product.objects.all()

# #     allowed = _allowed_warehouses(user)
# #     if not allowed:
# #         return Product.objects.none()

# #     return Product.objects.filter(
# #         Q(warehouse__in=allowed)
# #         | Q(warehouse_stocks__warehouse__in=allowed)
# #     ).distinct()


# # # ==================================================
# # # AUTOMATIC AVG PRODUCT CODE
# # # ==================================================

# # def _generate_product_code():
# #     prefix = "AVG-"
# #     existing_codes = Product.objects.filter(
# #         code__startswith=prefix
# #     ).values_list("code", flat=True)

# #     highest_number = 0
# #     for code in existing_codes:
# #         match = re.fullmatch(r"AVG-(\d+)", code, flags=re.IGNORECASE)
# #         if match:
# #             highest_number = max(highest_number, int(match.group(1)))

# #     return f"{prefix}{highest_number + 1:06d}"


# # # ==================================================
# # # STOCK CALCULATION
# # # ==================================================

# # def _get_stock_summary(stock_rows):
# #     total_current = ZERO
# #     total_available = ZERO
# #     total_minimum = ZERO

# #     for stock in stock_rows:
# #         movements = getattr(stock, "list_movements", None)

# #         if movements is not None:
# #             received = sum(
# #                 (
# #                     m.quantity for m in movements
# #                     if m.movement_type in (
# #                         "PURCHASE_RECEIPT",
# #                         "ADJUSTMENT_IN",
# #                         "TRANSFER_IN",
# #                     )
# #                 ),
# #                 ZERO,
# #             )
# #             issued = sum(
# #                 (
# #                     m.quantity for m in movements
# #                     if m.movement_type in (
# #                         "SALES_ISSUE",
# #                         "ADJUSTMENT_OUT",
# #                         "TRANSFER_OUT",
# #                     )
# #                 ),
# #                 ZERO,
# #             )
# #             current = stock.opening_stock + received - issued
# #             available = max(
# #                 current - stock.reserved_quantity - stock.qc_hold_quantity,
# #                 ZERO,
# #             )
# #         else:
# #             current = stock.current_stock
# #             available = stock.available_to_sell

# #         total_current += current
# #         total_available += available
# #         total_minimum += stock.minimum_stock

# #     if total_available <= ZERO:
# #         stock_status = "OUT_OF_STOCK"
# #     elif total_available <= total_minimum:
# #         stock_status = "LOW_STOCK"
# #     else:
# #         stock_status = "IN_STOCK"

# #     return {
# #         "current_stock": total_current,
# #         "available_stock": total_available,
# #         "minimum_stock": total_minimum,
# #         "stock_status": stock_status,
# #     }


# # # ==================================================
# # # WAREHOUSE STOCK SYNC
# # # ==================================================

# # def _sync_warehouse_stock(product):
# #     warehouse = product.warehouse
# #     if not warehouse:
# #         return

# #     stock, created = WarehouseStock.objects.get_or_create(
# #         product=product,
# #         warehouse=warehouse,
# #         defaults={
# #             "opening_stock": product.opening_stock or ZERO,
# #             "minimum_stock": product.minimum_stock or ZERO,
# #             "reorder_quantity": product.reorder_quantity or ZERO,
# #         },
# #     )

# #     if created:
# #         return

# #     stock.minimum_stock = product.minimum_stock or ZERO
# #     stock.reorder_quantity = product.reorder_quantity or ZERO

# #     if not stock.movements.exists():
# #         stock.opening_stock = product.opening_stock or ZERO

# #     stock.save(update_fields=[
# #         "minimum_stock",
# #         "reorder_quantity",
# #         "opening_stock",
# #         "updated_at",
# #     ])


# # # ==================================================
# # # PRODUCT LIST
# # # ==================================================

# # @login_required
# # def product_list(request):
# #     _require_active_user(request.user)

# #     query = request.GET.get("q", "").strip()
# #     material_type = request.GET.get("material_type", "").strip()
# #     stock_status = request.GET.get("stock_status", "").strip()
# #     core_group = request.GET.get("core_group", "").strip()
# #     brand = request.GET.get("brand", "").strip()
# #     grade = request.GET.get("grade", "").strip()
# #     condition = request.GET.get("condition", "").strip()
# #     form_value = request.GET.get("form", "").strip()
# #     colour = request.GET.get("colour", "").strip()
# #     warehouse = request.GET.get("warehouse", "").strip()
# #     status = request.GET.get("status", "").strip()

# #     allowed = _allowed_warehouses(request.user)
# #     visible = _visible_products(request.user)

# #     stock_queryset = WarehouseStock.objects.filter(
# #         warehouse__in=allowed
# #     ).prefetch_related(
# #         Prefetch("movements", to_attr="list_movements")
# #     )

# #     products = visible.prefetch_related(
# #         Prefetch(
# #             "warehouse_stocks",
# #             queryset=stock_queryset,
# #             to_attr="visible_warehouse_stocks",
# #         )
# #     )

# #     if query:
# #         products = products.filter(
# #             Q(code__icontains=query)
# #             | Q(name__icontains=query)
# #             | Q(material_type__icontains=query)
# #             | Q(core_group__icontains=query)
# #             | Q(brand__icontains=query)
# #             | Q(manufacturer__icontains=query)
# #             | Q(grade__icontains=query)
# #             | Q(condition__icontains=query)
# #             | Q(form__icontains=query)
# #             | Q(colour__icontains=query)
# #             | Q(batch_lot_number__icontains=query)
# #         )

# #     if material_type:
# #         products = products.filter(material_type=material_type)
# #     if core_group:
# #         products = products.filter(core_group=core_group)
# #     if brand:
# #         products = products.filter(brand=brand)
# #     if grade:
# #         products = products.filter(grade=grade)
# #     if condition:
# #         products = products.filter(condition=condition)
# #     if form_value:
# #         products = products.filter(form=form_value)
# #     if colour:
# #         products = products.filter(colour=colour)

# #     if warehouse:
# #         if warehouse in allowed:
# #             products = products.filter(
# #                 Q(warehouse=warehouse)
# #                 | Q(warehouse_stocks__warehouse=warehouse)
# #             ).distinct()
# #         else:
# #             products = products.none()

# #     if status:
# #         products = products.filter(status=status)

# #     products = products.order_by("code").distinct()

# #     product_rows = []
# #     for product in products:
# #         stock_rows = list(
# #             getattr(product, "visible_warehouse_stocks", [])
# #         )
# #         if warehouse:
# #             stock_rows = [
# #                 s for s in stock_rows if s.warehouse == warehouse
# #             ]

# #         stock_summary = _get_stock_summary(stock_rows)
# #         product.current_stock_display = stock_summary["current_stock"]
# #         product.available_stock_display = stock_summary["available_stock"]
# #         product.minimum_stock_display = stock_summary["minimum_stock"]
# #         product.calculated_stock_status = stock_summary["stock_status"]

# #         if warehouse:
# #             product.list_warehouse_display = WAREHOUSE_LABELS.get(
# #                 warehouse, warehouse
# #             )
# #         elif len(stock_rows) == 1:
# #             product.list_warehouse_display = WAREHOUSE_LABELS.get(
# #                 stock_rows[0].warehouse, stock_rows[0].warehouse
# #             )
# #         elif len(stock_rows) > 1:
# #             product.list_warehouse_display = "Multiple Warehouses"
# #         else:
# #             product.list_warehouse_display = product.get_warehouse_display()

# #         if stock_status and product.calculated_stock_status != stock_status:
# #             continue

# #         product_rows.append(product)

# #     active_count = sum(1 for p in product_rows if p.status == "Active")
# #     inactive_count = sum(1 for p in product_rows if p.status == "Inactive")

# #     profile = _profile(request.user)
# #     can_edit_products = (
# #         request.user.is_superuser
# #         or (profile and profile.role in PRODUCT_EDIT_ROLES)
# #     )

# #     context = {
# #         "products": product_rows,
# #         "query": query,
# #         "active_count": active_count,
# #         "inactive_count": inactive_count,
# #         "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
# #         "stock_status_choices": STOCK_STATUS_CHOICES,
# #         "core_groups": (
# #             visible.exclude(core_group="")
# #             .values_list("core_group", flat=True)
# #             .distinct().order_by("core_group")
# #         ),
# #         "brands": (
# #             visible.exclude(brand="")
# #             .values_list("brand", flat=True)
# #             .distinct().order_by("brand")
# #         ),
# #         "grades": (
# #             visible.exclude(grade="")
# #             .values_list("grade", flat=True)
# #             .distinct().order_by("grade")
# #         ),
# #         "colours": (
# #             visible.exclude(colour="")
# #             .values_list("colour", flat=True)
# #             .distinct().order_by("colour")
# #         ),
# #         "condition_choices": Product.CONDITION_CHOICES,
# #         "form_choices": Product.FORM_CHOICES,
# #         "warehouse_choices": [
# #             (v, l) for v, l in WAREHOUSE_CHOICES if v in allowed
# #         ],
# #         "status_choices": Product.STATUS_CHOICES,
# #         "selected_material_type": material_type,
# #         "selected_stock_status": stock_status,
# #         "selected_core_group": core_group,
# #         "selected_brand": brand,
# #         "selected_grade": grade,
# #         "selected_condition": condition,
# #         "selected_form": form_value,
# #         "selected_colour": colour,
# #         "selected_warehouse": warehouse,
# #         "selected_status": status,
# #         "can_edit_products": can_edit_products,
# #     }

# #     return render(request, "products/product_list.html", context)


# # # ==================================================
# # # CREATE PRODUCT
# # # ==================================================

# # @login_required
# # def product_create(request):
# #     _require_product_edit(request.user)
# #     allowed = _allowed_warehouses(request.user)

# #     initial_data = {
# #         "condition": "Virgin",
# #         "form": "Pellets / Granules",
# #         "status": "Active",
# #         "base_uom": "KG",
# #         "opening_stock": 0,
# #         "minimum_stock": 0,
# #         "reorder_quantity": 0,
# #         "batch_tracking": True,
# #         "qc_required": True,
# #     }

# #     if len(allowed) == 1:
# #         initial_data["warehouse"] = allowed[0]

# #     if request.method == "POST":
# #         form = ProductForm(
# #             request.POST,
# #             allowed_warehouses=allowed,
# #             initial=initial_data,
# #         )
# #         stock_formset = WarehouseStockFormSet(
# #             request.POST,
# #             prefix="stock",
# #         )

# #         if form.is_valid() and stock_formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     product = form.save(commit=False)
# #                     product.code = _generate_product_code()
# #                     product.save()
# #                     form.save_m2m()

# #                     stock_formset.instance = product
# #                     stock_formset.save()

# #                     _sync_warehouse_stock(product)

# #                 messages.success(
# #                     request,
# #                     f"Product {product.code} created successfully.",
# #                 )
# #                 return redirect("product_detail", pk=product.pk)

# #             except IntegrityError:
# #                 logger.exception("Product creation integrity error.")
# #                 messages.error(
# #                     request,
# #                     "Product could not be created because of a database "
# #                     "conflict. Please try again.",
# #                 )
# #             except Exception:
# #                 logger.exception("Product creation failed.")
# #                 messages.error(
# #                     request,
# #                     "Product creation failed. Please check the server error log.",
# #                 )
# #     else:
# #         form = ProductForm(
# #             allowed_warehouses=allowed,
# #             initial=initial_data,
# #         )
# #         stock_formset = WarehouseStockFormSet(prefix="stock")

# #     return render(
# #         request,
# #         "products/product_form.html",
# #         {
# #             "form": form,
# #             "stock_formset": stock_formset,
# #             "page_title": "Add Product",
# #             "is_edit": False,
# #         },
# #     )


# # # ==================================================
# # # EDIT PRODUCT  (FIXED — saves ALL fields)
# # # ==================================================

# # @login_required
# # def product_edit(request, pk):
# #     _require_product_edit(request.user)

# #     product = get_object_or_404(
# #         _visible_products(request.user),
# #         pk=pk,
# #     )

# #     allowed = _allowed_warehouses(request.user)

# #     if request.method == "POST":
# #         form = ProductForm(
# #             request.POST,
# #             instance=product,
# #             allowed_warehouses=allowed,
# #         )
# #         stock_formset = WarehouseStockFormSet(
# #             request.POST,
# #             instance=product,
# #             prefix="stock",
# #         )

# #         if form.is_valid() and stock_formset.is_valid():
# #             try:
# #                 with transaction.atomic():
# #                     # Save form directly on the fetched product instance.
# #                     # DO NOT re-fetch / reassign form.instance here —
# #                     # that drops optional fields in Django.
# #                     updated_product = form.save(commit=False)
# #                     updated_product.code = product.code
# #                     updated_product.save()

# #                     form.save_m2m()

# #                     # Save warehouse rows on the same saved product.
# #                     stock_formset.instance = updated_product
# #                     stock_formset.save()

# #                     # Sync default warehouse record from product fields.
# #                     _sync_warehouse_stock(updated_product)

# #                 messages.success(
# #                     request,
# #                     f"Product {updated_product.code} updated successfully.",
# #                 )
# #                 return redirect("product_detail", pk=updated_product.pk)

# #             except IntegrityError:
# #                 logger.exception(
# #                     "Product update integrity error for product %s.", pk,
# #                 )
# #                 messages.error(
# #                     request,
# #                     "Product update failed because of a database "
# #                     "integrity conflict.",
# #                 )
# #             except Exception:
# #                 logger.exception(
# #                     "Product update failed for product %s.", pk,
# #                 )
# #                 messages.error(
# #                     request,
# #                     "Product update failed. Please check the server error log.",
# #                 )
# #         else:
# #             messages.error(
# #                 request,
# #                 "Product was not updated. Please correct the highlighted "
# #                 "form errors.",
# #             )
# #     else:
# #         form = ProductForm(
# #             instance=product,
# #             allowed_warehouses=allowed,
# #         )
# #         stock_formset = WarehouseStockFormSet(
# #             instance=product,
# #             prefix="stock",
# #         )

# #     return render(
# #         request,
# #         "products/product_form.html",
# #         {
# #             "form": form,
# #             "stock_formset": stock_formset,
# #             "product": product,
# #             "page_title": f"Edit {product.code}",
# #             "is_edit": True,
# #         },
# #     )


# # # ==================================================
# # # PRODUCT DETAIL
# # # ==================================================

# # @login_required
# # def product_detail(request, pk):
# #     _require_active_user(request.user)

# #     product = get_object_or_404(
# #         _visible_products(request.user),
# #         pk=pk,
# #     )

# #     allowed = _allowed_warehouses(request.user)
# #     stock_rows = (
# #         product.warehouse_stocks
# #         .filter(warehouse__in=allowed)
# #         .order_by("warehouse")
# #     )

# #     profile = _profile(request.user)
# #     can_edit_products = (
# #         request.user.is_superuser
# #         or (profile and profile.role in PRODUCT_EDIT_ROLES)
# #     )

# #     return render(
# #         request,
# #         "products/product_detail.html",
# #         {
# #             "product": product,
# #             "stock_rows": stock_rows,
# #             "can_edit_products": can_edit_products,
# #         },
# #     )


# # # ==================================================
# # # DELETE PRODUCT
# # # ==================================================

# # @login_required
# # def product_delete(request, pk):
# #     _require_product_edit(request.user)

# #     product = get_object_or_404(
# #         _visible_products(request.user),
# #         pk=pk,
# #     )

# #     if request.method == "POST":
# #         code = product.code
# #         try:
# #             with transaction.atomic():
# #                 product.delete()
# #             messages.success(
# #                 request,
# #                 f"Product {code} deleted successfully.",
# #             )
# #         except ProtectedError:
# #             messages.error(
# #                 request,
# #                 "This product is linked to stock or purchase records "
# #                 "and cannot be deleted.",
# #             )
# #         except Exception:
# #             logger.exception(
# #                 "Product deletion failed for product %s.", pk,
# #             )
# #             messages.error(
# #                 request,
# #                 "Product deletion failed. Please check the server error log.",
# #             )
# #         return redirect("product_list")

# #     return render(
# #         request,
# #         "products/product_confirm_delete.html",
# #         {"product": product},
# #     )

















# # @login_required
# # def root_dashboard(request):
# #     """
# #     Home page shown right after login.

# #     - Dropdown always lists ALL 3 warehouses.
# #     - Head-office / admin users can view any warehouse.
# #     - Warehouse-scoped users can only view their own warehouse;
# #       picking another warehouse shows an empty table (permission denied).
# #     - Status filter (IN / LOW / OUT) works within the selected warehouse.
# #     """
# #     _require_active_user(request.user)

# #     from products.models import Product, WarehouseStock
# #     try:
# #         from purchase_management.models import (
# #             PurchaseOrder, GoodsReceipt, Supplier,
# #         )
# #     except Exception:
# #         PurchaseOrder = GoodsReceipt = Supplier = None
# #     try:
# #         from sales.models import (
# #             Customer, SalesOrder, DeliveryOrder, SalesInvoice,
# #         )
# #     except Exception:
# #         Customer = SalesOrder = DeliveryOrder = SalesInvoice = None

# #     profile = _profile(request.user)
# #     role = profile.role if profile else ""
# #     is_admin = request.user.is_superuser or role in ADMIN_ROLES

# #     # ---- Permission helpers ----
# #     allowed_warehouses = _allowed_warehouses(request.user)
# #     is_head_office = is_admin or request.user.is_superuser

# #     # ---- Dropdown: ALL 3 warehouses always ----
# #     warehouse_choices = list(WAREHOUSE_CHOICES)
# #     all_warehouse_values = [v for v, _ in warehouse_choices]

# #     # ---- Selected warehouse ----
# #     selected_warehouse = request.GET.get("warehouse", "").strip()
# #     if selected_warehouse not in all_warehouse_values:
# #         # Default: first warehouse the user can actually see
# #         if allowed_warehouses:
# #             selected_warehouse = allowed_warehouses[0]
# #         else:
# #             selected_warehouse = all_warehouse_values[0] if all_warehouse_values else ""

# #     # ---- Can the user see this warehouse's data? ----
# #     can_view_selected = (
# #         is_head_office
# #         or selected_warehouse in allowed_warehouses
# #     )

# #     # ---- Status filter ----
# #     selected_status = request.GET.get("status", "ALL").strip().upper()
# #     if selected_status not in ("ALL", "IN", "LOW", "OUT"):
# #         selected_status = "ALL"

# #     # ---- Build rows ----
# #     all_rows = []
# #     total_available = ZERO
# #     total_minimum = ZERO
# #     total_opening = ZERO
# #     total_current = ZERO
# #     in_count = 0
# #     low_count = 0
# #     out_count = 0

# #     if selected_warehouse and can_view_selected:
# #         stock_qs = WarehouseStock.objects.filter(
# #             warehouse=selected_warehouse,
# #         ).select_related("product").prefetch_related("movements")

# #         for ws in stock_qs:
# #             product = ws.product
# #             opening = ws.opening_stock or ZERO
# #             minimum = ws.minimum_stock or ZERO
# #             reserved = ws.reserved_quantity or ZERO
# #             qc_hold = ws.qc_hold_quantity or ZERO

# #             received = ZERO
# #             issued = ZERO
# #             for m in ws.movements.all():
# #                 if m.movement_type in (
# #                     "PURCHASE_RECEIPT", "ADJUSTMENT_IN", "TRANSFER_IN",
# #                 ):
# #                     received += m.quantity
# #                 elif m.movement_type in (
# #                     "SALES_ISSUE", "ADJUSTMENT_OUT", "TRANSFER_OUT",
# #                 ):
# #                     issued += m.quantity

# #             current = opening + received - issued
# #             available = max(current - reserved - qc_hold, ZERO)

# #             if available <= ZERO:
# #                 status_key = "OUT"
# #                 out_count += 1
# #             elif available <= minimum:
# #                 status_key = "LOW"
# #                 low_count += 1
# #             else:
# #                 status_key = "IN"
# #                 in_count += 1

# #             total_available += available
# #             total_minimum += minimum
# #             total_opening += opening
# #             total_current += current

# #             all_rows.append({
# #                 "product": product,
# #                 "code": product.code,
# #                 "name": product.name,
# #                 "material": product.get_material_type_display() if product.material_type else "—",
# #                 "brand": product.brand or "—",
# #                 "grade": product.grade or "—",
# #                 "uom": product.base_uom or "KG",
# #                 "opening": opening,
# #                 "received": received,
# #                 "issued": issued,
# #                 "current": current,
# #                 "reserved": reserved,
# #                 "qc_hold": qc_hold,
# #                 "available": available,
# #                 "minimum": minimum,
# #                 "status": status_key,
# #             })

# #         all_rows.sort(key=lambda r: r["code"])

# #     # ---- Apply status filter ----
# #     if selected_status == "IN":
# #         filtered_rows = [r for r in all_rows if r["status"] == "IN"]
# #     elif selected_status == "LOW":
# #         filtered_rows = [r for r in all_rows if r["status"] == "LOW"]
# #     elif selected_status == "OUT":
# #         filtered_rows = [r for r in all_rows if r["status"] == "OUT"]
# #     else:
# #         filtered_rows = all_rows

# #     selected_label = dict(WAREHOUSE_CHOICES).get(selected_warehouse, selected_warehouse)

# #     stock_summary = {
# #         "count": len(all_rows),
# #         "filtered_count": len(filtered_rows),
# #         "total_available": total_available,
# #         "total_minimum": total_minimum,
# #         "total_opening": total_opening,
# #         "total_current": total_current,
# #         "low_count": low_count,
# #         "out_count": out_count,
# #         "in_count": in_count,
# #     }

# #     product_stats = {
# #         "total": _visible_products(request.user).count(),
# #         "active": _visible_products(request.user).filter(status="Active").count(),
# #     }

# #     # ---- Purchase summary ----
# #     purchase_stats = {"suppliers": 0, "open_pos": 0, "pending_grns": 0, "completed_grns": 0}
# #     if PurchaseOrder is not None:
# #         purchase_stats["suppliers"] = Supplier.objects.filter(is_active=True).count()
# #         purchase_stats["open_pos"] = PurchaseOrder.objects.filter(
# #             status__in=["OPEN", "PARTIAL"]
# #         ).count()
# #         purchase_stats["pending_grns"] = GoodsReceipt.objects.filter(
# #             status__in=["PENDING", "RECEIVING"]
# #         ).count()
# #         purchase_stats["completed_grns"] = GoodsReceipt.objects.filter(
# #             status="COMPLETED"
# #         ).count()

# #     # ---- Sales summary ----
# #     sales_stats = {"customers": 0, "open_orders": 0, "delivery_orders": 0, "invoices": 0}
# #     if Customer is not None:
# #         sales_stats["customers"] = Customer.objects.filter(status="ACTIVE").count()
# #         sales_stats["open_orders"] = SalesOrder.objects.exclude(
# #             status__in=["DELIVERED", "CANCELLED"]
# #         ).count()
# #         sales_stats["delivery_orders"] = DeliveryOrder.objects.exclude(
# #             status="CANCELLED"
# #         ).count()
# #         sales_stats["invoices"] = SalesInvoice.objects.exclude(
# #             status="CANCELLED"
# #         ).count()

# #     context = {
# #         "page_title": "Dashboard",
# #         "profile": profile,
# #         "role": role,
# #         "is_admin": is_admin,
# #         "product_stats": product_stats,
# #         "purchase_stats": purchase_stats,
# #         "sales_stats": sales_stats,
# #         "warehouse_choices": warehouse_choices,
# #         "selected_warehouse": selected_warehouse,
# #         "selected_warehouse_label": selected_label,
# #         "selected_status": selected_status,
# #         "can_view_selected": can_view_selected,
# #         "stock_rows": filtered_rows,
# #         "stock_summary": stock_summary,
# #         "can_view_products": True,
# #         "can_view_purchase": PurchaseOrder is not None,
# #         "can_view_sales": Customer is not None,
# #     }
# #     return render(request, "products/dashboard.html", context)



















# # products/views.py


# import logging
# import re
# from decimal import Decimal

# from django.contrib import messages
# from django.contrib.auth.decorators import login_required
# from django.core.exceptions import PermissionDenied
# from django.db import IntegrityError, transaction
# from django.db.models import Q, Prefetch
# from django.db.models.deletion import ProtectedError
# from django.shortcuts import get_object_or_404, redirect, render

# from .forms import ProductForm, WarehouseStockFormSet
# from .models import Product, WarehouseStock


# logger = logging.getLogger(__name__)


# # ==================================================
# # CONSTANTS
# # ==================================================

# ADMIN_ROLES = {
#     "SYSTEM_ADMIN",
#     "HEAD_OFFICE_ADMIN",
# }

# PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
#     "PURCHASE_MANAGER",
# }

# WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES
# WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

# STOCK_STATUS_CHOICES = [
#     ("IN_STOCK", "In Stock"),
#     ("LOW_STOCK", "Low Stock"),
#     ("OUT_OF_STOCK", "Out of Stock"),
# ]

# ZERO = Decimal("0")


# # ==================================================
# # USER & PERMISSION HELPERS
# # ==================================================

# def _profile(user):
#     try:
#         profile = user.profile
#         if profile and profile.is_active:
#             return profile
#     except Exception:
#         return None
#     return None


# def _allowed_warehouses(user):
#     if user.is_superuser:
#         return [value for value, label in WAREHOUSE_CHOICES]

#     profile = _profile(user)
#     if not profile:
#         return []

#     if profile.role in ADMIN_ROLES:
#         return [value for value, label in WAREHOUSE_CHOICES]

#     physical_warehouses = [value for value, label in WAREHOUSE_CHOICES]
#     if profile.location in physical_warehouses:
#         return [profile.location]

#     return []


# def _require_active_user(user):
#     if user.is_superuser:
#         return
#     if not _profile(user):
#         raise PermissionDenied(
#             "Your account is inactive or your user profile is missing."
#         )


# def _require_product_edit(user):
#     _require_active_user(user)
#     if user.is_superuser:
#         return
#     profile = _profile(user)
#     if not profile or profile.role not in PRODUCT_EDIT_ROLES:
#         raise PermissionDenied(
#             "You do not have permission to manage Product Master."
#         )


# def _visible_products(user):
#     _require_active_user(user)
#     if user.is_superuser:
#         return Product.objects.all()

#     profile = _profile(user)
#     if profile and profile.role in ADMIN_ROLES:
#         return Product.objects.all()

#     allowed = _allowed_warehouses(user)
#     if not allowed:
#         return Product.objects.none()

#     return Product.objects.filter(
#         Q(warehouse__in=allowed)
#         | Q(warehouse_stocks__warehouse__in=allowed)
#     ).distinct()


# # ==================================================
# # AUTOMATIC AVG PRODUCT CODE
# # ==================================================

# def _generate_product_code():
#     prefix = "AVG-"
#     existing_codes = Product.objects.filter(
#         code__startswith=prefix
#     ).values_list("code", flat=True)

#     highest_number = 0
#     for code in existing_codes:
#         match = re.fullmatch(r"AVG-(\d+)", code, flags=re.IGNORECASE)
#         if match:
#             highest_number = max(highest_number, int(match.group(1)))

#     return f"{prefix}{highest_number + 1:06d}"


# # ==================================================
# # STOCK CALCULATION
# # ==================================================

# def _get_stock_summary(stock_rows):
#     total_current = ZERO
#     total_available = ZERO
#     total_minimum = ZERO

#     for stock in stock_rows:
#         movements = getattr(stock, "list_movements", None)

#         if movements is not None:
#             received = sum(
#                 (
#                     m.quantity for m in movements
#                     if m.movement_type in (
#                         "PURCHASE_RECEIPT",
#                         "ADJUSTMENT_IN",
#                         "TRANSFER_IN",
#                     )
#                 ),
#                 ZERO,
#             )
#             issued = sum(
#                 (
#                     m.quantity for m in movements
#                     if m.movement_type in (
#                         "SALES_ISSUE",
#                         "ADJUSTMENT_OUT",
#                         "TRANSFER_OUT",
#                     )
#                 ),
#                 ZERO,
#             )
#             current = stock.opening_stock + received - issued
#             available = max(
#                 current
#                 - stock.reserved_quantity
#                 - stock.qc_hold_quantity
#                 - stock.rejected_quantity,
#                 ZERO,
#             )
#         else:
#             current = stock.current_stock
#             available = stock.available_to_sell

#         total_current += current
#         total_available += available
#         total_minimum += stock.minimum_stock

#     if total_available <= ZERO:
#         stock_status = "OUT_OF_STOCK"
#     elif total_available <= total_minimum:
#         stock_status = "LOW_STOCK"
#     else:
#         stock_status = "IN_STOCK"

#     return {
#         "current_stock": total_current,
#         "available_stock": total_available,
#         "minimum_stock": total_minimum,
#         "stock_status": stock_status,
#     }


# # ==================================================
# # WAREHOUSE STOCK SYNC
# # ==================================================

# def _sync_warehouse_stock(product):
#     warehouse = product.warehouse
#     if not warehouse:
#         return

#     stock, created = WarehouseStock.objects.get_or_create(
#         product=product,
#         warehouse=warehouse,
#         defaults={
#             "opening_stock": product.opening_stock or ZERO,
#             "minimum_stock": product.minimum_stock or ZERO,
#             "reorder_quantity": product.reorder_quantity or ZERO,
#         },
#     )

#     if created:
#         return

#     stock.minimum_stock = product.minimum_stock or ZERO
#     stock.reorder_quantity = product.reorder_quantity or ZERO

#     if not stock.movements.exists():
#         stock.opening_stock = product.opening_stock or ZERO

#     stock.save(update_fields=[
#         "minimum_stock",
#         "reorder_quantity",
#         "opening_stock",
#         "updated_at",
#     ])


# # ==================================================
# # PRODUCT LIST
# # ==================================================

# @login_required
# def product_list(request):
#     _require_active_user(request.user)

#     query = request.GET.get("q", "").strip()
#     material_type = request.GET.get("material_type", "").strip()
#     stock_status = request.GET.get("stock_status", "").strip()
#     core_group = request.GET.get("core_group", "").strip()
#     brand = request.GET.get("brand", "").strip()
#     grade = request.GET.get("grade", "").strip()
#     condition = request.GET.get("condition", "").strip()
#     form_value = request.GET.get("form", "").strip()
#     colour = request.GET.get("colour", "").strip()
#     warehouse = request.GET.get("warehouse", "").strip()
#     status = request.GET.get("status", "").strip()

#     allowed = _allowed_warehouses(request.user)
#     visible = _visible_products(request.user)

#     stock_queryset = WarehouseStock.objects.filter(
#         warehouse__in=allowed
#     ).prefetch_related(
#         Prefetch("movements", to_attr="list_movements")
#     )

#     products = visible.prefetch_related(
#         Prefetch(
#             "warehouse_stocks",
#             queryset=stock_queryset,
#             to_attr="visible_warehouse_stocks",
#         )
#     )

#     if query:
#         products = products.filter(
#             Q(code__icontains=query)
#             | Q(name__icontains=query)
#             | Q(material_type__icontains=query)
#             | Q(core_group__icontains=query)
#             | Q(brand__icontains=query)
#             | Q(manufacturer__icontains=query)
#             | Q(grade__icontains=query)
#             | Q(condition__icontains=query)
#             | Q(form__icontains=query)
#             | Q(colour__icontains=query)
#             | Q(batch_lot_number__icontains=query)
#         )

#     if material_type:
#         products = products.filter(material_type=material_type)
#     if core_group:
#         products = products.filter(core_group=core_group)
#     if brand:
#         products = products.filter(brand=brand)
#     if grade:
#         products = products.filter(grade=grade)
#     if condition:
#         products = products.filter(condition=condition)
#     if form_value:
#         products = products.filter(form=form_value)
#     if colour:
#         products = products.filter(colour=colour)

#     if warehouse:
#         if warehouse in allowed:
#             products = products.filter(
#                 Q(warehouse=warehouse)
#                 | Q(warehouse_stocks__warehouse=warehouse)
#             ).distinct()
#         else:
#             products = products.none()

#     if status:
#         products = products.filter(status=status)

#     products = products.order_by("code").distinct()

#     product_rows = []
#     for product in products:
#         stock_rows = list(
#             getattr(product, "visible_warehouse_stocks", [])
#         )
#         if warehouse:
#             stock_rows = [
#                 s for s in stock_rows if s.warehouse == warehouse
#             ]

#         stock_summary = _get_stock_summary(stock_rows)
#         product.current_stock_display = stock_summary["current_stock"]
#         product.available_stock_display = stock_summary["available_stock"]
#         product.minimum_stock_display = stock_summary["minimum_stock"]
#         product.calculated_stock_status = stock_summary["stock_status"]

#         if warehouse:
#             product.list_warehouse_display = WAREHOUSE_LABELS.get(
#                 warehouse, warehouse
#             )
#         elif len(stock_rows) == 1:
#             product.list_warehouse_display = WAREHOUSE_LABELS.get(
#                 stock_rows[0].warehouse, stock_rows[0].warehouse
#             )
#         elif len(stock_rows) > 1:
#             product.list_warehouse_display = "Multiple Warehouses"
#         else:
#             product.list_warehouse_display = product.get_warehouse_display()

#         if stock_status and product.calculated_stock_status != stock_status:
#             continue

#         product_rows.append(product)

#     active_count = sum(1 for p in product_rows if p.status == "Active")
#     inactive_count = sum(1 for p in product_rows if p.status == "Inactive")

#     profile = _profile(request.user)
#     can_edit_products = (
#         request.user.is_superuser
#         or (profile and profile.role in PRODUCT_EDIT_ROLES)
#     )

#     context = {
#         "products": product_rows,
#         "query": query,
#         "active_count": active_count,
#         "inactive_count": inactive_count,
#         "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
#         "stock_status_choices": STOCK_STATUS_CHOICES,
#         "core_groups": (
#             visible.exclude(core_group="")
#             .values_list("core_group", flat=True)
#             .distinct().order_by("core_group")
#         ),
#         "brands": (
#             visible.exclude(brand="")
#             .values_list("brand", flat=True)
#             .distinct().order_by("brand")
#         ),
#         "grades": (
#             visible.exclude(grade="")
#             .values_list("grade", flat=True)
#             .distinct().order_by("grade")
#         ),
#         "colours": (
#             visible.exclude(colour="")
#             .values_list("colour", flat=True)
#             .distinct().order_by("colour")
#         ),
#         "condition_choices": Product.CONDITION_CHOICES,
#         "form_choices": Product.FORM_CHOICES,
#         "warehouse_choices": [
#             (v, l) for v, l in WAREHOUSE_CHOICES if v in allowed
#         ],
#         "status_choices": Product.STATUS_CHOICES,
#         "selected_material_type": material_type,
#         "selected_stock_status": stock_status,
#         "selected_core_group": core_group,
#         "selected_brand": brand,
#         "selected_grade": grade,
#         "selected_condition": condition,
#         "selected_form": form_value,
#         "selected_colour": colour,
#         "selected_warehouse": warehouse,
#         "selected_status": status,
#         "can_edit_products": can_edit_products,
#     }

#     return render(request, "products/product_list.html", context)


# # ==================================================
# # CREATE PRODUCT
# # ==================================================

# @login_required
# def product_create(request):
#     _require_product_edit(request.user)
#     allowed = _allowed_warehouses(request.user)

#     initial_data = {
#         "condition": "Virgin",
#         "form": "Pellets / Granules",
#         "status": "Active",
#         "base_uom": "KG",
#         "opening_stock": 0,
#         "minimum_stock": 0,
#         "reorder_quantity": 0,
#         "batch_tracking": True,
#         "qc_required": True,
#     }

#     if len(allowed) == 1:
#         initial_data["warehouse"] = allowed[0]

#     if request.method == "POST":
#         form = ProductForm(
#             request.POST,
#             allowed_warehouses=allowed,
#             initial=initial_data,
#         )
#         stock_formset = WarehouseStockFormSet(
#             request.POST,
#             prefix="stock",
#         )

#         if form.is_valid() and stock_formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     product = form.save(commit=False)
#                     product.code = _generate_product_code()
#                     product.save()
#                     form.save_m2m()

#                     stock_formset.instance = product
#                     stock_formset.save()

#                     _sync_warehouse_stock(product)

#                 messages.success(
#                     request,
#                     f"Product {product.code} created successfully.",
#                 )
#                 return redirect("products:product_detail", pk=product.pk)

#             except IntegrityError:
#                 logger.exception("Product creation integrity error.")
#                 messages.error(
#                     request,
#                     "Product could not be created because of a database "
#                     "conflict. Please try again.",
#                 )
#             except Exception:
#                 logger.exception("Product creation failed.")
#                 messages.error(
#                     request,
#                     "Product creation failed. Please check the server error log.",
#                 )
#     else:
#         form = ProductForm(
#             allowed_warehouses=allowed,
#             initial=initial_data,
#         )
#         stock_formset = WarehouseStockFormSet(prefix="stock")

#     return render(
#         request,
#         "products/product_form.html",
#         {
#             "form": form,
#             "stock_formset": stock_formset,
#             "page_title": "Add Product",
#             "is_edit": False,
#         },
#     )


# # ==================================================
# # EDIT PRODUCT  (FIXED — saves ALL fields)
# # ==================================================

# @login_required
# def product_edit(request, pk):
#     _require_product_edit(request.user)

#     product = get_object_or_404(
#         _visible_products(request.user),
#         pk=pk,
#     )

#     allowed = _allowed_warehouses(request.user)

#     if request.method == "POST":
#         form = ProductForm(
#             request.POST,
#             instance=product,
#             allowed_warehouses=allowed,
#         )
#         stock_formset = WarehouseStockFormSet(
#             request.POST,
#             instance=product,
#             prefix="stock",
#         )

#         if form.is_valid() and stock_formset.is_valid():
#             try:
#                 with transaction.atomic():
#                     updated_product = form.save(commit=False)
#                     updated_product.code = product.code
#                     updated_product.save()

#                     form.save_m2m()

#                     stock_formset.instance = updated_product
#                     stock_formset.save()

#                     _sync_warehouse_stock(updated_product)

#                 messages.success(
#                     request,
#                     f"Product {updated_product.code} updated successfully.",
#                 )
#                 return redirect("products:product_detail", pk=updated_product.pk)

#             except IntegrityError:
#                 logger.exception(
#                     "Product update integrity error for product %s.", pk,
#                 )
#                 messages.error(
#                     request,
#                     "Product update failed because of a database "
#                     "integrity conflict.",
#                 )
#             except Exception:
#                 logger.exception(
#                     "Product update failed for product %s.", pk,
#                 )
#                 messages.error(
#                     request,
#                     "Product update failed. Please check the server error log.",
#                 )
#         else:
#             messages.error(
#                 request,
#                 "Product was not updated. Please correct the highlighted "
#                 "form errors.",
#             )
#     else:
#         form = ProductForm(
#             instance=product,
#             allowed_warehouses=allowed,
#         )
#         stock_formset = WarehouseStockFormSet(
#             instance=product,
#             prefix="stock",
#         )

#     return render(
#         request,
#         "products/product_form.html",
#         {
#             "form": form,
#             "stock_formset": stock_formset,
#             "product": product,
#             "page_title": f"Edit {product.code}",
#             "is_edit": True,
#         },
#     )


# # ==================================================
# # PRODUCT DETAIL
# # ==================================================

# @login_required
# def product_detail(request, pk):
#     _require_active_user(request.user)

#     product = get_object_or_404(
#         _visible_products(request.user),
#         pk=pk,
#     )

#     allowed = _allowed_warehouses(request.user)

#     stock_rows = list(
#         product.warehouse_stocks
#         .filter(warehouse__in=allowed)
#         .order_by("warehouse")
#     )

#     for stock in stock_rows:
#         stock.row_status = stock.stock_status
#         stock.row_available = stock.available_to_sell
#         stock.row_current = stock.current_stock

#     profile = _profile(request.user)
#     can_edit_products = (
#         request.user.is_superuser
#         or (profile and profile.role in PRODUCT_EDIT_ROLES)
#     )

#     return render(
#         request,
#         "products/product_detail.html",
#         {
#             "product": product,
#             "stock_rows": stock_rows,
#             "can_edit_products": can_edit_products,
#         },
#     )


# # ==================================================
# # DELETE PRODUCT
# # ==================================================

# @login_required
# def product_delete(request, pk):
#     _require_product_edit(request.user)

#     product = get_object_or_404(
#         _visible_products(request.user),
#         pk=pk,
#     )

#     if request.method == "POST":
#         code = product.code
#         try:
#             with transaction.atomic():
#                 product.delete()
#             messages.success(
#                 request,
#                 f"Product {code} deleted successfully.",
#             )
#         except ProtectedError:
#             messages.error(
#                 request,
#                 "This product is linked to stock or purchase records "
#                 "and cannot be deleted.",
#             )
#         except Exception:
#             logger.exception(
#                 "Product deletion failed for product %s.", pk,
#             )
#             messages.error(
#                 request,
#                 "Product deletion failed. Please check the server error log.",
#             )
#         return redirect("products:product_list")

#     return render(
#         request,
#         "products/product_confirm_delete.html",
#         {"product": product},
#     )


# # ==================================================
# # ROOT DASHBOARD
# # ==================================================

# @login_required
# def root_dashboard(request):
#     """
#     Home page shown right after login.

#     - Dropdown always lists ALL 3 warehouses.
#     - Head-office / admin users can view any warehouse.
#     - Warehouse-scoped users can only view their own warehouse;
#       picking another warehouse shows an empty table (permission denied).
#     - Status filter (IN / LOW / OUT) works within the selected warehouse.
#     """
#     _require_active_user(request.user)

#     from products.models import Product, WarehouseStock
#     try:
#         from purchase_management.models import (
#             PurchaseOrder, GoodsReceipt, Supplier,
#         )
#     except Exception:
#         PurchaseOrder = GoodsReceipt = Supplier = None
#     try:
#         from sales.models import (
#             Customer, SalesOrder, DeliveryOrder, SalesInvoice,
#         )
#     except Exception:
#         Customer = SalesOrder = DeliveryOrder = SalesInvoice = None

#     profile = _profile(request.user)
#     role = profile.role if profile else ""
#     is_admin = request.user.is_superuser or role in ADMIN_ROLES

#     # ---- Permission helpers ----
#     allowed_warehouses = _allowed_warehouses(request.user)
#     is_head_office = is_admin or request.user.is_superuser

#     # ---- Dropdown: ALL 3 warehouses always ----
#     warehouse_choices = list(WAREHOUSE_CHOICES)
#     all_warehouse_values = [v for v, _ in warehouse_choices]

#     # ---- Selected warehouse ----
#     selected_warehouse = request.GET.get("warehouse", "").strip()
#     if selected_warehouse not in all_warehouse_values:
#         if allowed_warehouses:
#             selected_warehouse = allowed_warehouses[0]
#         else:
#             selected_warehouse = all_warehouse_values[0] if all_warehouse_values else ""

#     # ---- Can the user see this warehouse's data? ----
#     can_view_selected = (
#         is_head_office
#         or selected_warehouse in allowed_warehouses
#     )

#     # ---- Status filter ----
#     selected_status = request.GET.get("status", "ALL").strip().upper()
#     if selected_status not in ("ALL", "IN", "LOW", "OUT"):
#         selected_status = "ALL"

#     # ---- Build rows ----
#     all_rows = []
#     total_available = ZERO
#     total_minimum = ZERO
#     total_opening = ZERO
#     total_current = ZERO
#     in_count = 0
#     low_count = 0
#     out_count = 0

#     if selected_warehouse and can_view_selected:
#         stock_qs = WarehouseStock.objects.filter(
#             warehouse=selected_warehouse,
#         ).select_related("product").prefetch_related("movements")

#         for ws in stock_qs:
#             product = ws.product
#             opening = ws.opening_stock or ZERO
#             minimum = ws.minimum_stock or ZERO
#             reserved = ws.reserved_quantity or ZERO
#             qc_hold = ws.qc_hold_quantity or ZERO
#             rejected = ws.rejected_quantity or ZERO

#             received = ZERO
#             issued = ZERO
#             for m in ws.movements.all():
#                 if m.movement_type in (
#                     "PURCHASE_RECEIPT", "ADJUSTMENT_IN", "TRANSFER_IN",
#                 ):
#                     received += m.quantity
#                 elif m.movement_type in (
#                     "SALES_ISSUE", "ADJUSTMENT_OUT", "TRANSFER_OUT",
#                 ):
#                     issued += m.quantity

#             current = opening + received - issued
#             available = max(current - reserved - qc_hold - rejected, ZERO)

#             if available <= ZERO:
#                 status_key = "OUT"
#                 out_count += 1
#             elif available <= minimum:
#                 status_key = "LOW"
#                 low_count += 1
#             else:
#                 status_key = "IN"
#                 in_count += 1

#             total_available += available
#             total_minimum += minimum
#             total_opening += opening
#             total_current += current

#             all_rows.append({
#                 "product": product,
#                 "code": product.code,
#                 "name": product.name,
#                 "material": product.get_material_type_display() if product.material_type else "—",
#                 "brand": product.brand or "—",
#                 "grade": product.grade or "—",
#                 "uom": product.base_uom or "KG",
#                 "opening": opening,
#                 "received": received,
#                 "issued": issued,
#                 "current": current,
#                 "reserved": reserved,
#                 "qc_hold": qc_hold,
#                 "rejected": rejected,
#                 "available": available,
#                 "minimum": minimum,
#                 "status": status_key,
#             })

#         all_rows.sort(key=lambda r: r["code"])

#     # ---- Apply status filter ----
#     if selected_status == "IN":
#         filtered_rows = [r for r in all_rows if r["status"] == "IN"]
#     elif selected_status == "LOW":
#         filtered_rows = [r for r in all_rows if r["status"] == "LOW"]
#     elif selected_status == "OUT":
#         filtered_rows = [r for r in all_rows if r["status"] == "OUT"]
#     else:
#         filtered_rows = all_rows

#     selected_label = dict(WAREHOUSE_CHOICES).get(selected_warehouse, selected_warehouse)

#     stock_summary = {
#         "count": len(all_rows),
#         "filtered_count": len(filtered_rows),
#         "total_available": total_available,
#         "total_minimum": total_minimum,
#         "total_opening": total_opening,
#         "total_current": total_current,
#         "low_count": low_count,
#         "out_count": out_count,
#         "in_count": in_count,
#     }

#     product_stats = {
#         "total": _visible_products(request.user).count(),
#         "active": _visible_products(request.user).filter(status="Active").count(),
#     }

#     # ---- Purchase summary ----
#     purchase_stats = {"suppliers": 0, "open_pos": 0, "pending_grns": 0, "completed_grns": 0}
#     if PurchaseOrder is not None:
#         purchase_stats["suppliers"] = Supplier.objects.filter(is_active=True).count()
#         purchase_stats["open_pos"] = PurchaseOrder.objects.filter(
#             status__in=["OPEN", "PARTIAL"]
#         ).count()
#         purchase_stats["pending_grns"] = GoodsReceipt.objects.filter(
#             status__in=["PENDING", "RECEIVING"]
#         ).count()
#         purchase_stats["completed_grns"] = GoodsReceipt.objects.filter(
#             status="COMPLETED"
#         ).count()

#     # ---- Sales summary ----
#     sales_stats = {"customers": 0, "open_orders": 0, "delivery_orders": 0, "invoices": 0}
#     if Customer is not None:
#         sales_stats["customers"] = Customer.objects.filter(status="ACTIVE").count()
#         sales_stats["open_orders"] = SalesOrder.objects.exclude(
#             status__in=["DELIVERED", "CANCELLED"]
#         ).count()
#         sales_stats["delivery_orders"] = DeliveryOrder.objects.exclude(
#             status="CANCELLED"
#         ).count()
#         sales_stats["invoices"] = SalesInvoice.objects.exclude(
#             status="CANCELLED"
#         ).count()

#     context = {
#         "page_title": "Dashboard",
#         "profile": profile,
#         "role": role,
#         "is_admin": is_admin,
#         "product_stats": product_stats,
#         "purchase_stats": purchase_stats,
#         "sales_stats": sales_stats,
#         "warehouse_choices": warehouse_choices,
#         "selected_warehouse": selected_warehouse,
#         "selected_warehouse_label": selected_label,
#         "selected_status": selected_status,
#         "can_view_selected": can_view_selected,
#         "stock_rows": filtered_rows,
#         "stock_summary": stock_summary,
#         "can_view_products": True,
#         "can_view_purchase": PurchaseOrder is not None,
#         "can_view_sales": Customer is not None,
#     }
#     return render(request, "products/dashboard.html", context)



















# products/views.py


import logging
import re
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Q, Prefetch
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm, WarehouseStockFormSet
from .models import Product, WarehouseStock


logger = logging.getLogger(__name__)


# ==================================================
# CONSTANTS
# ==================================================

ADMIN_ROLES = {
    "SYSTEM_ADMIN",
    "HEAD_OFFICE_ADMIN",
}

PRODUCT_EDIT_ROLES = ADMIN_ROLES | {
    "PURCHASE_MANAGER",
}

WAREHOUSE_CHOICES = Product.WAREHOUSE_CHOICES
WAREHOUSE_LABELS = dict(Product.WAREHOUSE_CHOICES)

STOCK_STATUS_CHOICES = [
    ("IN_STOCK", "In Stock"),
    ("LOW_STOCK", "Low Stock"),
    ("OUT_OF_STOCK", "Out of Stock"),
]

ZERO = Decimal("0")


# ==================================================
# USER & PERMISSION HELPERS
# ==================================================

def _profile(user):
    try:
        profile = user.profile
        if profile and profile.is_active:
            return profile
    except Exception:
        return None
    return None


def _allowed_warehouses(user):
    if user.is_superuser:
        return [value for value, label in WAREHOUSE_CHOICES]

    profile = _profile(user)
    if not profile:
        return []

    if profile.role in ADMIN_ROLES:
        return [value for value, label in WAREHOUSE_CHOICES]

    physical_warehouses = [value for value, label in WAREHOUSE_CHOICES]
    if profile.location in physical_warehouses:
        return [profile.location]

    return []


def _require_active_user(user):
    if user.is_superuser:
        return
    if not _profile(user):
        raise PermissionDenied(
            "Your account is inactive or your user profile is missing."
        )


def _require_product_edit(user):
    _require_active_user(user)
    if user.is_superuser:
        return
    profile = _profile(user)
    if not profile or profile.role not in PRODUCT_EDIT_ROLES:
        raise PermissionDenied(
            "You do not have permission to manage Product Master."
        )


def _visible_products(user):
    _require_active_user(user)
    if user.is_superuser:
        return Product.objects.all()

    profile = _profile(user)
    if profile and profile.role in ADMIN_ROLES:
        return Product.objects.all()

    allowed = _allowed_warehouses(user)
    if not allowed:
        return Product.objects.none()

    return Product.objects.filter(
        Q(warehouse__in=allowed)
        | Q(warehouse_stocks__warehouse__in=allowed)
    ).distinct()


# ==================================================
# AUTOMATIC AVG PRODUCT CODE
# ==================================================

def _generate_product_code():
    prefix = "AVG-"
    existing_codes = Product.objects.filter(
        code__startswith=prefix
    ).values_list("code", flat=True)

    highest_number = 0
    for code in existing_codes:
        match = re.fullmatch(r"AVG-(\d+)", code, flags=re.IGNORECASE)
        if match:
            highest_number = max(highest_number, int(match.group(1)))

    return f"{prefix}{highest_number + 1:06d}"


# ==================================================
# STOCK CALCULATION
# ==================================================

def _get_stock_summary(stock_rows):
    total_current = ZERO
    total_available = ZERO
    total_minimum = ZERO

    for stock in stock_rows:
        movements = getattr(stock, "list_movements", None)

        if movements is not None:
            received = sum(
                (
                    m.quantity for m in movements
                    if m.movement_type in (
                        "PURCHASE_RECEIPT",
                        "ADJUSTMENT_IN",
                        "TRANSFER_IN",
                    )
                ),
                ZERO,
            )
            issued = sum(
                (
                    m.quantity for m in movements
                    if m.movement_type in (
                        "SALES_ISSUE",
                        "ADJUSTMENT_OUT",
                        "TRANSFER_OUT",
                    )
                ),
                ZERO,
            )
            current = stock.opening_stock + received - issued
            available = max(
                current
                - stock.reserved_quantity
                - stock.qc_hold_quantity
                - stock.rejected_quantity,
                ZERO,
            )
        else:
            current = stock.current_stock
            available = stock.available_to_sell

        total_current += current
        total_available += available
        total_minimum += stock.minimum_stock

    if total_available <= ZERO:
        stock_status = "OUT_OF_STOCK"
    elif total_available <= total_minimum:
        stock_status = "LOW_STOCK"
    else:
        stock_status = "IN_STOCK"

    return {
        "current_stock": total_current,
        "available_stock": total_available,
        "minimum_stock": total_minimum,
        "stock_status": stock_status,
    }


# ==================================================
# WAREHOUSE STOCK SYNC
# ==================================================

def _sync_warehouse_stock(product):
    """
    Ensure the product's default warehouse has a WarehouseStock row.
    Only creates the row if missing; never overwrites formset values.
    """
    warehouse = product.warehouse
    if not warehouse:
        return

    WarehouseStock.objects.get_or_create(
        product=product,
        warehouse=warehouse,
        defaults={
            "opening_stock": ZERO,
            "minimum_stock": ZERO,
            "maximum_stock": ZERO,
            "reorder_quantity": ZERO,
        },
    )


# ==================================================
# PRODUCT LIST
# ==================================================

@login_required
def product_list(request):
    _require_active_user(request.user)

    query = request.GET.get("q", "").strip()
    material_type = request.GET.get("material_type", "").strip()
    stock_status = request.GET.get("stock_status", "").strip()
    core_group = request.GET.get("core_group", "").strip()
    brand = request.GET.get("brand", "").strip()
    grade = request.GET.get("grade", "").strip()
    condition = request.GET.get("condition", "").strip()
    form_value = request.GET.get("form", "").strip()
    colour = request.GET.get("colour", "").strip()
    warehouse = request.GET.get("warehouse", "").strip()
    status = request.GET.get("status", "").strip()

    allowed = _allowed_warehouses(request.user)
    visible = _visible_products(request.user)

    stock_queryset = WarehouseStock.objects.filter(
        warehouse__in=allowed
    ).prefetch_related(
        Prefetch("movements", to_attr="list_movements")
    )

    products = visible.prefetch_related(
        Prefetch(
            "warehouse_stocks",
            queryset=stock_queryset,
            to_attr="visible_warehouse_stocks",
        )
    )

    if query:
        products = products.filter(
            Q(code__icontains=query)
            | Q(name__icontains=query)
            | Q(material_type__icontains=query)
            | Q(core_group__icontains=query)
            | Q(brand__icontains=query)
            | Q(manufacturer__icontains=query)
            | Q(grade__icontains=query)
            | Q(condition__icontains=query)
            | Q(form__icontains=query)
            | Q(colour__icontains=query)
            | Q(batch_lot_number__icontains=query)
        )

    if material_type:
        products = products.filter(material_type=material_type)
    if core_group:
        products = products.filter(core_group=core_group)
    if brand:
        products = products.filter(brand=brand)
    if grade:
        products = products.filter(grade=grade)
    if condition:
        products = products.filter(condition=condition)
    if form_value:
        products = products.filter(form=form_value)
    if colour:
        products = products.filter(colour=colour)

    if warehouse:
        if warehouse in allowed:
            products = products.filter(
                Q(warehouse=warehouse)
                | Q(warehouse_stocks__warehouse=warehouse)
            ).distinct()
        else:
            products = products.none()

    if status:
        products = products.filter(status=status)

    products = products.order_by("code").distinct()

    product_rows = []
    for product in products:
        stock_rows = list(
            getattr(product, "visible_warehouse_stocks", [])
        )
        if warehouse:
            stock_rows = [
                s for s in stock_rows if s.warehouse == warehouse
            ]

        stock_summary = _get_stock_summary(stock_rows)
        product.current_stock_display = stock_summary["current_stock"]
        product.available_stock_display = stock_summary["available_stock"]
        product.minimum_stock_display = stock_summary["minimum_stock"]
        product.calculated_stock_status = stock_summary["stock_status"]

        if warehouse:
            product.list_warehouse_display = WAREHOUSE_LABELS.get(
                warehouse, warehouse
            )
        elif len(stock_rows) == 1:
            product.list_warehouse_display = WAREHOUSE_LABELS.get(
                stock_rows[0].warehouse, stock_rows[0].warehouse
            )
        elif len(stock_rows) > 1:
            product.list_warehouse_display = "Multiple Warehouses"
        else:
            product.list_warehouse_display = product.get_warehouse_display()

        if stock_status and product.calculated_stock_status != stock_status:
            continue

        product_rows.append(product)

    active_count = sum(1 for p in product_rows if p.status == "Active")
    inactive_count = sum(1 for p in product_rows if p.status == "Inactive")

    profile = _profile(request.user)
    can_edit_products = (
        request.user.is_superuser
        or (profile and profile.role in PRODUCT_EDIT_ROLES)
    )

    context = {
        "products": product_rows,
        "query": query,
        "active_count": active_count,
        "inactive_count": inactive_count,
        "material_type_choices": Product.MATERIAL_TYPE_CHOICES,
        "stock_status_choices": STOCK_STATUS_CHOICES,
        "core_groups": (
            visible.exclude(core_group="")
            .values_list("core_group", flat=True)
            .distinct().order_by("core_group")
        ),
        "brands": (
            visible.exclude(brand="")
            .values_list("brand", flat=True)
            .distinct().order_by("brand")
        ),
        "grades": (
            visible.exclude(grade="")
            .values_list("grade", flat=True)
            .distinct().order_by("grade")
        ),
        "colours": (
            visible.exclude(colour="")
            .values_list("colour", flat=True)
            .distinct().order_by("colour")
        ),
        "condition_choices": Product.CONDITION_CHOICES,
        "form_choices": Product.FORM_CHOICES,
        "warehouse_choices": [
            (v, l) for v, l in WAREHOUSE_CHOICES if v in allowed
        ],
        "status_choices": Product.STATUS_CHOICES,
        "selected_material_type": material_type,
        "selected_stock_status": stock_status,
        "selected_core_group": core_group,
        "selected_brand": brand,
        "selected_grade": grade,
        "selected_condition": condition,
        "selected_form": form_value,
        "selected_colour": colour,
        "selected_warehouse": warehouse,
        "selected_status": status,
        "can_edit_products": can_edit_products,
    }

    return render(request, "products/product_list.html", context)


# ==================================================
# CREATE PRODUCT
# ==================================================

@login_required
def product_create(request):
    _require_product_edit(request.user)
    allowed = _allowed_warehouses(request.user)

    initial_data = {
        "condition": "Virgin",
        "form": "Pellets / Granules",
        "status": "Active",
        "base_uom": "KG",
    }

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            allowed_warehouses=allowed,
            initial=initial_data,
        )
        stock_formset = WarehouseStockFormSet(
            request.POST,
            prefix="stock",
        )

        if form.is_valid() and stock_formset.is_valid():
            try:
                with transaction.atomic():
                    product = form.save(commit=False)
                    product.code = _generate_product_code()

                    # Safe defaults for product-level stock fields
                    # (real stock lives in WarehouseStock rows).
                    if not product.base_uom:
                        product.base_uom = "KG"
                    if not product.warehouse:
                        product.warehouse = (
                            allowed[0]
                            if allowed
                            else Product.WAREHOUSE_CHOICES[0][0]
                        )
                    product.opening_stock = ZERO
                    product.minimum_stock = None
                    product.reorder_quantity = None

                    product.save()
                    form.save_m2m()

                    stock_formset.instance = product
                    stock_formset.save()

                    _sync_warehouse_stock(product)

                messages.success(
                    request,
                    f"Product {product.code} created successfully.",
                )
                return redirect("products:product_detail", pk=product.pk)

            except IntegrityError:
                logger.exception("Product creation integrity error.")
                messages.error(
                    request,
                    "Product could not be created because of a database "
                    "conflict. Please try again.",
                )
            except Exception:
                logger.exception("Product creation failed.")
                messages.error(
                    request,
                    "Product creation failed. Please check the server error log.",
                )
    else:
        form = ProductForm(
            allowed_warehouses=allowed,
            initial=initial_data,
        )
        stock_formset = WarehouseStockFormSet(prefix="stock")

    return render(
        request,
        "products/product_form.html",
        {
            "form": form,
            "stock_formset": stock_formset,
            "page_title": "Add Product",
            "is_edit": False,
        },
    )


# ==================================================
# EDIT PRODUCT
# ==================================================

@login_required
def product_edit(request, pk):
    _require_product_edit(request.user)

    product = get_object_or_404(
        _visible_products(request.user),
        pk=pk,
    )

    allowed = _allowed_warehouses(request.user)

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            instance=product,
            allowed_warehouses=allowed,
        )
        stock_formset = WarehouseStockFormSet(
            request.POST,
            instance=product,
            prefix="stock",
        )

        if form.is_valid() and stock_formset.is_valid():
            try:
                with transaction.atomic():
                    updated_product = form.save(commit=False)
                    updated_product.code = product.code

                    if not updated_product.base_uom:
                        updated_product.base_uom = "KG"

                    # Preserve existing product-level stock defaults
                    # (these are not edited from the form anymore).
                    updated_product.warehouse = product.warehouse
                    updated_product.opening_stock = product.opening_stock
                    updated_product.minimum_stock = product.minimum_stock
                    updated_product.reorder_quantity = product.reorder_quantity

                    updated_product.save()
                    form.save_m2m()

                    stock_formset.instance = updated_product
                    stock_formset.save()

                    _sync_warehouse_stock(updated_product)

                messages.success(
                    request,
                    f"Product {updated_product.code} updated successfully.",
                )
                return redirect("products:product_detail", pk=updated_product.pk)

            except IntegrityError:
                logger.exception(
                    "Product update integrity error for product %s.", pk,
                )
                messages.error(
                    request,
                    "Product update failed because of a database "
                    "integrity conflict.",
                )
            except Exception:
                logger.exception(
                    "Product update failed for product %s.", pk,
                )
                messages.error(
                    request,
                    "Product update failed. Please check the server error log.",
                )
        else:
            messages.error(
                request,
                "Product was not updated. Please correct the highlighted "
                "form errors.",
            )
    else:
        form = ProductForm(
            instance=product,
            allowed_warehouses=allowed,
        )
        stock_formset = WarehouseStockFormSet(
            instance=product,
            prefix="stock",
        )

    return render(
        request,
        "products/product_form.html",
        {
            "form": form,
            "stock_formset": stock_formset,
            "product": product,
            "page_title": f"Edit {product.code}",
            "is_edit": True,
        },
    )


# ==================================================
# PRODUCT DETAIL
# ==================================================

@login_required
def product_detail(request, pk):
    _require_active_user(request.user)

    product = get_object_or_404(
        _visible_products(request.user),
        pk=pk,
    )

    allowed = _allowed_warehouses(request.user)

    stock_rows = list(
        product.warehouse_stocks
        .filter(warehouse__in=allowed)
        .order_by("warehouse")
    )

    for stock in stock_rows:
        stock.row_status = stock.stock_status
        stock.row_available = stock.available_to_sell
        stock.row_current = stock.current_stock

    profile = _profile(request.user)
    can_edit_products = (
        request.user.is_superuser
        or (profile and profile.role in PRODUCT_EDIT_ROLES)
    )

    return render(
        request,
        "products/product_detail.html",
        {
            "product": product,
            "stock_rows": stock_rows,
            "can_edit_products": can_edit_products,
        },
    )


# ==================================================
# DELETE PRODUCT
# ==================================================

@login_required
def product_delete(request, pk):
    _require_product_edit(request.user)

    product = get_object_or_404(
        _visible_products(request.user),
        pk=pk,
    )

    if request.method == "POST":
        code = product.code
        try:
            with transaction.atomic():
                product.delete()
            messages.success(
                request,
                f"Product {code} deleted successfully.",
            )
        except ProtectedError:
            messages.error(
                request,
                "This product is linked to stock or purchase records "
                "and cannot be deleted.",
            )
        except Exception:
            logger.exception(
                "Product deletion failed for product %s.", pk,
            )
            messages.error(
                request,
                "Product deletion failed. Please check the server error log.",
            )
        return redirect("products:product_list")

    return render(
        request,
        "products/product_confirm_delete.html",
        {"product": product},
    )


# ==================================================
# ROOT DASHBOARD
# ==================================================

@login_required
def root_dashboard(request):
    _require_active_user(request.user)

    from products.models import Product, WarehouseStock
    try:
        from purchase_management.models import (
            PurchaseOrder, GoodsReceipt, Supplier,
        )
    except Exception:
        PurchaseOrder = GoodsReceipt = Supplier = None
    try:
        from sales.models import (
            Customer, SalesOrder, DeliveryOrder, SalesInvoice,
        )
    except Exception:
        Customer = SalesOrder = DeliveryOrder = SalesInvoice = None

    profile = _profile(request.user)
    role = profile.role if profile else ""
    is_admin = request.user.is_superuser or role in ADMIN_ROLES

    allowed_warehouses = _allowed_warehouses(request.user)
    is_head_office = is_admin or request.user.is_superuser

    warehouse_choices = list(WAREHOUSE_CHOICES)
    all_warehouse_values = [v for v, _ in warehouse_choices]

    selected_warehouse = request.GET.get("warehouse", "").strip()
    if selected_warehouse not in all_warehouse_values:
        if allowed_warehouses:
            selected_warehouse = allowed_warehouses[0]
        else:
            selected_warehouse = (
                all_warehouse_values[0] if all_warehouse_values else ""
            )

    can_view_selected = (
        is_head_office
        or selected_warehouse in allowed_warehouses
    )

    selected_status = request.GET.get("status", "ALL").strip().upper()
    if selected_status not in ("ALL", "IN", "LOW", "OUT"):
        selected_status = "ALL"

    all_rows = []
    total_available = ZERO
    total_minimum = ZERO
    total_opening = ZERO
    total_current = ZERO
    in_count = 0
    low_count = 0
    out_count = 0

    if selected_warehouse and can_view_selected:
        stock_qs = WarehouseStock.objects.filter(
            warehouse=selected_warehouse,
        ).select_related("product").prefetch_related("movements")

        for ws in stock_qs:
            product = ws.product
            opening = ws.opening_stock or ZERO
            minimum = ws.minimum_stock or ZERO
            reserved = ws.reserved_quantity or ZERO
            qc_hold = ws.qc_hold_quantity or ZERO
            rejected = ws.rejected_quantity or ZERO

            received = ZERO
            issued = ZERO
            for m in ws.movements.all():
                if m.movement_type in (
                    "PURCHASE_RECEIPT", "ADJUSTMENT_IN", "TRANSFER_IN",
                ):
                    received += m.quantity
                elif m.movement_type in (
                    "SALES_ISSUE", "ADJUSTMENT_OUT", "TRANSFER_OUT",
                ):
                    issued += m.quantity

            current = opening + received - issued
            available = max(current - reserved - qc_hold - rejected, ZERO)

            if available <= ZERO:
                status_key = "OUT"
                out_count += 1
            elif available <= minimum:
                status_key = "LOW"
                low_count += 1
            else:
                status_key = "IN"
                in_count += 1

            total_available += available
            total_minimum += minimum
            total_opening += opening
            total_current += current

            all_rows.append({
                "product": product,
                "code": product.code,
                "name": product.name,
                "material": (
                    product.get_material_type_display()
                    if product.material_type else "—"
                ),
                "brand": product.brand or "—",
                "grade": product.grade or "—",
                "uom": product.base_uom or "KG",
                "opening": opening,
                "received": received,
                "issued": issued,
                "current": current,
                "reserved": reserved,
                "qc_hold": qc_hold,
                "rejected": rejected,
                "available": available,
                "minimum": minimum,
                "status": status_key,
            })

        all_rows.sort(key=lambda r: r["code"])

    if selected_status == "IN":
        filtered_rows = [r for r in all_rows if r["status"] == "IN"]
    elif selected_status == "LOW":
        filtered_rows = [r for r in all_rows if r["status"] == "LOW"]
    elif selected_status == "OUT":
        filtered_rows = [r for r in all_rows if r["status"] == "OUT"]
    else:
        filtered_rows = all_rows

    selected_label = dict(WAREHOUSE_CHOICES).get(
        selected_warehouse, selected_warehouse
    )

    stock_summary = {
        "count": len(all_rows),
        "filtered_count": len(filtered_rows),
        "total_available": total_available,
        "total_minimum": total_minimum,
        "total_opening": total_opening,
        "total_current": total_current,
        "low_count": low_count,
        "out_count": out_count,
        "in_count": in_count,
    }

    product_stats = {
        "total": _visible_products(request.user).count(),
        "active": _visible_products(request.user).filter(
            status="Active"
        ).count(),
    }

    purchase_stats = {
        "suppliers": 0, "open_pos": 0,
        "pending_grns": 0, "completed_grns": 0,
    }
    if PurchaseOrder is not None:
        purchase_stats["suppliers"] = Supplier.objects.filter(
            is_active=True
        ).count()
        purchase_stats["open_pos"] = PurchaseOrder.objects.filter(
            status__in=["OPEN", "PARTIAL"]
        ).count()
        purchase_stats["pending_grns"] = GoodsReceipt.objects.filter(
            status__in=["PENDING", "RECEIVING"]
        ).count()
        purchase_stats["completed_grns"] = GoodsReceipt.objects.filter(
            status="COMPLETED"
        ).count()

    sales_stats = {
        "customers": 0, "open_orders": 0,
        "delivery_orders": 0, "invoices": 0,
    }
    if Customer is not None:
        sales_stats["customers"] = Customer.objects.filter(
            status="ACTIVE"
        ).count()
        sales_stats["open_orders"] = SalesOrder.objects.exclude(
            status__in=["DELIVERED", "CANCELLED"]
        ).count()
        sales_stats["delivery_orders"] = DeliveryOrder.objects.exclude(
            status="CANCELLED"
        ).count()
        sales_stats["invoices"] = SalesInvoice.objects.exclude(
            status="CANCELLED"
        ).count()

    context = {
        "page_title": "Dashboard",
        "profile": profile,
        "role": role,
        "is_admin": is_admin,
        "product_stats": product_stats,
        "purchase_stats": purchase_stats,
        "sales_stats": sales_stats,
        "warehouse_choices": warehouse_choices,
        "selected_warehouse": selected_warehouse,
        "selected_warehouse_label": selected_label,
        "selected_status": selected_status,
        "can_view_selected": can_view_selected,
        "stock_rows": filtered_rows,
        "stock_summary": stock_summary,
        "can_view_products": True,
        "can_view_purchase": PurchaseOrder is not None,
        "can_view_sales": Customer is not None,
    }
    return render(request, "products/dashboard.html", context)