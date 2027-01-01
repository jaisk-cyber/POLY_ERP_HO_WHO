

# # # # from decimal import Decimal
# # # # from uuid import uuid4

# # # # from django.conf import settings
# # # # from django.core.exceptions import ValidationError
# # # # from django.core.validators import MinValueValidator
# # # # from django.db import models, transaction
# # # # from django.db.models import Q, Sum
# # # # from django.utils import timezone

# # # # from products.models import Product, WarehouseStock, StockMovement


# # # # ZERO = Decimal("0.000")


# # # # # ==========================================================
# # # # # DEPARTMENT (kept for future use — NOT required by GRN form)
# # # # # ==========================================================

# # # # class Department(models.Model):

# # # #     code = models.CharField(max_length=20, unique=True)
# # # #     name = models.CharField(max_length=120)
# # # #     description = models.TextField(blank=True)
# # # #     is_active = models.BooleanField(default=True)
# # # #     created_at = models.DateTimeField(auto_now_add=True)

# # # #     class Meta:
# # # #         ordering = ["name"]

# # # #     def __str__(self):
# # # #         return f"{self.code} - {self.name}"


# # # # # ==========================================================
# # # # # SUPPLIER
# # # # # ==========================================================

# # # # class Supplier(models.Model):

# # # #     supplier_code = models.CharField(max_length=40, unique=True)
# # # #     name = models.CharField(max_length=180)
# # # #     gstin = models.CharField(max_length=20, blank=True)
# # # #     contact_person = models.CharField(max_length=120, blank=True)
# # # #     phone = models.CharField(max_length=20, blank=True)
# # # #     email = models.EmailField(blank=True)
# # # #     address = models.TextField(blank=True)
# # # #     city = models.CharField(max_length=100, blank=True)
# # # #     state = models.CharField(max_length=100, blank=True)
# # # #     pincode = models.CharField(max_length=12, blank=True)
# # # #     payment_terms = models.CharField(max_length=150, blank=True)
# # # #     is_active = models.BooleanField(default=True)
# # # #     created_at = models.DateTimeField(auto_now_add=True)

# # # #     class Meta:
# # # #         ordering = ["name"]

# # # #     def __str__(self):
# # # #         return f"{self.supplier_code} - {self.name}"


# # # # # ==========================================================
# # # # # GOODS RECEIPT NOTE
# # # # # ==========================================================

# # # # class GoodsReceipt(models.Model):

# # # #     STATUS_CHOICES = [
# # # #         ("DRAFT", "Draft"),
# # # #         ("POSTED", "Posted"),
# # # #         ("CANCELLED", "Cancelled"),
# # # #     ]

# # # #     supplier = models.ForeignKey(
# # # #         Supplier,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="goods_receipts",
# # # #     )

# # # #     grn_number = models.CharField(max_length=40, unique=True)
# # # #     grn_date = models.DateField(default=timezone.localdate)
# # # #     po_number = models.CharField(max_length=50, blank=True)
# # # #     po_date = models.DateField(null=True, blank=True)

# # # #     warehouse = models.CharField(
# # # #         max_length=150,
# # # #         choices=Product.WAREHOUSE_CHOICES,
# # # #     )

# # # #     invoice_received = models.BooleanField(default=False)
# # # #     eway_bill_received = models.BooleanField(default=False)
# # # #     gr_received = models.BooleanField(default=False)
# # # #     coa_received = models.BooleanField(default=False)

# # # #     remarks = models.TextField(blank=True)
# # # #     received_by = models.CharField(max_length=120, blank=True)
# # # #     designation = models.CharField(max_length=120, blank=True)
# # # #     signature_name = models.CharField(max_length=120, blank=True)

# # # #     status = models.CharField(
# # # #         max_length=15,
# # # #         choices=STATUS_CHOICES,
# # # #         default="DRAFT",
# # # #     )

# # # #     created_at = models.DateTimeField(auto_now_add=True)
# # # #     posted_at = models.DateTimeField(null=True, blank=True)

# # # #     class Meta:
# # # #         ordering = ["-grn_date", "-id"]

# # # #     def __str__(self):
# # # #         return self.grn_number

# # # #     # ---------- TOTALS ----------

# # # #     @property
# # # #     def total_received(self):
# # # #         return (
# # # #             self.items.aggregate(total=Sum("received_quantity"))["total"]
# # # #             or ZERO
# # # #         )

# # # #     @property
# # # #     def total_accepted(self):
# # # #         return (
# # # #             self.items.aggregate(total=Sum("accepted_quantity"))["total"]
# # # #             or ZERO
# # # #         )

# # # #     @property
# # # #     def total_rejected(self):
# # # #         return (
# # # #             self.items.aggregate(total=Sum("rejected_quantity"))["total"]
# # # #             or ZERO
# # # #         )

# # # #     @property
# # # #     def total_deviation(self):
# # # #         return (
# # # #             self.items.aggregate(total=Sum("deviation_quantity"))["total"]
# # # #             or ZERO
# # # #         )

# # # #     @property
# # # #     def total_billed(self):
# # # #         return (
# # # #             self.items.aggregate(total=Sum("billed_quantity"))["total"]
# # # #             or ZERO
# # # #         )

# # # #     @property
# # # #     def total_unbilled(self):
# # # #         return max(ZERO, self.total_received - self.total_billed)

# # # #     @property
# # # #     def total_amount(self):
# # # #         return (
# # # #             self.items.aggregate(total=Sum("amount"))["total"]
# # # #             or Decimal("0.00")
# # # #         )

# # # #     @property
# # # #     def billing_status(self):
# # # #         received = self.total_received
# # # #         billed = self.total_billed

# # # #         if received <= ZERO or billed <= ZERO:
# # # #             return "UNBILLED"

# # # #         if billed >= received:
# # # #             return "FULLY_BILLED"

# # # #         return "PARTIALLY_BILLED"

# # # #     # ---------- VALIDATION ----------

# # # #     def clean(self):
# # # #         super().clean()
# # # #         errors = {}

# # # #         if self.status == "POSTED" and not self.posted_at:
# # # #             errors["posted_at"] = "A posted GRN must have a posting date."

# # # #         if self.status != "POSTED" and self.posted_at:
# # # #             errors["posted_at"] = "Only a posted GRN can have a posting date."

# # # #         if errors:
# # # #             raise ValidationError(errors)

# # # #     def delete(self, *args, **kwargs):
# # # #         if self.status == "POSTED":
# # # #             raise ValidationError("A posted GRN cannot be deleted.")
# # # #         return super().delete(*args, **kwargs)

# # # #     # ---------- POST ----------

# # # #     def post(self):

# # # #         if not self.pk:
# # # #             raise ValidationError("Save the GRN before posting.")

# # # #         with transaction.atomic():

# # # #             grn = (
# # # #                 GoodsReceipt.objects
# # # #                 .select_for_update()
# # # #                 .select_related("supplier")
# # # #                 .get(pk=self.pk)
# # # #             )

# # # #             if grn.status != "DRAFT":
# # # #                 raise ValidationError("Only draft GRNs can be posted.")

# # # #             items = list(
# # # #                 grn.items.select_related("product").order_by("id")
# # # #             )

# # # #             if not items:
# # # #                 raise ValidationError(
# # # #                     "Add at least one material before posting."
# # # #                 )

# # # #             for item in items:

# # # #                 item.full_clean()
# # # #                 item.save(update_fields=["material_status", "amount"])

# # # #                 inward_quantity = (
# # # #                     item.accepted_quantity + item.deviation_quantity
# # # #                 )

# # # #                 if inward_quantity <= ZERO:
# # # #                     continue

# # # #                 stock, created = WarehouseStock.objects.get_or_create(
# # # #                     product=item.product,
# # # #                     warehouse=grn.warehouse,
# # # #                     defaults={
# # # #                         "opening_stock": ZERO,
# # # #                         "minimum_stock": ZERO,
# # # #                         "reorder_quantity": ZERO,
# # # #                         "reserved_quantity": ZERO,
# # # #                         "qc_hold_quantity": ZERO,
# # # #                     },
# # # #                 )

# # # #                 stock = (
# # # #                     WarehouseStock.objects
# # # #                     .select_for_update()
# # # #                     .get(pk=stock.pk)
# # # #                 )

# # # #                 StockMovement.objects.create(
# # # #                     warehouse_stock=stock,
# # # #                     movement_type="PURCHASE_RECEIPT",
# # # #                     quantity=inward_quantity,
# # # #                     reference=grn.grn_number,
# # # #                     notes=(
# # # #                         f"Purchase GRN {grn.grn_number}; "
# # # #                         f"Supplier: {grn.supplier.name}; "
# # # #                         f"Product: {item.product.code}"
# # # #                     )[:250],
# # # #                 )

# # # #                 if item.deviation_quantity > ZERO:
# # # #                     stock.qc_hold_quantity += item.deviation_quantity
# # # #                     stock.save(update_fields=[
# # # #                         "qc_hold_quantity", "updated_at",
# # # #                     ])

# # # #             grn.status = "POSTED"
# # # #             grn.posted_at = timezone.now()
# # # #             grn.save(update_fields=["status", "posted_at"])

# # # #             self.status = grn.status
# # # #             self.posted_at = grn.posted_at


# # # # # ==========================================================
# # # # # GOODS RECEIPT ITEM
# # # # # ==========================================================

# # # # class GoodsReceiptItem(models.Model):

# # # #     MATERIAL_STATUS = [
# # # #         ("ACCEPTED", "Material Accepted"),
# # # #         ("REJECTED", "Material Rejected"),
# # # #         ("DEVIATION", "Material Under Deviation"),
# # # #         ("PARTIAL", "Partially Accepted / Rejected / Deviation"),
# # # #     ]

# # # #     QUALITY_STATUS = [
# # # #         ("PENDING", "Pending Inspection"),
# # # #         ("ACCEPTED", "Quality Accepted"),
# # # #         ("REJECTED", "Quality Rejected"),
# # # #         ("DEVIATION", "Quality Deviation"),
# # # #     ]

# # # #     BILLING_OPTION_CHOICES = [
# # # #         ("UNBILLED", "Unbilled"),
# # # #         ("BILL", "Bill"),
# # # #     ]

# # # #     receipt = models.ForeignKey(
# # # #         GoodsReceipt,
# # # #         on_delete=models.CASCADE,
# # # #         related_name="items",
# # # #     )

# # # #     product = models.ForeignKey(
# # # #         Product,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="purchase_receipt_items",
# # # #     )

# # # #     batch_lot_number = models.CharField(max_length=100, blank=True)

# # # #     # ---------- NEW: RATE & AMOUNT ----------
# # # #     rate = models.DecimalField(
# # # #         max_digits=12,
# # # #         decimal_places=2,
# # # #         default=Decimal("0.00"),
# # # #         validators=[MinValueValidator(Decimal("0.00"))],
# # # #         help_text="Purchase rate per unit",
# # # #     )

# # # #     amount = models.DecimalField(
# # # #         max_digits=16,
# # # #         decimal_places=2,
# # # #         default=Decimal("0.00"),
# # # #         validators=[MinValueValidator(Decimal("0.00"))],
# # # #         editable=False,
# # # #         help_text="rate × received_quantity (auto-calculated)",
# # # #     )
# # # #     # ---------- END NEW ----------

# # # #     received_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         validators=[MinValueValidator(Decimal("0.001"))],
# # # #     )

# # # #     accepted_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #     )

# # # #     rejected_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #     )

# # # #     deviation_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #     )

# # # #     billing_option = models.CharField(
# # # #         max_length=12,
# # # #         choices=BILLING_OPTION_CHOICES,
# # # #         default="UNBILLED",
# # # #         db_index=True,
# # # #     )

# # # #     billed_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #         help_text="Quantity billed by the supplier",
# # # #     )

# # # #     invoice_number = models.CharField(max_length=80, blank=True)
# # # #     invoice_date = models.DateField(null=True, blank=True)

# # # #     material_status = models.CharField(
# # # #         max_length=20,
# # # #         choices=MATERIAL_STATUS,
# # # #         default="PARTIAL",
# # # #     )

# # # #     quality_status = models.CharField(
# # # #         max_length=20,
# # # #         choices=QUALITY_STATUS,
# # # #         default="PENDING",
# # # #     )

# # # #     quality_remarks = models.CharField(max_length=250, blank=True)
# # # #     quality_updated_at = models.DateTimeField(null=True, blank=True)
# # # #     remarks = models.CharField(max_length=250, blank=True)

# # # #     class Meta:
# # # #         ordering = ["id"]

# # # #         constraints = [
# # # #             models.CheckConstraint(
# # # #                 condition=Q(received_quantity__gt=0),
# # # #                 name="grn_received_quantity_positive",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(accepted_quantity__gte=0),
# # # #                 name="grn_accepted_quantity_nonnegative",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(rejected_quantity__gte=0),
# # # #                 name="grn_rejected_quantity_nonnegative",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(deviation_quantity__gte=0),
# # # #                 name="grn_deviation_quantity_nonnegative",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(billed_quantity__gte=0),
# # # #                 name="grn_billed_quantity_nonnegative",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(rate__gte=0),
# # # #                 name="grn_rate_nonnegative",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(amount__gte=0),
# # # #                 name="grn_amount_nonnegative",
# # # #             ),
# # # #         ]

# # # #     # ---------- CALCULATIONS ----------

# # # #     def calculate_material_status(self):
# # # #         received = self.received_quantity or ZERO
# # # #         accepted = self.accepted_quantity or ZERO
# # # #         rejected = self.rejected_quantity or ZERO
# # # #         deviation = self.deviation_quantity or ZERO

# # # #         if received <= ZERO:
# # # #             return "PARTIAL"

# # # #         if accepted == received:
# # # #             return "ACCEPTED"

# # # #         if rejected == received:
# # # #             return "REJECTED"

# # # #         if deviation == received:
# # # #             return "DEVIATION"

# # # #         return "PARTIAL"

# # # #     def calculate_amount(self):
# # # #         rate = self.rate or Decimal("0.00")
# # # #         received = self.received_quantity or ZERO
# # # #         return (rate * received).quantize(Decimal("0.01"))

# # # #     @property
# # # #     def inward_quantity(self):
# # # #         return self.accepted_quantity + self.deviation_quantity

# # # #     @property
# # # #     def unbilled_quantity(self):
# # # #         return max(ZERO, self.received_quantity - self.billed_quantity)

# # # #     @property
# # # #     def billing_status(self):
# # # #         if self.billed_quantity <= ZERO:
# # # #             return "UNBILLED"

# # # #         if self.billed_quantity < self.received_quantity:
# # # #             return "PARTIALLY_BILLED"

# # # #         return "FULLY_BILLED"

# # # #     # ---------- VALIDATION ----------

# # # #     def clean(self):
# # # #         super().clean()
# # # #         errors = {}

# # # #         received = self.received_quantity
# # # #         accepted = self.accepted_quantity
# # # #         rejected = self.rejected_quantity
# # # #         deviation = self.deviation_quantity
# # # #         billed = self.billed_quantity
# # # #         rate = self.rate

# # # #         if any(
# # # #             value is None
# # # #             for value in (received, accepted, rejected, deviation, billed)
# # # #         ):
# # # #             raise ValidationError("All GRN quantities must be entered.")

# # # #         if rate is not None and rate < Decimal("0.00"):
# # # #             errors["rate"] = "Rate cannot be negative."

# # # #         if received <= ZERO:
# # # #             errors["received_quantity"] = (
# # # #                 "Received quantity must be greater than zero."
# # # #             )

# # # #         if accepted < ZERO:
# # # #             errors["accepted_quantity"] = (
# # # #                 "Accepted quantity cannot be negative."
# # # #             )

# # # #         if rejected < ZERO:
# # # #             errors["rejected_quantity"] = (
# # # #                 "Rejected quantity cannot be negative."
# # # #             )

# # # #         if deviation < ZERO:
# # # #             errors["deviation_quantity"] = (
# # # #                 "Deviation quantity cannot be negative."
# # # #             )

# # # #         if billed < ZERO:
# # # #             errors["billed_quantity"] = (
# # # #                 "Billed quantity cannot be negative."
# # # #             )

# # # #         if accepted + rejected + deviation != received:
# # # #             errors["received_quantity"] = (
# # # #                 "Accepted + Rejected + Deviation must equal "
# # # #                 "Received Quantity."
# # # #             )

# # # #         if billed > received:
# # # #             errors["billed_quantity"] = (
# # # #                 "Billed quantity cannot exceed Received Quantity."
# # # #             )

# # # #         if self.billing_option not in dict(self.BILLING_OPTION_CHOICES):
# # # #             errors["billing_option"] = "Select a valid billing option."

# # # #         if errors:
# # # #             raise ValidationError(errors)

# # # #         self.material_status = self.calculate_material_status()
# # # #         self.amount = self.calculate_amount()

# # # #     # ---------- SAVE ----------

# # # #     def save(self, *args, **kwargs):
# # # #         update_fields = kwargs.get("update_fields")

# # # #         # Always keep amount in sync
# # # #         self.amount = self.calculate_amount()

# # # #         if self.receipt_id:
# # # #             receipt_status = (
# # # #                 GoodsReceipt.objects
# # # #                 .filter(pk=self.receipt_id)
# # # #                 .values_list("status", flat=True)
# # # #                 .first()
# # # #             )

# # # #             if receipt_status == "POSTED":

# # # #                 allowed_fields = {
# # # #                     "billing_option",
# # # #                     "billed_quantity",
# # # #                     "invoice_number",
# # # #                     "invoice_date",
# # # #                 }

# # # #                 if update_fields is None:
# # # #                     raise ValidationError(
# # # #                         "Posted GRN items cannot be edited directly. "
# # # #                         "Use the separate billing update operation."
# # # #                     )

# # # #                 requested_fields = set(update_fields)

# # # #                 if not requested_fields:
# # # #                     raise ValidationError(
# # # #                         "No billing fields were provided for update."
# # # #                     )

# # # #                 if not requested_fields.issubset(allowed_fields):
# # # #                     raise ValidationError(
# # # #                         "Only billing details can be updated for a posted GRN."
# # # #                     )

# # # #                 return super().save(*args, **kwargs)

# # # #         self.material_status = self.calculate_material_status()

# # # #         if update_fields is not None:
# # # #             kwargs["update_fields"] = (
# # # #                 set(update_fields) | {"material_status", "amount"}
# # # #             )

# # # #         return super().save(*args, **kwargs)

# # # #     def delete(self, *args, **kwargs):
# # # #         if self.receipt_id:
# # # #             receipt_status = (
# # # #                 GoodsReceipt.objects
# # # #                 .filter(pk=self.receipt_id)
# # # #                 .values_list("status", flat=True)
# # # #                 .first()
# # # #             )

# # # #             if receipt_status == "POSTED":
# # # #                 raise ValidationError(
# # # #                     "Items of a posted GRN cannot be deleted."
# # # #                 )

# # # #         return super().delete(*args, **kwargs)

# # # #     def __str__(self):
# # # #         return f"{self.product.code} - {self.received_quantity} KG"


# # # # # ==========================================================
# # # # # SUPPLIER INVOICE
# # # # # ==========================================================

# # # # class GoodsReceiptInvoice(models.Model):

# # # #     receipt = models.ForeignKey(
# # # #         GoodsReceipt,
# # # #         on_delete=models.CASCADE,
# # # #         related_name="invoices",
# # # #     )

# # # #     supplier = models.ForeignKey(
# # # #         Supplier,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="receipt_invoices",
# # # #     )

# # # #     invoice_number = models.CharField(max_length=100)
# # # #     invoice_date = models.DateField()
# # # #     remarks = models.TextField(blank=True)

# # # #     created_by = models.ForeignKey(
# # # #         settings.AUTH_USER_MODEL,
# # # #         on_delete=models.SET_NULL,
# # # #         null=True,
# # # #         blank=True,
# # # #         related_name="created_purchase_invoices",
# # # #     )

# # # #     created_at = models.DateTimeField(auto_now_add=True)

# # # #     class Meta:
# # # #         ordering = ["-invoice_date", "-id"]
# # # #         constraints = [
# # # #             models.UniqueConstraint(
# # # #                 fields=["supplier", "invoice_number"],
# # # #                 name="unique_supplier_purchase_invoice",
# # # #             ),
# # # #         ]

# # # #     def __str__(self):
# # # #         return f"{self.invoice_number} - {self.supplier.name}"


# # # # # ==========================================================
# # # # # SUPPLIER INVOICE ALLOCATION
# # # # # ==========================================================

# # # # class GoodsReceiptInvoiceAllocation(models.Model):

# # # #     invoice = models.ForeignKey(
# # # #         GoodsReceiptInvoice,
# # # #         on_delete=models.CASCADE,
# # # #         related_name="allocations",
# # # #     )

# # # #     grn_item = models.ForeignKey(
# # # #         GoodsReceiptItem,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="invoice_allocations",
# # # #     )

# # # #     billed_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         validators=[MinValueValidator(Decimal("0.001"))],
# # # #     )

# # # #     remarks = models.CharField(max_length=250, blank=True)

# # # #     class Meta:
# # # #         ordering = ["id"]
# # # #         constraints = [
# # # #             models.UniqueConstraint(
# # # #                 fields=["invoice", "grn_item"],
# # # #                 name="unique_invoice_grn_material",
# # # #             ),
# # # #             models.CheckConstraint(
# # # #                 condition=Q(billed_quantity__gt=0),
# # # #                 name="invoice_billed_quantity_positive",
# # # #             ),
# # # #         ]

# # # #     def __str__(self):
# # # #         return f"{self.invoice.invoice_number} - {self.grn_item}"


# # # # # ==========================================================
# # # # # DEPARTMENT STOCK (kept for future use)
# # # # # ==========================================================

# # # # class DepartmentStock(models.Model):

# # # #     product = models.ForeignKey(
# # # #         Product,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="department_stocks",
# # # #     )

# # # #     warehouse = models.CharField(
# # # #         max_length=150,
# # # #         choices=Product.WAREHOUSE_CHOICES,
# # # #     )

# # # #     department = models.ForeignKey(
# # # #         Department,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="stocks",
# # # #     )

# # # #     received_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #     )

# # # #     qc_hold_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #     )

# # # #     rejected_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=ZERO,
# # # #         validators=[MinValueValidator(ZERO)],
# # # #     )

# # # #     updated_at = models.DateTimeField(auto_now=True)

# # # #     class Meta:
# # # #         ordering = ["warehouse", "department", "product__code"]
# # # #         constraints = [
# # # #             models.UniqueConstraint(
# # # #                 fields=["product", "warehouse", "department"],
# # # #                 name="unique_department_stock",
# # # #             ),
# # # #         ]

# # # #     def __str__(self):
# # # #         return (
# # # #             f"{self.product.code} | {self.warehouse} | "
# # # #             f"{self.department.code}"
# # # #         )

# # # #     @property
# # # #     def available_quantity(self):
# # # #         return (
# # # #             self.received_quantity
# # # #             - self.qc_hold_quantity
# # # #             - self.rejected_quantity
# # # #         )
















# # # from decimal import Decimal
# # # from uuid import uuid4

# # # from django.conf import settings
# # # from django.core.exceptions import ValidationError
# # # from django.core.validators import MinValueValidator
# # # from django.db import models, transaction
# # # from django.db.models import Q, Sum
# # # from django.utils import timezone

# # # from products.models import Product, WarehouseStock, StockMovement


# # # ZERO = Decimal("0.000")


# # # # ==========================================================
# # # # DEPARTMENT (kept for future use)
# # # # ==========================================================

# # # class Department(models.Model):

# # #     code = models.CharField(max_length=20, unique=True)
# # #     name = models.CharField(max_length=120)
# # #     description = models.TextField(blank=True)
# # #     is_active = models.BooleanField(default=True)
# # #     created_at = models.DateTimeField(auto_now_add=True)

# # #     class Meta:
# # #         ordering = ["name"]

# # #     def __str__(self):
# # #         return f"{self.code} - {self.name}"


# # # # ==========================================================
# # # # SUPPLIER
# # # # ==========================================================

# # # class Supplier(models.Model):

# # #     supplier_code = models.CharField(max_length=40, unique=True)
# # #     name = models.CharField(max_length=180)
# # #     gstin = models.CharField(max_length=20, blank=True)
# # #     contact_person = models.CharField(max_length=120, blank=True)
# # #     phone = models.CharField(max_length=20, blank=True)
# # #     email = models.EmailField(blank=True)
# # #     address = models.TextField(blank=True)
# # #     city = models.CharField(max_length=100, blank=True)
# # #     state = models.CharField(max_length=100, blank=True)
# # #     pincode = models.CharField(max_length=12, blank=True)
# # #     payment_terms = models.CharField(max_length=150, blank=True)
# # #     is_active = models.BooleanField(default=True)
# # #     created_at = models.DateTimeField(auto_now_add=True)

# # #     class Meta:
# # #         ordering = ["name"]

# # #     def __str__(self):
# # #         return f"{self.supplier_code} - {self.name}"


# # # # ==========================================================
# # # # PURCHASE ORDER (Material In Transit) — Head Office
# # # # ==========================================================

# # # class PurchaseOrder(models.Model):

# # #     STATUS_CHOICES = [
# # #         ("DRAFT", "Draft"),
# # #         ("OPEN", "Open / In Transit"),
# # #         ("PARTIAL", "Partially Received"),
# # #         ("COMPLETED", "Completed"),
# # #         ("CANCELLED", "Cancelled"),
# # #     ]

# # #     po_number = models.CharField(max_length=50, unique=True)
# # #     po_date = models.DateField(default=timezone.localdate)

# # #     supplier = models.ForeignKey(
# # #         Supplier,
# # #         on_delete=models.PROTECT,
# # #         related_name="purchase_orders",
# # #     )

# # #     warehouse = models.CharField(
# # #         max_length=150,
# # #         choices=Product.WAREHOUSE_CHOICES,
# # #     )

# # #     expected_delivery_date = models.DateField(null=True, blank=True)
# # #     remarks = models.TextField(blank=True)

# # #     status = models.CharField(
# # #         max_length=15,
# # #         choices=STATUS_CHOICES,
# # #         default="DRAFT",
# # #     )

# # #     created_by = models.ForeignKey(
# # #         settings.AUTH_USER_MODEL,
# # #         on_delete=models.SET_NULL,
# # #         null=True, blank=True,
# # #         related_name="purchase_orders_created",
# # #     )

# # #     created_at = models.DateTimeField(auto_now_add=True)
# # #     updated_at = models.DateTimeField(auto_now=True)

# # #     class Meta:
# # #         ordering = ["-po_date", "-id"]

# # #     def __str__(self):
# # #         return self.po_number

# # #     @property
# # #     def total_quantity(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_received_quantity(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("received_quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_pending_quantity(self):
# # #         return max(ZERO, self.total_quantity - self.total_received_quantity)

# # #     @property
# # #     def total_amount(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("amount"))["total"]
# # #             or Decimal("0.00")
# # #         )

# # #     @property
# # #     def is_fully_received(self):
# # #         return (
# # #             self.total_quantity > ZERO
# # #             and self.total_received_quantity >= self.total_quantity
# # #         )

# # #     def refresh_status(self):
# # #         if self.status in {"CANCELLED", "COMPLETED"}:
# # #             return

# # #         if self.total_received_quantity <= ZERO:
# # #             self.status = "OPEN"
# # #         elif self.is_fully_received:
# # #             self.status = "COMPLETED"
# # #         else:
# # #             self.status = "PARTIAL"

# # #         self.save(update_fields=["status", "updated_at"])


# # # class PurchaseOrderItem(models.Model):

# # #     purchase_order = models.ForeignKey(
# # #         PurchaseOrder,
# # #         on_delete=models.CASCADE,
# # #         related_name="items",
# # #     )

# # #     product = models.ForeignKey(
# # #         Product,
# # #         on_delete=models.PROTECT,
# # #         related_name="purchase_order_items",
# # #     )

# # #     grade = models.CharField(
# # #         max_length=100, blank=True,
# # #         help_text="Material grade / specification",
# # #     )

# # #     quantity = models.DecimalField(
# # #         max_digits=12, decimal_places=3,
# # #         validators=[MinValueValidator(Decimal("0.001"))],
# # #     )

# # #     uom = models.CharField(max_length=20, default="KG")

# # #     price = models.DecimalField(
# # #         max_digits=12, decimal_places=2,
# # #         default=Decimal("0.00"),
# # #         validators=[MinValueValidator(Decimal("0.00"))],
# # #     )

# # #     amount = models.DecimalField(
# # #         max_digits=14, decimal_places=2,
# # #         default=Decimal("0.00"),
# # #         editable=False,
# # #     )

# # #     received_quantity = models.DecimalField(
# # #         max_digits=12, decimal_places=3,
# # #         default=ZERO,
# # #         editable=False,
# # #     )

# # #     remarks = models.CharField(max_length=250, blank=True)

# # #     class Meta:
# # #         ordering = ["id"]

# # #     def __str__(self):
# # #         return f"{self.purchase_order.po_number} — {self.product.code}"

# # #     @property
# # #     def pending_quantity(self):
# # #         return max(ZERO, self.quantity - self.received_quantity)

# # #     @property
# # #     def is_fully_received(self):
# # #         return self.received_quantity >= self.quantity

# # #     def save(self, *args, **kwargs):
# # #         self.amount = (self.price or ZERO) * (self.quantity or ZERO)
# # #         super().save(*args, **kwargs)


# # # # ==========================================================
# # # # GOODS RECEIPT NOTE
# # # # ==========================================================

# # # class GoodsReceipt(models.Model):

# # #     STATUS_CHOICES = [
# # #         ("DRAFT", "Draft"),
# # #         ("POSTED", "Posted"),
# # #         ("CANCELLED", "Cancelled"),
# # #     ]

# # #     COLLECTION_CHOICES = [
# # #         ("SELF", "Self Collect"),
# # #         ("TRANSPORT", "Transport Service"),
# # #     ]

# # #     supplier = models.ForeignKey(
# # #         Supplier,
# # #         on_delete=models.PROTECT,
# # #         related_name="goods_receipts",
# # #     )

# # #     grn_number = models.CharField(max_length=40, unique=True)
# # #     grn_date = models.DateField(default=timezone.localdate)
# # #     po_number = models.CharField(max_length=50, blank=True)
# # #     po_date = models.DateField(null=True, blank=True)

# # #     warehouse = models.CharField(
# # #         max_length=150,
# # #         choices=Product.WAREHOUSE_CHOICES,
# # #     )

# # #     invoice_received = models.BooleanField(default=False)
# # #     eway_bill_received = models.BooleanField(default=False)
# # #     gr_received = models.BooleanField(default=False)
# # #     coa_received = models.BooleanField(default=False)

# # #     remarks = models.TextField(blank=True)
# # #     received_by = models.CharField(max_length=120, blank=True)
# # #     designation = models.CharField(max_length=120, blank=True)
# # #     signature_name = models.CharField(max_length=120, blank=True)

# # #     status = models.CharField(
# # #         max_length=15,
# # #         choices=STATUS_CHOICES,
# # #         default="DRAFT",
# # #     )

# # #     created_at = models.DateTimeField(auto_now_add=True)
# # #     posted_at = models.DateTimeField(null=True, blank=True)

# # #     # ---------- PO LINK ----------
# # #     purchase_order = models.ForeignKey(
# # #         "PurchaseOrder",
# # #         on_delete=models.SET_NULL,
# # #         null=True, blank=True,
# # #         related_name="goods_receipts",
# # #     )

# # #     # ---------- TRANSPORT DETAILS (Warehouse Incharge) ----------
# # #     collection_mode = models.CharField(
# # #         max_length=15,
# # #         choices=COLLECTION_CHOICES,
# # #         default="TRANSPORT",
# # #     )

# # #     vehicle_number = models.CharField(max_length=40, blank=True)
# # #     transporter_name = models.CharField(max_length=150, blank=True)
# # #     transporter_mobile = models.CharField(max_length=20, blank=True)
# # #     eway_bill_number = models.CharField(max_length=50, blank=True)
# # #     supplier_invoice_number = models.CharField(max_length=100, blank=True)

# # #     freight_cost = models.DecimalField(
# # #         max_digits=12, decimal_places=2,
# # #         default=Decimal("0.00"),
# # #         validators=[MinValueValidator(Decimal("0.00"))],
# # #     )

# # #     labour_charge = models.DecimalField(
# # #         max_digits=12, decimal_places=2,
# # #         default=Decimal("0.00"),
# # #         validators=[MinValueValidator(Decimal("0.00"))],
# # #     )

# # #     class Meta:
# # #         ordering = ["-grn_date", "-id"]

# # #     def __str__(self):
# # #         return self.grn_number

# # #     @property
# # #     def total_received(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("received_quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_accepted(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("accepted_quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_rejected(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("rejected_quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_deviation(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("deviation_quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_billed(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("billed_quantity"))["total"]
# # #             or ZERO
# # #         )

# # #     @property
# # #     def total_unbilled(self):
# # #         return max(ZERO, self.total_received - self.total_billed)

# # #     @property
# # #     def total_amount(self):
# # #         return (
# # #             self.items.aggregate(total=Sum("amount"))["total"]
# # #             or Decimal("0.00")
# # #         )

# # #     @property
# # #     def billing_status(self):
# # #         received = self.total_received
# # #         billed = self.total_billed

# # #         if received <= ZERO or billed <= ZERO:
# # #             return "UNBILLED"

# # #         if billed >= received:
# # #             return "FULLY_BILLED"

# # #         return "PARTIALLY_BILLED"

# # #     def clean(self):
# # #         super().clean()
# # #         errors = {}

# # #         if self.status == "POSTED" and not self.posted_at:
# # #             errors["posted_at"] = "A posted GRN must have a posting date."

# # #         if self.status != "POSTED" and self.posted_at:
# # #             errors["posted_at"] = "Only a posted GRN can have a posting date."

# # #         if errors:
# # #             raise ValidationError(errors)

# # #     def delete(self, *args, **kwargs):
# # #         if self.status == "POSTED":
# # #             raise ValidationError("A posted GRN cannot be deleted.")
# # #         return super().delete(*args, **kwargs)

# # #     def post(self):

# # #         if not self.pk:
# # #             raise ValidationError("Save the GRN before posting.")

# # #         with transaction.atomic():

# # #             grn = (
# # #                 GoodsReceipt.objects
# # #                 .select_for_update()
# # #                 .select_related("supplier")
# # #                 .get(pk=self.pk)
# # #             )

# # #             if grn.status != "DRAFT":
# # #                 raise ValidationError("Only draft GRNs can be posted.")

# # #             items = list(
# # #                 grn.items.select_related("product").order_by("id")
# # #             )

# # #             if not items:
# # #                 raise ValidationError(
# # #                     "Add at least one material before posting."
# # #                 )

# # #             for item in items:

# # #                 item.full_clean()
# # #                 item.save(update_fields=["material_status", "amount"])

# # #                 inward_quantity = (
# # #                     item.accepted_quantity + item.deviation_quantity
# # #                 )

# # #                 if inward_quantity <= ZERO:
# # #                     continue

# # #                 stock, created = WarehouseStock.objects.get_or_create(
# # #                     product=item.product,
# # #                     warehouse=grn.warehouse,
# # #                     defaults={
# # #                         "opening_stock": ZERO,
# # #                         "minimum_stock": ZERO,
# # #                         "reorder_quantity": ZERO,
# # #                         "reserved_quantity": ZERO,
# # #                         "qc_hold_quantity": ZERO,
# # #                     },
# # #                 )

# # #                 stock = (
# # #                     WarehouseStock.objects
# # #                     .select_for_update()
# # #                     .get(pk=stock.pk)
# # #                 )

# # #                 StockMovement.objects.create(
# # #                     warehouse_stock=stock,
# # #                     movement_type="PURCHASE_RECEIPT",
# # #                     quantity=inward_quantity,
# # #                     reference=grn.grn_number,
# # #                     notes=(
# # #                         f"Purchase GRN {grn.grn_number}; "
# # #                         f"Supplier: {grn.supplier.name}; "
# # #                         f"Product: {item.product.code}"
# # #                     )[:250],
# # #                 )

# # #                 if item.deviation_quantity > ZERO:
# # #                     stock.qc_hold_quantity += item.deviation_quantity
# # #                     stock.save(update_fields=[
# # #                         "qc_hold_quantity", "updated_at",
# # #                     ])

# # #             grn.status = "POSTED"
# # #             grn.posted_at = timezone.now()
# # #             grn.save(update_fields=["status", "posted_at"])

# # #             self.status = grn.status
# # #             self.posted_at = grn.posted_at


# # # # ==========================================================
# # # # GOODS RECEIPT ITEM
# # # # ==========================================================

# # # class GoodsReceiptItem(models.Model):

# # #     MATERIAL_STATUS = [
# # #         ("ACCEPTED", "Material Accepted"),
# # #         ("REJECTED", "Material Rejected"),
# # #         ("DEVIATION", "Material Under Deviation"),
# # #         ("PARTIAL", "Partially Accepted / Rejected / Deviation"),
# # #     ]

# # #     QUALITY_STATUS = [
# # #         ("PENDING", "Pending Inspection"),
# # #         ("ACCEPTED", "Quality Accepted"),
# # #         ("REJECTED", "Quality Rejected"),
# # #         ("DEVIATION", "Quality Deviation"),
# # #     ]

# # #     BILLING_OPTION_CHOICES = [
# # #         ("UNBILLED", "Unbilled"),
# # #         ("BILL", "Bill"),
# # #     ]

# # #     receipt = models.ForeignKey(
# # #         GoodsReceipt,
# # #         on_delete=models.CASCADE,
# # #         related_name="items",
# # #     )

# # #     product = models.ForeignKey(
# # #         Product,
# # #         on_delete=models.PROTECT,
# # #         related_name="purchase_receipt_items",
# # #     )

# # #     batch_lot_number = models.CharField(max_length=100, blank=True)

# # #     # ---------- PO ITEM LINK ----------
# # #     po_item = models.ForeignKey(
# # #         "PurchaseOrderItem",
# # #         on_delete=models.SET_NULL,
# # #         null=True, blank=True,
# # #         related_name="grn_items",
# # #     )

# # #     # ---------- LINKED GRADE ----------
# # #     grade = models.CharField(
# # #         max_length=100, blank=True,
# # #         help_text="Grade as per PO / material specification",
# # #     )

# # #     # ---------- RATE & AMOUNT ----------
# # #     rate = models.DecimalField(
# # #         max_digits=12,
# # #         decimal_places=2,
# # #         default=Decimal("0.00"),
# # #         validators=[MinValueValidator(Decimal("0.00"))],
# # #         help_text="Purchase rate per unit",
# # #     )

# # #     amount = models.DecimalField(
# # #         max_digits=16,
# # #         decimal_places=2,
# # #         default=Decimal("0.00"),
# # #         validators=[MinValueValidator(Decimal("0.00"))],
# # #         editable=False,
# # #         help_text="rate × received_quantity (auto-calculated)",
# # #     )

# # #     received_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         validators=[MinValueValidator(Decimal("0.001"))],
# # #     )

# # #     accepted_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #     )

# # #     rejected_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #     )

# # #     deviation_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #     )

# # #     billing_option = models.CharField(
# # #         max_length=12,
# # #         choices=BILLING_OPTION_CHOICES,
# # #         default="UNBILLED",
# # #         db_index=True,
# # #     )

# # #     billed_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #         help_text="Quantity billed by the supplier",
# # #     )

# # #     invoice_number = models.CharField(max_length=80, blank=True)
# # #     invoice_date = models.DateField(null=True, blank=True)

# # #     material_status = models.CharField(
# # #         max_length=20,
# # #         choices=MATERIAL_STATUS,
# # #         default="PARTIAL",
# # #     )

# # #     quality_status = models.CharField(
# # #         max_length=20,
# # #         choices=QUALITY_STATUS,
# # #         default="PENDING",
# # #     )

# # #     quality_remarks = models.CharField(max_length=250, blank=True)
# # #     quality_updated_at = models.DateTimeField(null=True, blank=True)
# # #     remarks = models.CharField(max_length=250, blank=True)

# # #     class Meta:
# # #         ordering = ["id"]

# # #         constraints = [
# # #             models.CheckConstraint(
# # #                 condition=Q(received_quantity__gt=0),
# # #                 name="grn_received_quantity_positive",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(accepted_quantity__gte=0),
# # #                 name="grn_accepted_quantity_nonnegative",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(rejected_quantity__gte=0),
# # #                 name="grn_rejected_quantity_nonnegative",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(deviation_quantity__gte=0),
# # #                 name="grn_deviation_quantity_nonnegative",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(billed_quantity__gte=0),
# # #                 name="grn_billed_quantity_nonnegative",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(rate__gte=0),
# # #                 name="grn_rate_nonnegative",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(amount__gte=0),
# # #                 name="grn_amount_nonnegative",
# # #             ),
# # #         ]

# # #     def calculate_material_status(self):
# # #         received = self.received_quantity or ZERO
# # #         accepted = self.accepted_quantity or ZERO
# # #         rejected = self.rejected_quantity or ZERO
# # #         deviation = self.deviation_quantity or ZERO

# # #         if received <= ZERO:
# # #             return "PARTIAL"

# # #         if accepted == received:
# # #             return "ACCEPTED"

# # #         if rejected == received:
# # #             return "REJECTED"

# # #         if deviation == received:
# # #             return "DEVIATION"

# # #         return "PARTIAL"

# # #     def calculate_amount(self):
# # #         rate = self.rate or Decimal("0.00")
# # #         received = self.received_quantity or ZERO
# # #         return (rate * received).quantize(Decimal("0.01"))

# # #     @property
# # #     def inward_quantity(self):
# # #         return self.accepted_quantity + self.deviation_quantity

# # #     @property
# # #     def unbilled_quantity(self):
# # #         return max(ZERO, self.received_quantity - self.billed_quantity)

# # #     @property
# # #     def billing_status(self):
# # #         if self.billed_quantity <= ZERO:
# # #             return "UNBILLED"

# # #         if self.billed_quantity < self.received_quantity:
# # #             return "PARTIALLY_BILLED"

# # #         return "FULLY_BILLED"

# # #     def clean(self):
# # #         super().clean()
# # #         errors = {}

# # #         received = self.received_quantity
# # #         accepted = self.accepted_quantity
# # #         rejected = self.rejected_quantity
# # #         deviation = self.deviation_quantity
# # #         billed = self.billed_quantity
# # #         rate = self.rate

# # #         if any(
# # #             value is None
# # #             for value in (received, accepted, rejected, deviation, billed)
# # #         ):
# # #             raise ValidationError("All GRN quantities must be entered.")

# # #         if rate is not None and rate < Decimal("0.00"):
# # #             errors["rate"] = "Rate cannot be negative."

# # #         if received <= ZERO:
# # #             errors["received_quantity"] = (
# # #                 "Received quantity must be greater than zero."
# # #             )

# # #         if accepted < ZERO:
# # #             errors["accepted_quantity"] = (
# # #                 "Accepted quantity cannot be negative."
# # #             )

# # #         if rejected < ZERO:
# # #             errors["rejected_quantity"] = (
# # #                 "Rejected quantity cannot be negative."
# # #             )

# # #         if deviation < ZERO:
# # #             errors["deviation_quantity"] = (
# # #                 "Deviation quantity cannot be negative."
# # #             )

# # #         if billed < ZERO:
# # #             errors["billed_quantity"] = (
# # #                 "Billed quantity cannot be negative."
# # #             )

# # #         if accepted + rejected + deviation != received:
# # #             errors["received_quantity"] = (
# # #                 "Accepted + Rejected + Deviation must equal "
# # #                 "Received Quantity."
# # #             )

# # #         if billed > received:
# # #             errors["billed_quantity"] = (
# # #                 "Billed quantity cannot exceed Received Quantity."
# # #             )

# # #         if self.billing_option not in dict(self.BILLING_OPTION_CHOICES):
# # #             errors["billing_option"] = "Select a valid billing option."

# # #         if errors:
# # #             raise ValidationError(errors)

# # #         self.material_status = self.calculate_material_status()
# # #         self.amount = self.calculate_amount()

# # #     def save(self, *args, **kwargs):
# # #         update_fields = kwargs.get("update_fields")

# # #         self.amount = self.calculate_amount()

# # #         if self.receipt_id:
# # #             receipt_status = (
# # #                 GoodsReceipt.objects
# # #                 .filter(pk=self.receipt_id)
# # #                 .values_list("status", flat=True)
# # #                 .first()
# # #             )

# # #             if receipt_status == "POSTED":

# # #                 allowed_fields = {
# # #                     "billing_option",
# # #                     "billed_quantity",
# # #                     "invoice_number",
# # #                     "invoice_date",
# # #                 }

# # #                 if update_fields is None:
# # #                     raise ValidationError(
# # #                         "Posted GRN items cannot be edited directly. "
# # #                         "Use the separate billing update operation."
# # #                     )

# # #                 requested_fields = set(update_fields)

# # #                 if not requested_fields:
# # #                     raise ValidationError(
# # #                         "No billing fields were provided for update."
# # #                     )

# # #                 if not requested_fields.issubset(allowed_fields):
# # #                     raise ValidationError(
# # #                         "Only billing details can be updated for a posted GRN."
# # #                     )

# # #                 return super().save(*args, **kwargs)

# # #         self.material_status = self.calculate_material_status()

# # #         if update_fields is not None:
# # #             kwargs["update_fields"] = (
# # #                 set(update_fields) | {"material_status", "amount"}
# # #             )

# # #         return super().save(*args, **kwargs)

# # #     def delete(self, *args, **kwargs):
# # #         if self.receipt_id:
# # #             receipt_status = (
# # #                 GoodsReceipt.objects
# # #                 .filter(pk=self.receipt_id)
# # #                 .values_list("status", flat=True)
# # #                 .first()
# # #             )

# # #             if receipt_status == "POSTED":
# # #                 raise ValidationError(
# # #                     "Items of a posted GRN cannot be deleted."
# # #                 )

# # #         return super().delete(*args, **kwargs)

# # #     def __str__(self):
# # #         return f"{self.product.code} - {self.received_quantity} KG"


# # # # ==========================================================
# # # # SUPPLIER INVOICE
# # # # ==========================================================

# # # class GoodsReceiptInvoice(models.Model):

# # #     receipt = models.ForeignKey(
# # #         GoodsReceipt,
# # #         on_delete=models.CASCADE,
# # #         related_name="invoices",
# # #     )

# # #     supplier = models.ForeignKey(
# # #         Supplier,
# # #         on_delete=models.PROTECT,
# # #         related_name="receipt_invoices",
# # #     )

# # #     invoice_number = models.CharField(max_length=100)
# # #     invoice_date = models.DateField()
# # #     remarks = models.TextField(blank=True)

# # #     created_by = models.ForeignKey(
# # #         settings.AUTH_USER_MODEL,
# # #         on_delete=models.SET_NULL,
# # #         null=True,
# # #         blank=True,
# # #         related_name="created_purchase_invoices",
# # #     )

# # #     created_at = models.DateTimeField(auto_now_add=True)

# # #     class Meta:
# # #         ordering = ["-invoice_date", "-id"]
# # #         constraints = [
# # #             models.UniqueConstraint(
# # #                 fields=["supplier", "invoice_number"],
# # #                 name="unique_supplier_purchase_invoice",
# # #             ),
# # #         ]

# # #     def __str__(self):
# # #         return f"{self.invoice_number} - {self.supplier.name}"


# # # # ==========================================================
# # # # SUPPLIER INVOICE ALLOCATION
# # # # ==========================================================

# # # class GoodsReceiptInvoiceAllocation(models.Model):

# # #     invoice = models.ForeignKey(
# # #         GoodsReceiptInvoice,
# # #         on_delete=models.CASCADE,
# # #         related_name="allocations",
# # #     )

# # #     grn_item = models.ForeignKey(
# # #         GoodsReceiptItem,
# # #         on_delete=models.PROTECT,
# # #         related_name="invoice_allocations",
# # #     )

# # #     billed_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         validators=[MinValueValidator(Decimal("0.001"))],
# # #     )

# # #     remarks = models.CharField(max_length=250, blank=True)

# # #     class Meta:
# # #         ordering = ["id"]
# # #         constraints = [
# # #             models.UniqueConstraint(
# # #                 fields=["invoice", "grn_item"],
# # #                 name="unique_invoice_grn_material",
# # #             ),
# # #             models.CheckConstraint(
# # #                 condition=Q(billed_quantity__gt=0),
# # #                 name="invoice_billed_quantity_positive",
# # #             ),
# # #         ]

# # #     def __str__(self):
# # #         return f"{self.invoice.invoice_number} - {self.grn_item}"


# # # # ==========================================================
# # # # DEPARTMENT STOCK (kept for future use)
# # # # ==========================================================

# # # class DepartmentStock(models.Model):

# # #     product = models.ForeignKey(
# # #         Product,
# # #         on_delete=models.PROTECT,
# # #         related_name="department_stocks",
# # #     )

# # #     warehouse = models.CharField(
# # #         max_length=150,
# # #         choices=Product.WAREHOUSE_CHOICES,
# # #     )

# # #     department = models.ForeignKey(
# # #         Department,
# # #         on_delete=models.PROTECT,
# # #         related_name="stocks",
# # #     )

# # #     received_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #     )

# # #     qc_hold_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #     )

# # #     rejected_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=ZERO,
# # #         validators=[MinValueValidator(ZERO)],
# # #     )

# # #     updated_at = models.DateTimeField(auto_now=True)

# # #     class Meta:
# # #         ordering = ["warehouse", "department", "product__code"]
# # #         constraints = [
# # #             models.UniqueConstraint(
# # #                 fields=["product", "warehouse", "department"],
# # #                 name="unique_department_stock",
# # #             ),
# # #         ]

# # #     def __str__(self):
# # #         return (
# # #             f"{self.product.code} | {self.warehouse} | "
# # #             f"{self.department.code}"
# # #         )

# # #     @property
# # #     def available_quantity(self):
# # #         return (
# # #             self.received_quantity
# # #             - self.qc_hold_quantity
# # #             - self.rejected_quantity
# # #         )
















# # from decimal import Decimal
# # from uuid import uuid4

# # from django.conf import settings
# # from django.core.exceptions import ValidationError
# # from django.core.validators import MinValueValidator
# # from django.db import models, transaction
# # from django.db.models import Q, Sum
# # from django.utils import timezone

# # from products.models import Product, WarehouseStock, StockMovement


# # ZERO = Decimal("0.000")


# # # ==========================================================
# # # DEPARTMENT
# # # ==========================================================

# # class Department(models.Model):
# #     code = models.CharField(max_length=20, unique=True)
# #     name = models.CharField(max_length=120)
# #     description = models.TextField(blank=True)
# #     is_active = models.BooleanField(default=True)
# #     created_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["name"]

# #     def __str__(self):
# #         return f"{self.code} - {self.name}"


# # # ==========================================================
# # # SUPPLIER
# # # ==========================================================

# # class Supplier(models.Model):
# #     supplier_code = models.CharField(max_length=40, unique=True)
# #     name = models.CharField(max_length=180)
# #     gstin = models.CharField(max_length=20, blank=True)
# #     contact_person = models.CharField(max_length=120, blank=True)
# #     phone = models.CharField(max_length=20, blank=True)
# #     email = models.EmailField(blank=True)
# #     address = models.TextField(blank=True)
# #     city = models.CharField(max_length=100, blank=True)
# #     state = models.CharField(max_length=100, blank=True)
# #     pincode = models.CharField(max_length=12, blank=True)
# #     payment_terms = models.CharField(max_length=150, blank=True)
# #     is_active = models.BooleanField(default=True)
# #     created_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["name"]

# #     def __str__(self):
# #         return f"{self.supplier_code} - {self.name}"


# # # ==========================================================
# # # PURCHASE ORDER
# # # ==========================================================

# # class PurchaseOrder(models.Model):
# #     STATUS_CHOICES = [
# #         ("DRAFT", "Draft"),
# #         ("OPEN", "Open / In Transit"),
# #         ("PARTIAL", "Partially Received"),
# #         ("COMPLETED", "Completed"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     po_number = models.CharField(max_length=50, unique=True)
# #     po_date = models.DateField(default=timezone.localdate)
# #     supplier = models.ForeignKey(
# #         Supplier, on_delete=models.PROTECT, related_name="purchase_orders",
# #     )
# #     warehouse = models.CharField(
# #         max_length=150, choices=Product.WAREHOUSE_CHOICES,
# #     )
# #     expected_delivery_date = models.DateField(null=True, blank=True)
# #     remarks = models.TextField(blank=True)
# #     status = models.CharField(
# #         max_length=15, choices=STATUS_CHOICES, default="DRAFT",
# #     )
# #     created_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
# #         null=True, blank=True, related_name="purchase_orders_created",
# #     )
# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["-po_date", "-id"]

# #     def __str__(self):
# #         return self.po_number

# #     @property
# #     def total_quantity(self):
# #         return self.items.aggregate(total=Sum("quantity"))["total"] or ZERO

# #     @property
# #     def total_received_quantity(self):
# #         return (self.items.aggregate(total=Sum("received_quantity"))["total"]
# #                 or ZERO)

# #     @property
# #     def total_pending_quantity(self):
# #         return max(ZERO, self.total_quantity - self.total_received_quantity)

# #     @property
# #     def total_amount(self):
# #         return (self.items.aggregate(total=Sum("amount"))["total"]
# #                 or Decimal("0.00"))

# #     @property
# #     def is_fully_received(self):
# #         return (self.total_quantity > ZERO
# #                 and self.total_received_quantity >= self.total_quantity)

# #     def refresh_status(self):
# #         if self.status in {"CANCELLED", "COMPLETED"}:
# #             return
# #         if self.total_received_quantity <= ZERO:
# #             self.status = "OPEN"
# #         elif self.is_fully_received:
# #             self.status = "COMPLETED"
# #         else:
# #             self.status = "PARTIAL"
# #         self.save(update_fields=["status", "updated_at"])


# # class PurchaseOrderItem(models.Model):
# #     purchase_order = models.ForeignKey(
# #         PurchaseOrder, on_delete=models.CASCADE, related_name="items",
# #     )
# #     product = models.ForeignKey(
# #         Product, on_delete=models.PROTECT, related_name="purchase_order_items",
# #     )
# #     grade = models.CharField(
# #         max_length=100, blank=True,
# #         help_text="Material grade / specification",
# #     )
# #     quantity = models.DecimalField(
# #         max_digits=12, decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )
# #     uom = models.CharField(max_length=20, default="KG")
# #     price = models.DecimalField(
# #         max_digits=12, decimal_places=2, default=Decimal("0.00"),
# #         validators=[MinValueValidator(Decimal("0.00"))],
# #     )
# #     amount = models.DecimalField(
# #         max_digits=14, decimal_places=2, default=Decimal("0.00"),
# #         editable=False,
# #     )
# #     received_quantity = models.DecimalField(
# #         max_digits=12, decimal_places=3, default=ZERO, editable=False,
# #     )
# #     remarks = models.CharField(max_length=250, blank=True)

# #     class Meta:
# #         ordering = ["id"]

# #     def __str__(self):
# #         return f"{self.purchase_order.po_number} — {self.product.code}"

# #     @property
# #     def pending_quantity(self):
# #         return max(ZERO, self.quantity - self.received_quantity)

# #     @property
# #     def is_fully_received(self):
# #         return self.received_quantity >= self.quantity

# #     def save(self, *args, **kwargs):
# #         self.amount = (self.price or ZERO) * (self.quantity or ZERO)
# #         super().save(*args, **kwargs)


# # # ==========================================================
# # # GOODS RECEIPT NOTE  (SIMPLE WORKFLOW)
# # # PENDING → RECEIVING → COMPLETED
# # # ==========================================================

# # class GoodsReceipt(models.Model):
# #     STATUS_CHOICES = [
# #         ("PENDING", "Pending"),
# #         ("RECEIVING", "Receiving"),
# #         ("COMPLETED", "Completed"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     COLLECTION_CHOICES = [
# #         ("SELF", "Self Collect"),
# #         ("TRANSPORT", "Transport Service"),
# #     ]

# #     supplier = models.ForeignKey(
# #         Supplier, on_delete=models.PROTECT, related_name="goods_receipts",
# #     )
# #     grn_number = models.CharField(max_length=40, unique=True)
# #     grn_date = models.DateField(default=timezone.localdate)
# #     po_number = models.CharField(max_length=50, blank=True)
# #     po_date = models.DateField(null=True, blank=True)
# #     warehouse = models.CharField(
# #         max_length=150, choices=Product.WAREHOUSE_CHOICES,
# #     )

# #     invoice_received = models.BooleanField(default=False)
# #     eway_bill_received = models.BooleanField(default=False)
# #     gr_received = models.BooleanField(default=False)
# #     coa_received = models.BooleanField(default=False)

# #     remarks = models.TextField(blank=True)
# #     received_by = models.CharField(max_length=120, blank=True)
# #     designation = models.CharField(max_length=120, blank=True)
# #     signature_name = models.CharField(max_length=120, blank=True)

# #     status = models.CharField(
# #         max_length=25, choices=STATUS_CHOICES, default="PENDING",
# #     )
# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)
# #     posted_at = models.DateTimeField(null=True, blank=True)

# #     submitted_at = models.DateTimeField(null=True, blank=True)
# #     submitted_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
# #         null=True, blank=True, related_name="grns_submitted",
# #     )

# #     # Legacy column kept in DB from previous workflow.
# #     # Must have default="" so SQLite does not reject INSERTs.
# #     clarification_note = models.TextField(blank=True, default="")

# #     purchase_order = models.ForeignKey(
# #         "PurchaseOrder", on_delete=models.SET_NULL,
# #         null=True, blank=True, related_name="goods_receipts",
# #     )

# #     collection_mode = models.CharField(
# #         max_length=15, choices=COLLECTION_CHOICES, default="TRANSPORT",
# #     )
# #     vehicle_number = models.CharField(max_length=40, blank=True)
# #     transporter_name = models.CharField(max_length=150, blank=True)
# #     transporter_mobile = models.CharField(max_length=20, blank=True)
# #     eway_bill_number = models.CharField(max_length=50, blank=True)
# #     supplier_invoice_number = models.CharField(max_length=100, blank=True)

# #     freight_cost = models.DecimalField(
# #         max_digits=12, decimal_places=2, default=Decimal("0.00"),
# #         validators=[MinValueValidator(Decimal("0.00"))],
# #     )
# #     labour_charge = models.DecimalField(
# #         max_digits=12, decimal_places=2, default=Decimal("0.00"),
# #         validators=[MinValueValidator(Decimal("0.00"))],
# #     )

# #     class Meta:
# #         ordering = ["-grn_date", "-id"]

# #     def __str__(self):
# #         return self.grn_number

# #     @property
# #     def total_received(self):
# #         return self.items.aggregate(t=Sum("received_quantity"))["t"] or ZERO

# #     @property
# #     def total_accepted(self):
# #         return self.items.aggregate(t=Sum("accepted_quantity"))["t"] or ZERO

# #     @property
# #     def total_rejected(self):
# #         return self.items.aggregate(t=Sum("rejected_quantity"))["t"] or ZERO

# #     @property
# #     def total_deviation(self):
# #         return self.items.aggregate(t=Sum("deviation_quantity"))["t"] or ZERO

# #     @property
# #     def total_billed(self):
# #         return self.items.aggregate(t=Sum("billed_quantity"))["t"] or ZERO

# #     @property
# #     def total_unbilled(self):
# #         return max(ZERO, self.total_received - self.total_billed)

# #     @property
# #     def total_amount(self):
# #         return (self.items.aggregate(t=Sum("amount"))["t"]
# #                 or Decimal("0.00"))

# #     @property
# #     def billing_status(self):
# #         received = self.total_received
# #         billed = self.total_billed
# #         if received <= ZERO or billed <= ZERO:
# #             return "UNBILLED"
# #         if billed >= received:
# #             return "FULLY_BILLED"
# #         return "PARTIALLY_BILLED"

# #     def clean(self):
# #         super().clean()
# #         errors = {}
# #         if self.status == "COMPLETED" and not self.posted_at:
# #             errors["posted_at"] = "A completed GRN must have a posting date."
# #         if self.status != "COMPLETED" and self.posted_at:
# #             errors["posted_at"] = "Only a completed GRN can have a posting date."
# #         if errors:
# #             raise ValidationError(errors)

# #     def delete(self, *args, **kwargs):
# #         if self.status == "COMPLETED":
# #             raise ValidationError("A completed GRN cannot be deleted.")
# #         return super().delete(*args, **kwargs)

# #     # ---------- SIMPLE WORKFLOW ----------

# #     def start_receiving(self, user=None):
# #         """Warehouse saves draft — status PENDING → RECEIVING."""
# #         if self.status not in {"PENDING", "RECEIVING"}:
# #             raise ValidationError("This GRN is not open for receiving.")
# #         if self.status != "RECEIVING":
# #             self.status = "RECEIVING"
# #             self.save(update_fields=["status", "updated_at"])

# #     def submit_and_post(self, user):
# #         """
# #         Warehouse submits — post stock immediately, status → COMPLETED.
# #         No HO approval needed.
# #         """
# #         if self.status not in {"PENDING", "RECEIVING"}:
# #             raise ValidationError("This GRN is not open for receiving.")

# #         self.submitted_at = timezone.now()
# #         self.submitted_by = user
# #         self.save(update_fields=[
# #             "submitted_at", "submitted_by", "updated_at",
# #         ])

# #         # Post to stock — sets status COMPLETED + creates StockMovement
# #         self.post()

# #     def post(self):
# #         if not self.pk:
# #             raise ValidationError("Save the GRN before posting.")
# #         with transaction.atomic():
# #             grn = (GoodsReceipt.objects.select_for_update()
# #                    .select_related("supplier").get(pk=self.pk))

# #             if grn.status not in {"PENDING", "RECEIVING", "COMPLETED"}:
# #                 raise ValidationError(
# #                     "Only pending or receiving GRNs can be posted."
# #                 )

# #             if grn.status == "COMPLETED":
# #                 raise ValidationError("This GRN is already completed.")

# #             items = list(grn.items.select_related("product").order_by("id"))
# #             if not items:
# #                 raise ValidationError(
# #                     "Add at least one material before posting."
# #                 )

# #             for item in items:
# #                 item.full_clean()
# #                 item.save(update_fields=["material_status", "amount"])
# #                 inward_quantity = (
# #                     item.accepted_quantity + item.deviation_quantity
# #                 )
# #                 if inward_quantity <= ZERO:
# #                     continue

# #                 stock, created = WarehouseStock.objects.get_or_create(
# #                     product=item.product, warehouse=grn.warehouse,
# #                     defaults={
# #                         "opening_stock": ZERO, "minimum_stock": ZERO,
# #                         "reorder_quantity": ZERO, "reserved_quantity": ZERO,
# #                         "qc_hold_quantity": ZERO,
# #                     },
# #                 )
# #                 stock = (WarehouseStock.objects.select_for_update()
# #                          .get(pk=stock.pk))

# #                 StockMovement.objects.create(
# #                     warehouse_stock=stock,
# #                     movement_type="PURCHASE_RECEIPT",
# #                     quantity=inward_quantity,
# #                     reference=grn.grn_number,
# #                     notes=(
# #                         f"Purchase GRN {grn.grn_number}; "
# #                         f"Supplier: {grn.supplier.name}; "
# #                         f"Product: {item.product.code}"
# #                     )[:250],
# #                 )

# #                 if item.deviation_quantity > ZERO:
# #                     stock.qc_hold_quantity += item.deviation_quantity
# #                     stock.save(update_fields=[
# #                         "qc_hold_quantity", "updated_at",
# #                     ])

# #             grn.status = "COMPLETED"
# #             grn.posted_at = timezone.now()
# #             grn.save(update_fields=["status", "posted_at", "updated_at"])

# #             self.status = grn.status
# #             self.posted_at = grn.posted_at


# # # ==========================================================
# # # GOODS RECEIPT ITEM
# # # ==========================================================

# # class GoodsReceiptItem(models.Model):
# #     MATERIAL_STATUS = [
# #         ("ACCEPTED", "Material Accepted"),
# #         ("REJECTED", "Material Rejected"),
# #         ("DEVIATION", "Material Under Deviation"),
# #         ("PARTIAL", "Partially Accepted / Rejected / Deviation"),
# #     ]

# #     QUALITY_STATUS = [
# #         ("PENDING", "Pending Inspection"),
# #         ("ACCEPTED", "Quality Accepted"),
# #         ("REJECTED", "Quality Rejected"),
# #         ("DEVIATION", "Quality Deviation"),
# #     ]

# #     BILLING_OPTION_CHOICES = [
# #         ("UNBILLED", "Unbilled"),
# #         ("BILL", "Bill"),
# #     ]

# #     receipt = models.ForeignKey(
# #         GoodsReceipt, on_delete=models.CASCADE, related_name="items",
# #     )
# #     product = models.ForeignKey(
# #         Product, on_delete=models.PROTECT,
# #         related_name="purchase_receipt_items",
# #     )
# #     batch_lot_number = models.CharField(max_length=100, blank=True)

# #     po_item = models.ForeignKey(
# #         "PurchaseOrderItem", on_delete=models.SET_NULL,
# #         null=True, blank=True, related_name="grn_items",
# #     )
# #     grade = models.CharField(
# #         max_length=100, blank=True,
# #         help_text="Grade as per PO / material specification",
# #     )

# #     rate = models.DecimalField(
# #         max_digits=12, decimal_places=2, default=Decimal("0.00"),
# #         validators=[MinValueValidator(Decimal("0.00"))],
# #         help_text="Purchase rate per unit",
# #     )
# #     amount = models.DecimalField(
# #         max_digits=16, decimal_places=2, default=Decimal("0.00"),
# #         validators=[MinValueValidator(Decimal("0.00"))],
# #         editable=False,
# #         help_text="rate × received_quantity (auto-calculated)",
# #     )

# #     received_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )
# #     accepted_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )
# #     rejected_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )
# #     deviation_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     billing_option = models.CharField(
# #         max_length=12, choices=BILLING_OPTION_CHOICES,
# #         default="UNBILLED", db_index=True,
# #     )
# #     billed_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #         help_text="Quantity billed by the supplier",
# #     )
# #     invoice_number = models.CharField(max_length=80, blank=True)
# #     invoice_date = models.DateField(null=True, blank=True)

# #     material_status = models.CharField(
# #         max_length=20, choices=MATERIAL_STATUS, default="PARTIAL",
# #     )
# #     quality_status = models.CharField(
# #         max_length=20, choices=QUALITY_STATUS, default="PENDING",
# #     )
# #     quality_remarks = models.CharField(max_length=250, blank=True)
# #     quality_updated_at = models.DateTimeField(null=True, blank=True)
# #     remarks = models.CharField(max_length=250, blank=True)

# #     class Meta:
# #         ordering = ["id"]
# #         constraints = [
# #             models.CheckConstraint(
# #                 condition=Q(received_quantity__gt=0),
# #                 name="grn_received_quantity_positive",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(accepted_quantity__gte=0),
# #                 name="grn_accepted_quantity_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(rejected_quantity__gte=0),
# #                 name="grn_rejected_quantity_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(deviation_quantity__gte=0),
# #                 name="grn_deviation_quantity_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(billed_quantity__gte=0),
# #                 name="grn_billed_quantity_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(rate__gte=0),
# #                 name="grn_rate_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(amount__gte=0),
# #                 name="grn_amount_nonnegative",
# #             ),
# #         ]

# #     def calculate_material_status(self):
# #         received = self.received_quantity or ZERO
# #         accepted = self.accepted_quantity or ZERO
# #         rejected = self.rejected_quantity or ZERO
# #         deviation = self.deviation_quantity or ZERO

# #         if received <= ZERO:
# #             return "PARTIAL"
# #         if accepted == received:
# #             return "ACCEPTED"
# #         if rejected == received:
# #             return "REJECTED"
# #         if deviation == received:
# #             return "DEVIATION"
# #         return "PARTIAL"

# #     def calculate_amount(self):
# #         rate = self.rate or Decimal("0.00")
# #         received = self.received_quantity or ZERO
# #         return (rate * received).quantize(Decimal("0.01"))

# #     @property
# #     def inward_quantity(self):
# #         return self.accepted_quantity + self.deviation_quantity

# #     @property
# #     def unbilled_quantity(self):
# #         return max(ZERO, self.received_quantity - self.billed_quantity)

# #     @property
# #     def billing_status(self):
# #         if self.billed_quantity <= ZERO:
# #             return "UNBILLED"
# #         if self.billed_quantity < self.received_quantity:
# #             return "PARTIALLY_BILLED"
# #         return "FULLY_BILLED"

# #     def clean(self):
# #         super().clean()
# #         errors = {}

# #         received = self.received_quantity
# #         accepted = self.accepted_quantity
# #         rejected = self.rejected_quantity
# #         deviation = self.deviation_quantity
# #         billed = self.billed_quantity
# #         rate = self.rate

# #         if any(value is None for value in
# #                (received, accepted, rejected, deviation, billed)):
# #             raise ValidationError("All GRN quantities must be entered.")

# #         if rate is not None and rate < Decimal("0.00"):
# #             errors["rate"] = "Rate cannot be negative."
# #         if received <= ZERO:
# #             errors["received_quantity"] = (
# #                 "Received quantity must be greater than zero."
# #             )
# #         if accepted < ZERO:
# #             errors["accepted_quantity"] = (
# #                 "Accepted quantity cannot be negative."
# #             )
# #         if rejected < ZERO:
# #             errors["rejected_quantity"] = (
# #                 "Rejected quantity cannot be negative."
# #             )
# #         if deviation < ZERO:
# #             errors["deviation_quantity"] = (
# #                 "Deviation quantity cannot be negative."
# #             )
# #         if billed < ZERO:
# #             errors["billed_quantity"] = (
# #                 "Billed quantity cannot be negative."
# #             )
# #         if accepted + rejected + deviation != received:
# #             errors["received_quantity"] = (
# #                 "Accepted + Rejected + Deviation must equal "
# #                 "Received Quantity."
# #             )
# #         if billed > received:
# #             errors["billed_quantity"] = (
# #                 "Billed quantity cannot exceed Received Quantity."
# #             )
# #         if self.billing_option not in dict(self.BILLING_OPTION_CHOICES):
# #             errors["billing_option"] = "Select a valid billing option."

# #         if errors:
# #             raise ValidationError(errors)

# #         self.material_status = self.calculate_material_status()
# #         self.amount = self.calculate_amount()

# #     def save(self, *args, **kwargs):
# #         update_fields = kwargs.get("update_fields")
# #         self.amount = self.calculate_amount()

# #         if self.receipt_id:
# #             receipt_status = (GoodsReceipt.objects
# #                               .filter(pk=self.receipt_id)
# #                               .values_list("status", flat=True)
# #                               .first())

# #             if receipt_status == "COMPLETED":
# #                 allowed_fields = {
# #                     "billing_option", "billed_quantity",
# #                     "invoice_number", "invoice_date",
# #                 }
# #                 if update_fields is None:
# #                     raise ValidationError(
# #                         "Completed GRN items cannot be edited directly. "
# #                         "Use the billing update operation."
# #                     )
# #                 requested = set(update_fields)
# #                 if not requested:
# #                     raise ValidationError("No billing fields provided.")
# #                 if not requested.issubset(allowed_fields):
# #                     raise ValidationError(
# #                         "Only billing details can be updated for a "
# #                         "completed GRN."
# #                     )
# #                 return super().save(*args, **kwargs)

# #         self.material_status = self.calculate_material_status()
# #         if update_fields is not None:
# #             kwargs["update_fields"] = (
# #                 set(update_fields) | {"material_status", "amount"}
# #             )
# #         return super().save(*args, **kwargs)

# #     def delete(self, *args, **kwargs):
# #         if self.receipt_id:
# #             receipt_status = (GoodsReceipt.objects
# #                               .filter(pk=self.receipt_id)
# #                               .values_list("status", flat=True)
# #                               .first())
# #             if receipt_status == "COMPLETED":
# #                 raise ValidationError(
# #                     "Items of a completed GRN cannot be deleted."
# #                 )
# #         return super().delete(*args, **kwargs)

# #     def __str__(self):
# #         return f"{self.product.code} - {self.received_quantity} KG"


# # # ==========================================================
# # # SUPPLIER INVOICE
# # # ==========================================================

# # class GoodsReceiptInvoice(models.Model):
# #     receipt = models.ForeignKey(
# #         GoodsReceipt, on_delete=models.CASCADE, related_name="invoices",
# #     )
# #     supplier = models.ForeignKey(
# #         Supplier, on_delete=models.PROTECT,
# #         related_name="receipt_invoices",
# #     )
# #     invoice_number = models.CharField(max_length=100)
# #     invoice_date = models.DateField()
# #     remarks = models.TextField(blank=True)
# #     created_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
# #         null=True, blank=True,
# #         related_name="created_purchase_invoices",
# #     )
# #     created_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["-invoice_date", "-id"]
# #         constraints = [
# #             models.UniqueConstraint(
# #                 fields=["supplier", "invoice_number"],
# #                 name="unique_supplier_purchase_invoice",
# #             ),
# #         ]

# #     def __str__(self):
# #         return f"{self.invoice_number} - {self.supplier.name}"


# # # ==========================================================
# # # SUPPLIER INVOICE ALLOCATION
# # # ==========================================================

# # class GoodsReceiptInvoiceAllocation(models.Model):
# #     invoice = models.ForeignKey(
# #         GoodsReceiptInvoice, on_delete=models.CASCADE,
# #         related_name="allocations",
# #     )
# #     grn_item = models.ForeignKey(
# #         GoodsReceiptItem, on_delete=models.PROTECT,
# #         related_name="invoice_allocations",
# #     )
# #     billed_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )
# #     remarks = models.CharField(max_length=250, blank=True)

# #     class Meta:
# #         ordering = ["id"]
# #         constraints = [
# #             models.UniqueConstraint(
# #                 fields=["invoice", "grn_item"],
# #                 name="unique_invoice_grn_material",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(billed_quantity__gt=0),
# #                 name="invoice_billed_quantity_positive",
# #             ),
# #         ]

# #     def __str__(self):
# #         return f"{self.invoice.invoice_number} - {self.grn_item}"


# # # ==========================================================
# # # DEPARTMENT STOCK
# # # ==========================================================

# # class DepartmentStock(models.Model):
# #     product = models.ForeignKey(
# #         Product, on_delete=models.PROTECT,
# #         related_name="department_stocks",
# #     )
# #     warehouse = models.CharField(
# #         max_length=150, choices=Product.WAREHOUSE_CHOICES,
# #     )
# #     department = models.ForeignKey(
# #         Department, on_delete=models.PROTECT, related_name="stocks",
# #     )
# #     received_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )
# #     qc_hold_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )
# #     rejected_quantity = models.DecimalField(
# #         max_digits=14, decimal_places=3, default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["warehouse", "department", "product__code"]
# #         constraints = [
# #             models.UniqueConstraint(
# #                 fields=["product", "warehouse", "department"],
# #                 name="unique_department_stock",
# #             ),
# #         ]

# #     def __str__(self):
# #         return (
# #             f"{self.product.code} | {self.warehouse} | "
# #             f"{self.department.code}"
# #         )

# #     @property
# #     def available_quantity(self):
# #         return (
# #             self.received_quantity
# #             - self.qc_hold_quantity
# #             - self.rejected_quantity
# #         )


















# from decimal import Decimal
# from uuid import uuid4

# from django.conf import settings
# from django.core.exceptions import ValidationError
# from django.core.validators import MinValueValidator
# from django.db import models, transaction
# from django.db.models import Q, Sum
# from django.utils import timezone

# from products.models import Product, WarehouseStock, StockMovement


# ZERO = Decimal("0.000")


# # ==========================================================
# # DEPARTMENT
# # ==========================================================

# class Department(models.Model):
#     code = models.CharField(max_length=20, unique=True)
#     name = models.CharField(max_length=120)
#     description = models.TextField(blank=True)
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["name"]

#     def __str__(self):
#         return f"{self.code} - {self.name}"


# # ==========================================================
# # SUPPLIER
# # ==========================================================

# class Supplier(models.Model):
#     supplier_code = models.CharField(max_length=40, unique=True)
#     name = models.CharField(max_length=180)
#     gstin = models.CharField(max_length=20, blank=True)
#     contact_person = models.CharField(max_length=120, blank=True)
#     phone = models.CharField(max_length=20, blank=True)
#     email = models.EmailField(blank=True)
#     address = models.TextField(blank=True)
#     city = models.CharField(max_length=100, blank=True)
#     state = models.CharField(max_length=100, blank=True)
#     pincode = models.CharField(max_length=12, blank=True)
#     payment_terms = models.CharField(max_length=150, blank=True)
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["name"]

#     def __str__(self):
#         return f"{self.supplier_code} - {self.name}"


# # ==========================================================
# # PURCHASE ORDER
# # ==========================================================

# class PurchaseOrder(models.Model):
#     STATUS_CHOICES = [
#         ("DRAFT", "Draft"),
#         ("OPEN", "Open / In Transit"),
#         ("PARTIAL", "Partially Received"),
#         ("COMPLETED", "Completed"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     po_number = models.CharField(max_length=50, unique=True)
#     po_date = models.DateField(default=timezone.localdate)
#     supplier = models.ForeignKey(
#         Supplier, on_delete=models.PROTECT, related_name="purchase_orders",
#     )
#     warehouse = models.CharField(
#         max_length=150, choices=Product.WAREHOUSE_CHOICES,
#     )
#     expected_delivery_date = models.DateField(null=True, blank=True)
#     remarks = models.TextField(blank=True)
#     status = models.CharField(
#         max_length=15, choices=STATUS_CHOICES, default="DRAFT",
#     )
#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
#         null=True, blank=True, related_name="purchase_orders_created",
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["-po_date", "-id"]

#     def __str__(self):
#         return self.po_number

#     @property
#     def total_quantity(self):
#         return self.items.aggregate(total=Sum("quantity"))["total"] or ZERO

#     @property
#     def total_received_quantity(self):
#         return (self.items.aggregate(total=Sum("received_quantity"))["total"]
#                 or ZERO)

#     @property
#     def total_pending_quantity(self):
#         return max(ZERO, self.total_quantity - self.total_received_quantity)

#     @property
#     def total_amount(self):
#         return (self.items.aggregate(total=Sum("amount"))["total"]
#                 or Decimal("0.00"))

#     @property
#     def is_fully_received(self):
#         return (self.total_quantity > ZERO
#                 and self.total_received_quantity >= self.total_quantity)

#     def refresh_status(self):
#         if self.status in {"CANCELLED", "COMPLETED"}:
#             return
#         if self.total_received_quantity <= ZERO:
#             self.status = "OPEN"
#         elif self.is_fully_received:
#             self.status = "COMPLETED"
#         else:
#             self.status = "PARTIAL"
#         self.save(update_fields=["status", "updated_at"])


# class PurchaseOrderItem(models.Model):
#     purchase_order = models.ForeignKey(
#         PurchaseOrder, on_delete=models.CASCADE, related_name="items",
#     )
#     product = models.ForeignKey(
#         Product, on_delete=models.PROTECT, related_name="purchase_order_items",
#     )
#     grade = models.CharField(
#         max_length=100, blank=True,
#         help_text="Material grade / specification",
#     )
#     quantity = models.DecimalField(
#         max_digits=12, decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )
#     uom = models.CharField(max_length=20, default="KG")
#     price = models.DecimalField(
#         max_digits=12, decimal_places=2, default=Decimal("0.00"),
#         validators=[MinValueValidator(Decimal("0.00"))],
#     )
#     amount = models.DecimalField(
#         max_digits=14, decimal_places=2, default=Decimal("0.00"),
#         editable=False,
#     )
#     received_quantity = models.DecimalField(
#         max_digits=12, decimal_places=3, default=ZERO, editable=False,
#     )
#     remarks = models.CharField(max_length=250, blank=True)

#     class Meta:
#         ordering = ["id"]

#     def __str__(self):
#         return f"{self.purchase_order.po_number} — {self.product.code}"

#     @property
#     def pending_quantity(self):
#         return max(ZERO, self.quantity - self.received_quantity)

#     @property
#     def is_fully_received(self):
#         return self.received_quantity >= self.quantity

#     def save(self, *args, **kwargs):
#         self.amount = (self.price or ZERO) * (self.quantity or ZERO)
#         super().save(*args, **kwargs)


# # ==========================================================
# # GOODS RECEIPT NOTE — PENDING → RECEIVING → COMPLETED
# # ==========================================================

# class GoodsReceipt(models.Model):
#     STATUS_CHOICES = [
#         ("PENDING", "Pending"),
#         ("RECEIVING", "Receiving"),
#         ("COMPLETED", "Completed"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     COLLECTION_CHOICES = [
#         ("SELF", "Self Collect"),
#         ("TRANSPORT", "Transport Service"),
#     ]

#     supplier = models.ForeignKey(
#         Supplier, on_delete=models.PROTECT, related_name="goods_receipts",
#     )
#     grn_number = models.CharField(max_length=40, unique=True)
#     grn_date = models.DateField(default=timezone.localdate)
#     po_number = models.CharField(max_length=50, blank=True)
#     po_date = models.DateField(null=True, blank=True)
#     warehouse = models.CharField(
#         max_length=150, choices=Product.WAREHOUSE_CHOICES,
#     )

#     invoice_received = models.BooleanField(default=False)
#     eway_bill_received = models.BooleanField(default=False)
#     gr_received = models.BooleanField(default=False)
#     coa_received = models.BooleanField(default=False)

#     remarks = models.TextField(blank=True)
#     received_by = models.CharField(max_length=120, blank=True)
#     designation = models.CharField(max_length=120, blank=True)
#     signature_name = models.CharField(max_length=120, blank=True)

#     status = models.CharField(
#         max_length=25, choices=STATUS_CHOICES, default="PENDING",
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     posted_at = models.DateTimeField(null=True, blank=True)

#     submitted_at = models.DateTimeField(null=True, blank=True)
#     submitted_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
#         null=True, blank=True, related_name="grns_submitted",
#     )

#     clarification_note = models.TextField(blank=True, default="")

#     purchase_order = models.ForeignKey(
#         "PurchaseOrder", on_delete=models.SET_NULL,
#         null=True, blank=True, related_name="goods_receipts",
#     )

#     collection_mode = models.CharField(
#         max_length=15, choices=COLLECTION_CHOICES, default="TRANSPORT",
#     )
#     vehicle_number = models.CharField(max_length=40, blank=True)
#     transporter_name = models.CharField(max_length=150, blank=True)
#     transporter_mobile = models.CharField(max_length=20, blank=True)
#     eway_bill_number = models.CharField(max_length=50, blank=True)
#     supplier_invoice_number = models.CharField(max_length=100, blank=True)

#     freight_cost = models.DecimalField(
#         max_digits=12, decimal_places=2, default=Decimal("0.00"),
#         validators=[MinValueValidator(Decimal("0.00"))],
#     )
#     labour_charge = models.DecimalField(
#         max_digits=12, decimal_places=2, default=Decimal("0.00"),
#         validators=[MinValueValidator(Decimal("0.00"))],
#     )

#     class Meta:
#         ordering = ["-grn_date", "-id"]

#     def __str__(self):
#         return self.grn_number

#     # ---------- TOTALS ----------

#     @property
#     def total_received(self):
#         return self.items.aggregate(t=Sum("received_quantity"))["t"] or ZERO

#     @property
#     def total_accepted(self):
#         return self.items.aggregate(t=Sum("accepted_quantity"))["t"] or ZERO

#     @property
#     def total_rejected(self):
#         return self.items.aggregate(t=Sum("rejected_quantity"))["t"] or ZERO

#     @property
#     def total_deviation(self):
#         return self.items.aggregate(t=Sum("deviation_quantity"))["t"] or ZERO

#     @property
#     def total_billed(self):
#         return self.items.aggregate(t=Sum("billed_quantity"))["t"] or ZERO

#     @property
#     def total_unbilled(self):
#         return max(ZERO, self.total_received - self.total_billed)

#     @property
#     def total_amount(self):
#         return (self.items.aggregate(t=Sum("amount"))["t"]
#                 or Decimal("0.00"))

#     @property
#     def billing_status(self):
#         received = self.total_received
#         billed = self.total_billed
#         if received <= ZERO or billed <= ZERO:
#             return "UNBILLED"
#         if billed >= received:
#             return "FULLY_BILLED"
#         return "PARTIALLY_BILLED"

#     # ---------- VALIDATION ----------

#     def clean(self):
#         super().clean()
#         errors = {}
#         if self.status == "COMPLETED" and not self.posted_at:
#             errors["posted_at"] = "A completed GRN must have a posting date."
#         if self.status != "COMPLETED" and self.posted_at:
#             errors["posted_at"] = "Only a completed GRN can have a posting date."
#         if errors:
#             raise ValidationError(errors)

#     def delete(self, *args, **kwargs):
#         if self.status == "COMPLETED":
#             raise ValidationError("A completed GRN cannot be deleted.")
#         return super().delete(*args, **kwargs)

#     # ---------- WORKFLOW ----------

#     def start_receiving(self, user=None):
#         """Warehouse saves draft — PENDING → RECEIVING."""
#         if self.status not in {"PENDING", "RECEIVING"}:
#             raise ValidationError("This GRN is not open for receiving.")
#         if self.status != "RECEIVING":
#             self.status = "RECEIVING"
#             self.save(update_fields=["status", "updated_at"])

#     def submit_and_post(self, user):
#         """
#         Warehouse submits — post stock immediately, status → COMPLETED.
#         No HO approval needed.
#         """
#         if self.status not in {"PENDING", "RECEIVING"}:
#             raise ValidationError("This GRN is not open for receiving.")

#         self.submitted_at = timezone.now()
#         self.submitted_by = user
#         self.save(update_fields=[
#             "submitted_at", "submitted_by", "updated_at",
#         ])

#         self.post()

#     def post(self):
#         """
#         Post stock movements; deviation goes to QC hold;
#         PO item received_quantity is updated; PO status refreshed.
#         """
#         if not self.pk:
#             raise ValidationError("Save the GRN before posting.")

#         with transaction.atomic():
#             grn = (GoodsReceipt.objects.select_for_update()
#                    .select_related("supplier").get(pk=self.pk))

#             if grn.status not in {"PENDING", "RECEIVING", "COMPLETED"}:
#                 raise ValidationError(
#                     "Only pending or receiving GRNs can be posted."
#                 )

#             if grn.status == "COMPLETED":
#                 raise ValidationError("This GRN is already completed.")

#             items = list(
#                 grn.items
#                 .select_related("product", "po_item")
#                 .order_by("id")
#             )
#             if not items:
#                 raise ValidationError(
#                     "Add at least one material before posting."
#                 )

#             affected_po_ids = set()

#             for item in items:
#                 item.full_clean()
#                 item.save(update_fields=["material_status", "amount"])

#                 inward_quantity = (
#                     item.accepted_quantity + item.deviation_quantity
#                 )

#                 # ---- warehouse stock + movement ----
#                 if inward_quantity > ZERO:
#                     stock, created = WarehouseStock.objects.get_or_create(
#                         product=item.product, warehouse=grn.warehouse,
#                         defaults={
#                             "opening_stock": ZERO, "minimum_stock": ZERO,
#                             "reorder_quantity": ZERO,
#                             "reserved_quantity": ZERO,
#                             "qc_hold_quantity": ZERO,
#                         },
#                     )
#                     stock = (WarehouseStock.objects.select_for_update()
#                              .get(pk=stock.pk))

#                     StockMovement.objects.create(
#                         warehouse_stock=stock,
#                         movement_type="PURCHASE_RECEIPT",
#                         quantity=inward_quantity,
#                         reference=grn.grn_number,
#                         notes=(
#                             f"Purchase GRN {grn.grn_number}; "
#                             f"Supplier: {grn.supplier.name}; "
#                             f"Product: {item.product.code}"
#                         )[:250],
#                     )

#                     if item.deviation_quantity > ZERO:
#                         stock.qc_hold_quantity += item.deviation_quantity
#                         stock.save(update_fields=[
#                             "qc_hold_quantity", "updated_at",
#                         ])

#                 # ---- PO item received_quantity ----
#                 if item.po_item_id:
#                     po_item = (
#                         PurchaseOrderItem.objects
#                         .select_for_update()
#                         .get(pk=item.po_item_id)
#                     )
#                     # Count what physically entered stock (accepted + deviation).
#                     po_item.received_quantity += inward_quantity
#                     po_item.save(update_fields=["received_quantity"])
#                     affected_po_ids.add(po_item.purchase_order_id)

#             # ---- refresh PO status for every affected PO ----
#             for po in PurchaseOrder.objects.filter(pk__in=affected_po_ids):
#                 po.refresh_status()

#             grn.status = "COMPLETED"
#             grn.posted_at = timezone.now()
#             grn.save(update_fields=["status", "posted_at", "updated_at"])

#             self.status = grn.status
#             self.posted_at = grn.posted_at


# # ==========================================================
# # GOODS RECEIPT ITEM
# # ==========================================================

# class GoodsReceiptItem(models.Model):
#     MATERIAL_STATUS = [
#         ("ACCEPTED", "Material Accepted"),
#         ("REJECTED", "Material Rejected"),
#         ("DEVIATION", "Material Under Deviation"),
#         ("PARTIAL", "Partially Accepted / Rejected / Deviation"),
#     ]

#     QUALITY_STATUS = [
#         ("PENDING", "Pending Inspection"),
#         ("ACCEPTED", "Quality Accepted"),
#         ("REJECTED", "Quality Rejected"),
#         ("DEVIATION", "Quality Deviation"),
#     ]

#     BILLING_OPTION_CHOICES = [
#         ("UNBILLED", "Unbilled"),
#         ("BILL", "Bill"),
#     ]

#     receipt = models.ForeignKey(
#         GoodsReceipt, on_delete=models.CASCADE, related_name="items",
#     )
#     product = models.ForeignKey(
#         Product, on_delete=models.PROTECT,
#         related_name="purchase_receipt_items",
#     )
#     batch_lot_number = models.CharField(max_length=100, blank=True)

#     po_item = models.ForeignKey(
#         "PurchaseOrderItem", on_delete=models.SET_NULL,
#         null=True, blank=True, related_name="grn_items",
#     )
#     grade = models.CharField(
#         max_length=100, blank=True,
#         help_text="Grade as per PO / material specification",
#     )

#     rate = models.DecimalField(
#         max_digits=12, decimal_places=2, default=Decimal("0.00"),
#         validators=[MinValueValidator(Decimal("0.00"))],
#         help_text="Purchase rate per unit",
#     )
#     amount = models.DecimalField(
#         max_digits=16, decimal_places=2, default=Decimal("0.00"),
#         validators=[MinValueValidator(Decimal("0.00"))],
#         editable=False,
#         help_text="rate × received_quantity (auto-calculated)",
#     )

#     received_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )
#     accepted_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     rejected_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     deviation_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )

#     billing_option = models.CharField(
#         max_length=12, choices=BILLING_OPTION_CHOICES,
#         default="UNBILLED", db_index=True,
#     )
#     billed_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#         help_text="Quantity billed by the supplier",
#     )
#     invoice_number = models.CharField(max_length=80, blank=True)
#     invoice_date = models.DateField(null=True, blank=True)

#     material_status = models.CharField(
#         max_length=20, choices=MATERIAL_STATUS, default="PARTIAL",
#     )
#     quality_status = models.CharField(
#         max_length=20, choices=QUALITY_STATUS, default="PENDING",
#     )
#     quality_remarks = models.CharField(max_length=250, blank=True)
#     quality_updated_at = models.DateTimeField(null=True, blank=True)
#     remarks = models.CharField(max_length=250, blank=True)

#     class Meta:
#         ordering = ["id"]
#         constraints = [
#             models.CheckConstraint(
#                 condition=Q(received_quantity__gt=0),
#                 name="grn_received_quantity_positive",
#             ),
#             models.CheckConstraint(
#                 condition=Q(accepted_quantity__gte=0),
#                 name="grn_accepted_quantity_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(rejected_quantity__gte=0),
#                 name="grn_rejected_quantity_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(deviation_quantity__gte=0),
#                 name="grn_deviation_quantity_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(billed_quantity__gte=0),
#                 name="grn_billed_quantity_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(rate__gte=0),
#                 name="grn_rate_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(amount__gte=0),
#                 name="grn_amount_nonnegative",
#             ),
#         ]

#     def calculate_material_status(self):
#         received = self.received_quantity or ZERO
#         accepted = self.accepted_quantity or ZERO
#         rejected = self.rejected_quantity or ZERO
#         deviation = self.deviation_quantity or ZERO

#         if received <= ZERO:
#             return "PARTIAL"
#         if accepted == received:
#             return "ACCEPTED"
#         if rejected == received:
#             return "REJECTED"
#         if deviation == received:
#             return "DEVIATION"
#         return "PARTIAL"

#     def calculate_amount(self):
#         rate = self.rate or Decimal("0.00")
#         received = self.received_quantity or ZERO
#         return (rate * received).quantize(Decimal("0.01"))

#     @property
#     def inward_quantity(self):
#         return self.accepted_quantity + self.deviation_quantity

#     @property
#     def unbilled_quantity(self):
#         return max(ZERO, self.received_quantity - self.billed_quantity)

#     @property
#     def billing_status(self):
#         if self.billed_quantity <= ZERO:
#             return "UNBILLED"
#         if self.billed_quantity < self.received_quantity:
#             return "PARTIALLY_BILLED"
#         return "FULLY_BILLED"

#     def clean(self):
#         super().clean()
#         errors = {}

#         received = self.received_quantity
#         accepted = self.accepted_quantity
#         rejected = self.rejected_quantity
#         deviation = self.deviation_quantity
#         billed = self.billed_quantity
#         rate = self.rate

#         if any(value is None for value in
#                (received, accepted, rejected, deviation, billed)):
#             raise ValidationError("All GRN quantities must be entered.")

#         if rate is not None and rate < Decimal("0.00"):
#             errors["rate"] = "Rate cannot be negative."
#         if received <= ZERO:
#             errors["received_quantity"] = (
#                 "Received quantity must be greater than zero."
#             )
#         if accepted < ZERO:
#             errors["accepted_quantity"] = (
#                 "Accepted quantity cannot be negative."
#             )
#         if rejected < ZERO:
#             errors["rejected_quantity"] = (
#                 "Rejected quantity cannot be negative."
#             )
#         if deviation < ZERO:
#             errors["deviation_quantity"] = (
#                 "Deviation quantity cannot be negative."
#             )
#         if billed < ZERO:
#             errors["billed_quantity"] = (
#                 "Billed quantity cannot be negative."
#             )
#         if accepted + rejected + deviation != received:
#             errors["received_quantity"] = (
#                 "Accepted + Rejected + Deviation must equal "
#                 "Received Quantity."
#             )
#         if billed > received:
#             errors["billed_quantity"] = (
#                 "Billed quantity cannot exceed Received Quantity."
#             )
#         if self.billing_option not in dict(self.BILLING_OPTION_CHOICES):
#             errors["billing_option"] = "Select a valid billing option."

#         if errors:
#             raise ValidationError(errors)

#         self.material_status = self.calculate_material_status()
#         self.amount = self.calculate_amount()

#     def save(self, *args, **kwargs):
#         update_fields = kwargs.get("update_fields")
#         self.amount = self.calculate_amount()

#         if self.receipt_id:
#             receipt_status = (GoodsReceipt.objects
#                               .filter(pk=self.receipt_id)
#                               .values_list("status", flat=True)
#                               .first())

#             if receipt_status == "COMPLETED":
#                 allowed_fields = {
#                     "billing_option", "billed_quantity",
#                     "invoice_number", "invoice_date",
#                 }
#                 if update_fields is None:
#                     raise ValidationError(
#                         "Completed GRN items cannot be edited directly. "
#                         "Use the billing update operation."
#                     )
#                 requested = set(update_fields)
#                 if not requested:
#                     raise ValidationError("No billing fields provided.")
#                 if not requested.issubset(allowed_fields):
#                     raise ValidationError(
#                         "Only billing details can be updated for a "
#                         "completed GRN."
#                     )
#                 return super().save(*args, **kwargs)

#         self.material_status = self.calculate_material_status()
#         if update_fields is not None:
#             kwargs["update_fields"] = (
#                 set(update_fields) | {"material_status", "amount"}
#             )
#         return super().save(*args, **kwargs)

#     def delete(self, *args, **kwargs):
#         if self.receipt_id:
#             receipt_status = (GoodsReceipt.objects
#                               .filter(pk=self.receipt_id)
#                               .values_list("status", flat=True)
#                               .first())
#             if receipt_status == "COMPLETED":
#                 raise ValidationError(
#                     "Items of a completed GRN cannot be deleted."
#                 )
#         return super().delete(*args, **kwargs)

#     def __str__(self):
#         return f"{self.product.code} - {self.received_quantity} KG"


# # ==========================================================
# # SUPPLIER INVOICE
# # ==========================================================

# class GoodsReceiptInvoice(models.Model):
#     receipt = models.ForeignKey(
#         GoodsReceipt, on_delete=models.CASCADE, related_name="invoices",
#     )
#     supplier = models.ForeignKey(
#         Supplier, on_delete=models.PROTECT,
#         related_name="receipt_invoices",
#     )
#     invoice_number = models.CharField(max_length=100)
#     invoice_date = models.DateField()
#     remarks = models.TextField(blank=True)
#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
#         null=True, blank=True,
#         related_name="created_purchase_invoices",
#     )
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-invoice_date", "-id"]
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["supplier", "invoice_number"],
#                 name="unique_supplier_purchase_invoice",
#             ),
#         ]

#     def __str__(self):
#         return f"{self.invoice_number} - {self.supplier.name}"


# # ==========================================================
# # SUPPLIER INVOICE ALLOCATION
# # ==========================================================

# class GoodsReceiptInvoiceAllocation(models.Model):
#     invoice = models.ForeignKey(
#         GoodsReceiptInvoice, on_delete=models.CASCADE,
#         related_name="allocations",
#     )
#     grn_item = models.ForeignKey(
#         GoodsReceiptItem, on_delete=models.PROTECT,
#         related_name="invoice_allocations",
#     )
#     billed_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )
#     remarks = models.CharField(max_length=250, blank=True)

#     class Meta:
#         ordering = ["id"]
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["invoice", "grn_item"],
#                 name="unique_invoice_grn_material",
#             ),
#             models.CheckConstraint(
#                 condition=Q(billed_quantity__gt=0),
#                 name="invoice_billed_quantity_positive",
#             ),
#         ]

#     def __str__(self):
#         return f"{self.invoice.invoice_number} - {self.grn_item}"


# # ==========================================================
# # DEPARTMENT STOCK
# # ==========================================================

# class DepartmentStock(models.Model):
#     product = models.ForeignKey(
#         Product, on_delete=models.PROTECT,
#         related_name="department_stocks",
#     )
#     warehouse = models.CharField(
#         max_length=150, choices=Product.WAREHOUSE_CHOICES,
#     )
#     department = models.ForeignKey(
#         Department, on_delete=models.PROTECT, related_name="stocks",
#     )
#     received_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     qc_hold_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     rejected_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["warehouse", "department", "product__code"]
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["product", "warehouse", "department"],
#                 name="unique_department_stock",
#             ),
#             models.CheckConstraint(
#                 condition=Q(received_quantity__gte=0),
#                 name="department_received_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(qc_hold_quantity__gte=0),
#                 name="department_qc_hold_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(rejected_quantity__gte=0),
#                 name="department_rejected_nonnegative",
#             ),
#         ]

#     @property
#     def available_quantity(self):
#         return max(
#             ZERO,
#             self.received_quantity
#             - self.qc_hold_quantity
#             - self.rejected_quantity,
#         )

#     def __str__(self):
#         return (
#             f"{self.product.code} - {self.department.code} "
#             f"({self.warehouse})"
#         )















from decimal import Decimal
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import Q, Sum
from django.utils import timezone

from products.models import Product, WarehouseStock, StockMovement


ZERO = Decimal("0.000")


# ==========================================================
# DEPARTMENT
# ==========================================================

class Department(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


# ==========================================================
# SUPPLIER
# ==========================================================

class Supplier(models.Model):
    supplier_code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=180)
    gstin = models.CharField(max_length=20, blank=True)
    contact_person = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=12, blank=True)
    payment_terms = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.supplier_code} - {self.name}"


# ==========================================================
# PURCHASE ORDER
# ==========================================================

class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("OPEN", "Open / In Transit"),
        ("PARTIAL", "Partially Received"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    po_number = models.CharField(max_length=50, unique=True)
    po_date = models.DateField(default=timezone.localdate)
    supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT, related_name="purchase_orders",
    )
    warehouse = models.CharField(
        max_length=150, choices=Product.WAREHOUSE_CHOICES,
    )
    expected_delivery_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default="DRAFT",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="purchase_orders_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-po_date", "-id"]

    def __str__(self):
        return self.po_number

    @property
    def total_quantity(self):
        return self.items.aggregate(total=Sum("quantity"))["total"] or ZERO

    @property
    def total_received_quantity(self):
        return (self.items.aggregate(total=Sum("received_quantity"))["total"]
                or ZERO)

    @property
    def total_pending_quantity(self):
        return max(ZERO, self.total_quantity - self.total_received_quantity)

    @property
    def total_amount(self):
        return (self.items.aggregate(total=Sum("amount"))["total"]
                or Decimal("0.00"))

    @property
    def is_fully_received(self):
        return (self.total_quantity > ZERO
                and self.total_received_quantity >= self.total_quantity)

    def refresh_status(self):
        if self.status in {"CANCELLED", "COMPLETED"}:
            return
        if self.total_received_quantity <= ZERO:
            self.status = "OPEN"
        elif self.is_fully_received:
            self.status = "COMPLETED"
        else:
            self.status = "PARTIAL"
        self.save(update_fields=["status", "updated_at"])


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.CASCADE, related_name="items",
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="purchase_order_items",
    )
    grade = models.CharField(
        max_length=100, blank=True,
        help_text="Material grade / specification",
    )
    quantity = models.DecimalField(
        max_digits=12, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    uom = models.CharField(max_length=20, default="KG")
    price = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    amount = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00"),
        editable=False,
    )
    received_quantity = models.DecimalField(
        max_digits=12, decimal_places=3, default=ZERO, editable=False,
    )
    remarks = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.purchase_order.po_number} — {self.product.code}"

    @property
    def pending_quantity(self):
        return max(ZERO, self.quantity - self.received_quantity)

    @property
    def is_fully_received(self):
        return self.received_quantity >= self.quantity

    def save(self, *args, **kwargs):
        self.amount = (self.price or ZERO) * (self.quantity or ZERO)
        super().save(*args, **kwargs)


# ==========================================================
# GOODS RECEIPT NOTE — PENDING → RECEIVING → COMPLETED
# ==========================================================

class GoodsReceipt(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("RECEIVING", "Receiving"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    COLLECTION_CHOICES = [
        ("SELF", "Self Collect"),
        ("TRANSPORT", "Transport Service"),
    ]

    supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT, related_name="goods_receipts",
    )
    grn_number = models.CharField(max_length=40, unique=True)
    grn_date = models.DateField(default=timezone.localdate)
    po_number = models.CharField(max_length=50, blank=True)
    po_date = models.DateField(null=True, blank=True)
    warehouse = models.CharField(
        max_length=150, choices=Product.WAREHOUSE_CHOICES,
    )

    invoice_received = models.BooleanField(default=False)
    eway_bill_received = models.BooleanField(default=False)
    gr_received = models.BooleanField(default=False)
    coa_received = models.BooleanField(default=False)

    remarks = models.TextField(blank=True)
    received_by = models.CharField(max_length=120, blank=True)
    designation = models.CharField(max_length=120, blank=True)
    signature_name = models.CharField(max_length=120, blank=True)

    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default="PENDING",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    posted_at = models.DateTimeField(null=True, blank=True)

    submitted_at = models.DateTimeField(null=True, blank=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="grns_submitted",
    )

    clarification_note = models.TextField(blank=True, default="")

    purchase_order = models.ForeignKey(
        "PurchaseOrder", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="goods_receipts",
    )

    collection_mode = models.CharField(
        max_length=15, choices=COLLECTION_CHOICES, default="TRANSPORT",
    )
    vehicle_number = models.CharField(max_length=40, blank=True)
    transporter_name = models.CharField(max_length=150, blank=True)
    transporter_mobile = models.CharField(max_length=20, blank=True)
    eway_bill_number = models.CharField(max_length=50, blank=True)
    supplier_invoice_number = models.CharField(max_length=100, blank=True)

    freight_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    labour_charge = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    class Meta:
        ordering = ["-grn_date", "-id"]

    def __str__(self):
        return self.grn_number

    # ---------- TOTALS ----------

    @property
    def total_received(self):
        return self.items.aggregate(t=Sum("received_quantity"))["t"] or ZERO

    @property
    def total_accepted(self):
        return self.items.aggregate(t=Sum("accepted_quantity"))["t"] or ZERO

    @property
    def total_rejected(self):
        return self.items.aggregate(t=Sum("rejected_quantity"))["t"] or ZERO

    @property
    def total_deviation(self):
        return self.items.aggregate(t=Sum("deviation_quantity"))["t"] or ZERO

    @property
    def total_billed(self):
        return self.items.aggregate(t=Sum("billed_quantity"))["t"] or ZERO

    @property
    def total_unbilled(self):
        return max(ZERO, self.total_received - self.total_billed)

    @property
    def total_amount(self):
        return (self.items.aggregate(t=Sum("amount"))["t"]
                or Decimal("0.00"))

    @property
    def billing_status(self):
        received = self.total_received
        billed = self.total_billed
        if received <= ZERO or billed <= ZERO:
            return "UNBILLED"
        if billed >= received:
            return "FULLY_BILLED"
        return "PARTIALLY_BILLED"

    # ---------- VALIDATION ----------

    def clean(self):
        super().clean()
        errors = {}
        if self.status == "COMPLETED" and not self.posted_at:
            errors["posted_at"] = "A completed GRN must have a posting date."
        if self.status != "COMPLETED" and self.posted_at:
            errors["posted_at"] = "Only a completed GRN can have a posting date."
        if errors:
            raise ValidationError(errors)

    def delete(self, *args, **kwargs):
        if self.status == "COMPLETED":
            raise ValidationError("A completed GRN cannot be deleted.")
        return super().delete(*args, **kwargs)

    # ---------- WORKFLOW ----------

    def start_receiving(self, user=None):
        """Warehouse saves draft — PENDING → RECEIVING."""
        if self.status not in {"PENDING", "RECEIVING"}:
            raise ValidationError("This GRN is not open for receiving.")
        if self.status != "RECEIVING":
            self.status = "RECEIVING"
            self.save(update_fields=["status", "updated_at"])

    def submit_and_post(self, user):
        """
        Warehouse submits — post stock immediately, status → COMPLETED.
        No HO approval needed.
        """
        if self.status not in {"PENDING", "RECEIVING"}:
            raise ValidationError("This GRN is not open for receiving.")

        self.submitted_at = timezone.now()
        self.submitted_by = user
        self.save(update_fields=[
            "submitted_at", "submitted_by", "updated_at",
        ])

        self.post()

    def post(self):
        """
        Post stock movements; deviation goes to QC hold;
        PO item received_quantity is updated; PO status refreshed.
        """
        if not self.pk:
            raise ValidationError("Save the GRN before posting.")

        with transaction.atomic():
            grn = (GoodsReceipt.objects.select_for_update()
                   .select_related("supplier").get(pk=self.pk))

            if grn.status not in {"PENDING", "RECEIVING", "COMPLETED"}:
                raise ValidationError(
                    "Only pending or receiving GRNs can be posted."
                )

            if grn.status == "COMPLETED":
                raise ValidationError("This GRN is already completed.")

            items = list(
                grn.items
                .select_related("product", "po_item")
                .order_by("id")
            )
            if not items:
                raise ValidationError(
                    "Add at least one material before posting."
                )

            affected_po_ids = set()

            for item in items:
                item.full_clean()
                item.save(update_fields=["material_status", "amount"])

                inward_quantity = (
                    item.accepted_quantity + item.deviation_quantity
                )

                # ---- warehouse stock + movement ----
                if inward_quantity > ZERO:
                    stock, created = WarehouseStock.objects.get_or_create(
                        product=item.product, warehouse=grn.warehouse,
                        defaults={
                            "opening_stock": ZERO, "minimum_stock": ZERO,
                            "reorder_quantity": ZERO,
                            "reserved_quantity": ZERO,
                            "qc_hold_quantity": ZERO,
                        },
                    )
                    stock = (WarehouseStock.objects.select_for_update()
                             .get(pk=stock.pk))

                    StockMovement.objects.create(
                        warehouse_stock=stock,
                        movement_type="PURCHASE_RECEIPT",
                        quantity=inward_quantity,
                        reference=grn.grn_number,
                        notes=(
                            f"Purchase GRN {grn.grn_number}; "
                            f"Supplier: {grn.supplier.name}; "
                            f"Product: {item.product.code}"
                        )[:250],
                    )

                    if item.deviation_quantity > ZERO:
                        stock.qc_hold_quantity += item.deviation_quantity
                        stock.save(update_fields=[
                            "qc_hold_quantity", "updated_at",
                        ])

                # ---- PO item received_quantity ----
                if item.po_item_id:
                    po_item = (
                        PurchaseOrderItem.objects
                        .select_for_update()
                        .get(pk=item.po_item_id)
                    )
                    # Count what physically entered stock (accepted + deviation).
                    po_item.received_quantity += inward_quantity
                    po_item.save(update_fields=["received_quantity"])
                    affected_po_ids.add(po_item.purchase_order_id)

            # ---- refresh PO status for every affected PO ----
            for po in PurchaseOrder.objects.filter(pk__in=affected_po_ids):
                po.refresh_status()

            grn.status = "COMPLETED"
            grn.posted_at = timezone.now()
            grn.save(update_fields=["status", "posted_at", "updated_at"])

            self.status = grn.status
            self.posted_at = grn.posted_at


# ==========================================================
# GOODS RECEIPT ITEM
# ==========================================================

class GoodsReceiptItem(models.Model):
    MATERIAL_STATUS = [
        ("ACCEPTED", "Material Accepted"),
        ("REJECTED", "Material Rejected"),
        ("DEVIATION", "Material Under Deviation"),
        ("PARTIAL", "Partially Accepted / Rejected / Deviation"),
    ]

    QUALITY_STATUS = [
        ("PENDING", "Pending Inspection"),
        ("ACCEPTED", "Quality Accepted"),
        ("REJECTED", "Quality Rejected"),
        ("DEVIATION", "Quality Deviation"),
    ]

    BILLING_OPTION_CHOICES = [
        ("UNBILLED", "Unbilled"),
        ("BILL", "Bill"),
    ]

    receipt = models.ForeignKey(
        GoodsReceipt, on_delete=models.CASCADE, related_name="items",
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT,
        related_name="purchase_receipt_items",
    )
    batch_lot_number = models.CharField(max_length=100, blank=True)

    po_item = models.ForeignKey(
        "PurchaseOrderItem", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="grn_items",
    )
    grade = models.CharField(
        max_length=100, blank=True,
        help_text="Grade as per PO / material specification",
    )

    rate = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Purchase rate per unit",
    )
    amount = models.DecimalField(
        max_digits=16, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        editable=False,
        help_text="rate × received_quantity (auto-calculated)",
    )

    received_quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    accepted_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    rejected_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    deviation_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )

    billing_option = models.CharField(
        max_length=12, choices=BILLING_OPTION_CHOICES,
        default="UNBILLED", db_index=True,
    )
    billed_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
        help_text="Quantity billed by the supplier",
    )
    invoice_number = models.CharField(max_length=80, blank=True)
    invoice_date = models.DateField(null=True, blank=True)

    material_status = models.CharField(
        max_length=20, choices=MATERIAL_STATUS, default="PARTIAL",
    )
    quality_status = models.CharField(
        max_length=20, choices=QUALITY_STATUS, default="PENDING",
    )
    quality_remarks = models.CharField(max_length=250, blank=True)
    quality_updated_at = models.DateTimeField(null=True, blank=True)
    remarks = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(received_quantity__gt=0),
                name="grn_received_quantity_positive",
            ),
            models.CheckConstraint(
                condition=Q(accepted_quantity__gte=0),
                name="grn_accepted_quantity_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(rejected_quantity__gte=0),
                name="grn_rejected_quantity_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(deviation_quantity__gte=0),
                name="grn_deviation_quantity_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(billed_quantity__gte=0),
                name="grn_billed_quantity_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(rate__gte=0),
                name="grn_rate_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(amount__gte=0),
                name="grn_amount_nonnegative",
            ),
        ]

    def calculate_material_status(self):
        received = self.received_quantity or ZERO
        accepted = self.accepted_quantity or ZERO
        rejected = self.rejected_quantity or ZERO
        deviation = self.deviation_quantity or ZERO

        if received <= ZERO:
            return "PARTIAL"
        if accepted == received:
            return "ACCEPTED"
        if rejected == received:
            return "REJECTED"
        if deviation == received:
            return "DEVIATION"
        return "PARTIAL"

    def calculate_amount(self):
        rate = self.rate or Decimal("0.00")
        received = self.received_quantity or ZERO
        return (rate * received).quantize(Decimal("0.01"))

    @property
    def inward_quantity(self):
        return self.accepted_quantity + self.deviation_quantity

    @property
    def unbilled_quantity(self):
        return max(ZERO, self.received_quantity - self.billed_quantity)

    @property
    def billing_status(self):
        if self.billed_quantity <= ZERO:
            return "UNBILLED"
        if self.billed_quantity < self.received_quantity:
            return "PARTIALLY_BILLED"
        return "FULLY_BILLED"

    def clean(self):
        super().clean()
        errors = {}

        received = self.received_quantity
        accepted = self.accepted_quantity
        rejected = self.rejected_quantity
        deviation = self.deviation_quantity
        billed = self.billed_quantity
        rate = self.rate

        if any(value is None for value in
               (received, accepted, rejected, deviation, billed)):
            raise ValidationError("All GRN quantities must be entered.")

        if rate is not None and rate < Decimal("0.00"):
            errors["rate"] = "Rate cannot be negative."
        if received <= ZERO:
            errors["received_quantity"] = (
                "Received quantity must be greater than zero."
            )
        if accepted < ZERO:
            errors["accepted_quantity"] = (
                "Accepted quantity cannot be negative."
            )
        if rejected < ZERO:
            errors["rejected_quantity"] = (
                "Rejected quantity cannot be negative."
            )
        if deviation < ZERO:
            errors["deviation_quantity"] = (
                "Deviation quantity cannot be negative."
            )
        if billed < ZERO:
            errors["billed_quantity"] = (
                "Billed quantity cannot be negative."
            )
        if accepted + rejected + deviation != received:
            errors["received_quantity"] = (
                "Accepted + Rejected + Deviation must equal "
                "Received Quantity."
            )
        if billed > received:
            errors["billed_quantity"] = (
                "Billed quantity cannot exceed Received Quantity."
            )
        if self.billing_option not in dict(self.BILLING_OPTION_CHOICES):
            errors["billing_option"] = "Select a valid billing option."

        if errors:
            raise ValidationError(errors)

        self.material_status = self.calculate_material_status()
        self.amount = self.calculate_amount()

    def save(self, *args, **kwargs):
        update_fields = kwargs.get("update_fields")
        self.amount = self.calculate_amount()

        if self.receipt_id:
            receipt_status = (GoodsReceipt.objects
                              .filter(pk=self.receipt_id)
                              .values_list("status", flat=True)
                              .first())

            if receipt_status == "COMPLETED":
                allowed_fields = {
                    "billing_option", "billed_quantity",
                    "invoice_number", "invoice_date",
                    "quality_status", "quality_remarks", "quality_updated_at",
                }
                if update_fields is None:
                    raise ValidationError(
                        "Completed GRN items cannot be edited directly. "
                        "Use the billing update operation."
                    )
                requested = set(update_fields)
                if not requested:
                    raise ValidationError("No billing fields provided.")
                if not requested.issubset(allowed_fields):
                    raise ValidationError(
                        "Only billing and quality details can be updated "
                        "for a completed GRN."
                    )
                return super().save(*args, **kwargs)

        self.material_status = self.calculate_material_status()
        if update_fields is not None:
            kwargs["update_fields"] = (
                set(update_fields) | {"material_status", "amount"}
            )
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.receipt_id:
            receipt_status = (GoodsReceipt.objects
                              .filter(pk=self.receipt_id)
                              .values_list("status", flat=True)
                              .first())
            if receipt_status == "COMPLETED":
                raise ValidationError(
                    "Items of a completed GRN cannot be deleted."
                )
        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.product.code} - {self.received_quantity} KG"


# ==========================================================
# SUPPLIER INVOICE
# ==========================================================

class GoodsReceiptInvoice(models.Model):
    receipt = models.ForeignKey(
        GoodsReceipt, on_delete=models.CASCADE, related_name="invoices",
    )
    supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT,
        related_name="receipt_invoices",
    )
    invoice_number = models.CharField(max_length=100)
    invoice_date = models.DateField()
    remarks = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="created_purchase_invoices",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-invoice_date", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["supplier", "invoice_number"],
                name="unique_supplier_purchase_invoice",
            ),
        ]

    def __str__(self):
        return f"{self.invoice_number} - {self.supplier.name}"


# ==========================================================
# SUPPLIER INVOICE ALLOCATION
# ==========================================================

class GoodsReceiptInvoiceAllocation(models.Model):
    invoice = models.ForeignKey(
        GoodsReceiptInvoice, on_delete=models.CASCADE,
        related_name="allocations",
    )
    grn_item = models.ForeignKey(
        GoodsReceiptItem, on_delete=models.PROTECT,
        related_name="invoice_allocations",
    )
    billed_quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    remarks = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["invoice", "grn_item"],
                name="unique_invoice_grn_material",
            ),
            models.CheckConstraint(
                condition=Q(billed_quantity__gt=0),
                name="invoice_billed_quantity_positive",
            ),
        ]

    def __str__(self):
        return f"{self.invoice.invoice_number} - {self.grn_item}"


# ==========================================================
# DEPARTMENT STOCK
# ==========================================================

class DepartmentStock(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT,
        related_name="department_stocks",
    )
    warehouse = models.CharField(
        max_length=150, choices=Product.WAREHOUSE_CHOICES,
    )
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="stocks",
    )
    received_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    qc_hold_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    rejected_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["warehouse", "department", "product__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "warehouse", "department"],
                name="unique_department_stock",
            ),
            models.CheckConstraint(
                condition=Q(received_quantity__gte=0),
                name="department_received_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(qc_hold_quantity__gte=0),
                name="department_qc_hold_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(rejected_quantity__gte=0),
                name="department_rejected_nonnegative",
            ),
        ]

    @property
    def available_quantity(self):
        return max(
            ZERO,
            self.received_quantity
            - self.qc_hold_quantity
            - self.rejected_quantity,
        )

    def __str__(self):
        return (
            f"{self.product.code} - {self.department.code} "
            f"({self.warehouse})"
        )