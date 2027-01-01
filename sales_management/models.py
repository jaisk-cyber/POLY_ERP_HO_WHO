



# # from decimal import Decimal

# # from django.conf import settings
# # from django.core.validators import MinValueValidator, MaxValueValidator
# # from django.db import models
# # from django.utils import timezone


# # ZERO = Decimal("0.000")
# # MONEY_ZERO = Decimal("0.00")


# # WAREHOUSE_CHOICES = [
# #     (
# #         "Bhiwandi Office & Warehouse (Maharashtra)",
# #         "Bhiwandi Office & Warehouse (Maharashtra)",
# #     ),
# #     ("Delhi Warehouse", "Delhi Warehouse"),
# #     (
# #         "Ahmedabad Warehouse (Gujarat)",
# #         "Ahmedabad Warehouse (Gujarat)",
# #     ),
# # ]


# # # ============================================================
# # # CUSTOMER
# # # ============================================================

# # class Customer(models.Model):

# #     STATUS_CHOICES = [
# #         ("ACTIVE", "Active"),
# #         ("INACTIVE", "Inactive"),
# #     ]

# #     customer_code = models.CharField(
# #         max_length=30,
# #         unique=True,
# #         blank=True,
# #     )
# #     company_name = models.CharField(max_length=200)
# #     contact_person = models.CharField(max_length=150, blank=True)
# #     mobile = models.CharField(max_length=20, blank=True)
# #     alternate_mobile = models.CharField(max_length=20, blank=True)
# #     email = models.EmailField(blank=True)

# #     gstin = models.CharField(max_length=15, blank=True)
# #     pan_number = models.CharField(max_length=10, blank=True)

# #     billing_address = models.TextField()
# #     billing_city = models.CharField(max_length=100, blank=True)
# #     billing_state = models.CharField(max_length=100, blank=True)
# #     billing_pincode = models.CharField(max_length=10, blank=True)

# #     shipping_address = models.TextField(blank=True)
# #     shipping_city = models.CharField(max_length=100, blank=True)
# #     shipping_state = models.CharField(max_length=100, blank=True)
# #     shipping_pincode = models.CharField(max_length=10, blank=True)

# #     payment_terms = models.CharField(
# #         max_length=100,
# #         blank=True,
# #         help_text="Example: Advance, 15 Days, 30 Days",
# #     )

# #     credit_limit = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=2,
# #         default=MONEY_ZERO,
# #         validators=[MinValueValidator(MONEY_ZERO)],
# #     )

# #     status = models.CharField(
# #         max_length=10,
# #         choices=STATUS_CHOICES,
# #         default="ACTIVE",
# #     )

# #     remarks = models.TextField(blank=True)

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["company_name"]

# #     def __str__(self):
# #         if self.customer_code:
# #             return f"{self.customer_code} - {self.company_name}"
# #         return self.company_name


# # # ============================================================
# # # SALES ORDER
# # # ============================================================

# # class SalesOrder(models.Model):

# #     STATUS_CHOICES = [
# #         ("DRAFT", "Draft"),
# #         ("PENDING", "Pending Approval"),
# #         ("APPROVED", "Approved"),
# #         ("PARTIAL", "Partially Delivered"),
# #         ("DELIVERED", "Delivered"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     TAX_TYPE_CHOICES = [
# #         ("INTRA", "Intra-state (CGST + SGST)"),
# #         ("INTER", "Inter-state (IGST)"),
# #     ]

# #     order_number = models.CharField(
# #         max_length=40,
# #         unique=True,
# #         blank=True,
# #     )

# #     order_date = models.DateField(default=timezone.localdate)

# #     customer = models.ForeignKey(
# #         Customer,
# #         on_delete=models.PROTECT,
# #         related_name="sales_orders",
# #     )

# #     warehouse = models.CharField(
# #         max_length=100,
# #         choices=WAREHOUSE_CHOICES,
# #     )

# #     customer_reference = models.CharField(max_length=100, blank=True)

# #     expected_delivery_date = models.DateField(
# #         null=True,
# #         blank=True,
# #     )

# #     tax_type = models.CharField(
# #         max_length=10,
# #         choices=TAX_TYPE_CHOICES,
# #         default="INTRA",
# #     )

# #     status = models.CharField(
# #         max_length=12,
# #         choices=STATUS_CHOICES,
# #         default="DRAFT",
# #     )

# #     remarks = models.TextField(blank=True)
# #     internal_notes = models.TextField(blank=True)

# #     created_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="created_sales_orders",
# #     )

# #     approved_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="approved_sales_orders",
# #     )

# #     approved_at = models.DateTimeField(null=True, blank=True)

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["-order_date", "-id"]

# #     def __str__(self):
# #         return self.order_number or f"Sales Order #{self.pk}"

# #     @property
# #     def subtotal(self):
# #         return sum(
# #             (item.line_subtotal for item in self.items.all()),
# #             MONEY_ZERO,
# #         )

# #     @property
# #     def total_tax(self):
# #         return sum(
# #             (item.tax_amount for item in self.items.all()),
# #             MONEY_ZERO,
# #         )

# #     @property
# #     def grand_total(self):
# #         return self.subtotal + self.total_tax

# #     @property
# #     def total_quantity(self):
# #         return sum(
# #             (item.quantity for item in self.items.all()),
# #             ZERO,
# #         )

# #     @property
# #     def delivered_quantity(self):
# #         return sum(
# #             (item.delivered_quantity for item in self.items.all()),
# #             ZERO,
# #         )

# #     @property
# #     def pending_quantity(self):
# #         return max(
# #             self.total_quantity - self.delivered_quantity,
# #             ZERO,
# #         )


# # # ============================================================
# # # SALES ORDER ITEM
# # # ============================================================

# # class SalesOrderItem(models.Model):

# #     sales_order = models.ForeignKey(
# #         SalesOrder,
# #         on_delete=models.CASCADE,
# #         related_name="items",
# #     )

# #     product = models.ForeignKey(
# #         "products.Product",
# #         on_delete=models.PROTECT,
# #         related_name="sales_order_items",
# #     )

# #     description = models.CharField(max_length=250, blank=True)

# #     quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )

# #     uom = models.CharField(max_length=20, default="KG")

# #     rate = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=2,
# #         validators=[MinValueValidator(MONEY_ZERO)],
# #     )

# #     discount_percent = models.DecimalField(
# #         max_digits=6,
# #         decimal_places=2,
# #         default=MONEY_ZERO,
# #         validators=[
# #             MinValueValidator(MONEY_ZERO),
# #             MaxValueValidator(Decimal("100.00")),
# #         ],
# #     )

# #     gst_percent = models.DecimalField(
# #         max_digits=5,
# #         decimal_places=2,
# #         default=Decimal("18.00"),
# #         validators=[
# #             MinValueValidator(MONEY_ZERO),
# #             MaxValueValidator(Decimal("100.00")),
# #         ],
# #     )

# #     created_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["id"]

# #     def __str__(self):
# #         return f"{self.product} - {self.quantity} {self.uom}"

# #     @property
# #     def line_subtotal(self):
# #         gross = self.quantity * self.rate
# #         discount = gross * self.discount_percent / Decimal("100")
# #         return (gross - discount).quantize(Decimal("0.01"))

# #     @property
# #     def tax_amount(self):
# #         return (
# #             self.line_subtotal * self.gst_percent / Decimal("100")
# #         ).quantize(Decimal("0.01"))

# #     @property
# #     def line_total(self):
# #         return self.line_subtotal + self.tax_amount

# #     @property
# #     def delivered_quantity(self):
# #         return sum(
# #             (
# #                 item.quantity
# #                 for item in self.delivery_items.filter(
# #                     delivery_challan__status="DISPATCHED"
# #                 )
# #             ),
# #             ZERO,
# #         )

# #     @property
# #     def pending_quantity(self):
# #         return max(self.quantity - self.delivered_quantity, ZERO)


# # # ============================================================
# # # STOCK RESERVATION
# # # ============================================================

# # class StockReservation(models.Model):

# #     STATUS_CHOICES = [
# #         ("ACTIVE", "Active"),
# #         ("PARTIAL", "Partially Used"),
# #         ("RELEASED", "Released"),
# #         ("CONSUMED", "Consumed"),
# #     ]

# #     sales_order_item = models.ForeignKey(
# #         SalesOrderItem,
# #         on_delete=models.CASCADE,
# #         related_name="reservations",
# #     )

# #     warehouse_stock = models.ForeignKey(
# #         "products.WarehouseStock",
# #         on_delete=models.PROTECT,
# #         related_name="sales_reservations",
# #     )

# #     reserved_quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )

# #     dispatched_quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     status = models.CharField(
# #         max_length=10,
# #         choices=STATUS_CHOICES,
# #         default="ACTIVE",
# #     )

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["id"]

# #     def __str__(self):
# #         return (
# #             f"{self.sales_order_item.sales_order.order_number} "
# #             f"- {self.reserved_quantity}"
# #         )

# #     @property
# #     def remaining_quantity(self):
# #         return max(
# #             self.reserved_quantity - self.dispatched_quantity,
# #             ZERO,
# #         )


# # # ============================================================
# # # DELIVERY CHALLAN
# # # ============================================================

# # class DeliveryChallan(models.Model):

# #     STATUS_CHOICES = [
# #         ("DRAFT", "Draft"),
# #         ("DISPATCHED", "Dispatched"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     challan_number = models.CharField(
# #         max_length=40,
# #         unique=True,
# #         blank=True,
# #     )

# #     challan_date = models.DateField(default=timezone.localdate)

# #     sales_order = models.ForeignKey(
# #         SalesOrder,
# #         on_delete=models.PROTECT,
# #         related_name="delivery_challans",
# #     )

# #     customer = models.ForeignKey(
# #         Customer,
# #         on_delete=models.PROTECT,
# #         related_name="delivery_challans",
# #     )

# #     warehouse = models.CharField(max_length=100)

# #     vehicle_number = models.CharField(max_length=30, blank=True)

# #     transporter_name = models.CharField(max_length=150, blank=True)

# #     transport_document_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #     )

# #     dispatch_remarks = models.TextField(blank=True)

# #     status = models.CharField(
# #         max_length=12,
# #         choices=STATUS_CHOICES,
# #         default="DRAFT",
# #     )

# #     created_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="created_delivery_challans",
# #     )

# #     dispatched_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="dispatched_delivery_challans",
# #     )

# #     dispatched_at = models.DateTimeField(null=True, blank=True)

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["-challan_date", "-id"]

# #     def __str__(self):
# #         return self.challan_number or f"Delivery Challan #{self.pk}"

# #     @property
# #     def total_quantity(self):
# #         return sum(
# #             (item.quantity for item in self.items.all()),
# #             ZERO,
# #         )


# # # ============================================================
# # # DELIVERY CHALLAN ITEM
# # # ============================================================

# # class DeliveryChallanItem(models.Model):

# #     delivery_challan = models.ForeignKey(
# #         DeliveryChallan,
# #         on_delete=models.CASCADE,
# #         related_name="items",
# #     )

# #     sales_order_item = models.ForeignKey(
# #         SalesOrderItem,
# #         on_delete=models.PROTECT,
# #         related_name="delivery_items",
# #     )

# #     product = models.ForeignKey(
# #         "products.Product",
# #         on_delete=models.PROTECT,
# #         related_name="delivery_challan_items",
# #     )

# #     quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )

# #     uom = models.CharField(max_length=20, default="KG")

# #     batch_lot_number = models.CharField(max_length=100, blank=True)

# #     remarks = models.CharField(max_length=250, blank=True)

# #     class Meta:
# #         ordering = ["id"]

# #     def __str__(self):
# #         return f"{self.product} - {self.quantity} {self.uom}"


# # # ============================================================
# # # SALES INVOICE
# # # ============================================================

# # class SalesInvoice(models.Model):

# #     STATUS_CHOICES = [
# #         ("DRAFT", "Draft"),
# #         ("ISSUED", "Issued"),
# #         ("PARTIAL", "Partially Paid"),
# #         ("PAID", "Paid"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     invoice_number = models.CharField(
# #         max_length=40,
# #         unique=True,
# #         blank=True,
# #     )

# #     invoice_date = models.DateField(default=timezone.localdate)

# #     due_date = models.DateField(null=True, blank=True)

# #     sales_order = models.ForeignKey(
# #         SalesOrder,
# #         on_delete=models.PROTECT,
# #         related_name="invoices",
# #     )

# #     delivery_challan = models.ForeignKey(
# #         DeliveryChallan,
# #         on_delete=models.PROTECT,
# #         null=True,
# #         blank=True,
# #         related_name="invoices",
# #     )

# #     customer = models.ForeignKey(
# #         Customer,
# #         on_delete=models.PROTECT,
# #         related_name="sales_invoices",
# #     )

# #     status = models.CharField(
# #         max_length=12,
# #         choices=STATUS_CHOICES,
# #         default="DRAFT",
# #     )

# #     amount_received = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=2,
# #         default=MONEY_ZERO,
# #         validators=[MinValueValidator(MONEY_ZERO)],
# #     )

# #     payment_remarks = models.TextField(blank=True)
# #     remarks = models.TextField(blank=True)

# #     created_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="created_sales_invoices",
# #     )

# #     issued_at = models.DateTimeField(null=True, blank=True)

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["-invoice_date", "-id"]

# #     def __str__(self):
# #         return self.invoice_number or f"Sales Invoice #{self.pk}"

# #     @property
# #     def subtotal(self):
# #         return sum(
# #             (item.line_subtotal for item in self.items.all()),
# #             MONEY_ZERO,
# #         )

# #     @property
# #     def total_tax(self):
# #         return sum(
# #             (item.tax_amount for item in self.items.all()),
# #             MONEY_ZERO,
# #         )

# #     @property
# #     def grand_total(self):
# #         return self.subtotal + self.total_tax

# #     @property
# #     def balance_amount(self):
# #         return max(
# #             self.grand_total - self.amount_received,
# #             MONEY_ZERO,
# #         )

# #     def update_payment_status(self):
# #         if self.status in ("CANCELLED", "DRAFT"):
# #             return

# #         if self.amount_received >= self.grand_total:
# #             self.status = "PAID"
# #         elif self.amount_received > MONEY_ZERO:
# #             self.status = "PARTIAL"
# #         else:
# #             self.status = "ISSUED"

# #         self.save(update_fields=["status", "updated_at"])


# # # ============================================================
# # # SALES INVOICE ITEM
# # # ============================================================

# # class SalesInvoiceItem(models.Model):

# #     sales_invoice = models.ForeignKey(
# #         SalesInvoice,
# #         on_delete=models.CASCADE,
# #         related_name="items",
# #     )

# #     sales_order_item = models.ForeignKey(
# #         SalesOrderItem,
# #         on_delete=models.PROTECT,
# #         related_name="invoice_items",
# #     )

# #     product = models.ForeignKey(
# #         "products.Product",
# #         on_delete=models.PROTECT,
# #         related_name="sales_invoice_items",
# #     )

# #     description = models.CharField(max_length=250, blank=True)

# #     quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )

# #     uom = models.CharField(max_length=20, default="KG")

# #     rate = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=2,
# #         validators=[MinValueValidator(MONEY_ZERO)],
# #     )

# #     discount_percent = models.DecimalField(
# #         max_digits=6,
# #         decimal_places=2,
# #         default=MONEY_ZERO,
# #         validators=[
# #             MinValueValidator(MONEY_ZERO),
# #             MaxValueValidator(Decimal("100.00")),
# #         ],
# #     )

# #     gst_percent = models.DecimalField(
# #         max_digits=5,
# #         decimal_places=2,
# #         default=Decimal("18.00"),
# #         validators=[
# #             MinValueValidator(MONEY_ZERO),
# #             MaxValueValidator(Decimal("100.00")),
# #         ],
# #     )

# #     class Meta:
# #         ordering = ["id"]

# #     def __str__(self):
# #         return f"{self.product} - {self.quantity} {self.uom}"

# #     @property
# #     def line_subtotal(self):
# #         gross = self.quantity * self.rate
# #         discount = gross * self.discount_percent / Decimal("100")
# #         return (gross - discount).quantize(Decimal("0.01"))

# #     @property
# #     def tax_amount(self):
# #         return (
# #             self.line_subtotal * self.gst_percent / Decimal("100")
# #         ).quantize(Decimal("0.01"))

# #     @property
# #     def line_total(self):
# #         return self.line_subtotal + self.tax_amount


# # # ============================================================
# # # DELIVERY ORDER
# # # HEAD OFFICE CREATES AND ASSIGNS TO WAREHOUSE
# # # WAREHOUSE UPDATES DISPATCH DETAILS AND DISPATCHES
# # # ============================================================

# # class DeliveryOrder(models.Model):

# #     STATUS_CHOICES = [
# #         ("ASSIGNED", "Assigned to Warehouse"),
# #         ("DISPATCHED", "Dispatched"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     TAX_TYPE_CHOICES = [
# #         ("INTRA", "Intra-state (CGST + SGST)"),
# #         ("INTER", "Inter-state (IGST)"),
# #     ]

# #     BILLING_OPTION_CHOICES = [
# #         ("UNBILLED", "Unbilled"),
# #         ("BILL", "Bill"),
# #     ]

# #     # HEAD OFFICE DETAILS

# #     do_number = models.CharField(
# #         max_length=40,
# #         unique=True,
# #         blank=True,
# #     )

# #     do_date = models.DateField(default=timezone.localdate)

# #     customer = models.ForeignKey(
# #         Customer,
# #         on_delete=models.PROTECT,
# #         related_name="delivery_orders",
# #     )

# #     warehouse = models.CharField(
# #         max_length=120,
# #         choices=WAREHOUSE_CHOICES,
# #     )

# #     customer_reference = models.CharField(max_length=100, blank=True)

# #     expected_delivery_date = models.DateField(
# #         null=True,
# #         blank=True,
# #     )

# #     tax_type = models.CharField(
# #         max_length=10,
# #         choices=TAX_TYPE_CHOICES,
# #         default="INTRA",
# #     )

# #     remarks = models.TextField(blank=True)
# #     internal_notes = models.TextField(blank=True)

# #     status = models.CharField(
# #         max_length=12,
# #         choices=STATUS_CHOICES,
# #         default="ASSIGNED",
# #     )

# #     created_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="created_delivery_orders",
# #     )

# #     updated_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="updated_delivery_orders",
# #     )

# #     # HEAD OFFICE BILLING DETAILS

# #     billing_option = models.CharField(
# #         max_length=10,
# #         choices=BILLING_OPTION_CHOICES,
# #         default="UNBILLED",
# #     )

# #     billing_invoice_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #     )

# #     billing_invoice_date = models.DateField(
# #         null=True,
# #         blank=True,
# #     )

# #     billing_updated_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="updated_delivery_order_billing",
# #     )

# #     billing_updated_at = models.DateTimeField(
# #         null=True,
# #         blank=True,
# #     )

# #     # WAREHOUSE DISPATCH DETAILS

# #     batch_lot_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #     )

# #     vehicle_number = models.CharField(
# #         max_length=30,
# #         blank=True,
# #     )

# #     transporter_name = models.CharField(
# #         max_length=150,
# #         blank=True,
# #     )

# #     transporter_mobile = models.CharField(
# #         max_length=20,
# #         blank=True,
# #     )

# #     gr_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #     )

# #     challan_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #     )

# #     freight_charges = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=2,
# #         default=MONEY_ZERO,
# #         validators=[MinValueValidator(MONEY_ZERO)],
# #     )

# #     # Kept separate from the Head Office billing invoice number.
# #     invoice_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #         help_text="Warehouse dispatch invoice reference.",
# #     )

# #     eway_bill_number = models.CharField(
# #         max_length=100,
# #         blank=True,
# #     )

# #     dispatch_remarks = models.TextField(blank=True)

# #     dispatch_details_updated_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="updated_delivery_order_dispatch_details",
# #     )

# #     dispatch_details_updated_at = models.DateTimeField(
# #         null=True,
# #         blank=True,
# #     )

# #     dispatched_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="dispatched_delivery_orders",
# #     )

# #     dispatched_at = models.DateTimeField(null=True, blank=True)

# #     # DOCUMENT RECEIVED CHECKLIST

# #     document_invoice_received = models.BooleanField(default=False)
# #     document_eway_bill_received = models.BooleanField(default=False)
# #     document_freight_receipt_received = models.BooleanField(default=False)
# #     document_delivery_challan_received = models.BooleanField(default=False)
# #     document_gr_lr_received = models.BooleanField(default=False)
# #     document_other_received = models.BooleanField(default=False)

# #     document_checklist_updated_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="updated_delivery_order_document_checklists",
# #     )

# #     document_checklist_updated_at = models.DateTimeField(
# #         null=True,
# #         blank=True,
# #     )

# #     # GENERAL AUDIT

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["-do_date", "-id"]

# #     def __str__(self):
# #         return self.do_number or f"Delivery Order #{self.pk}"

# #     @property
# #     def total_quantity(self):
# #         return sum(
# #             (item.quantity for item in self.items.all()),
# #             ZERO,
# #         )

# #     @property
# #     def subtotal(self):
# #         return sum(
# #             (item.line_subtotal for item in self.items.all()),
# #             MONEY_ZERO,
# #         )

# #     @property
# #     def total_tax(self):
# #         return sum(
# #             (item.tax_amount for item in self.items.all()),
# #             MONEY_ZERO,
# #         )

# #     @property
# #     def grand_total(self):
# #         return self.subtotal + self.total_tax

# #     @property
# #     def is_billed(self):
# #         return self.billing_option == "BILL"

# #     @property
# #     def billing_status(self):
# #         return dict(self.BILLING_OPTION_CHOICES).get(
# #             self.billing_option,
# #             self.billing_option,
# #         )

# #     @property
# #     def is_dispatched(self):
# #         return self.status == "DISPATCHED"

# #     @property
# #     def documents_received_count(self):
# #         return sum([
# #             self.document_invoice_received,
# #             self.document_eway_bill_received,
# #             self.document_freight_receipt_received,
# #             self.document_delivery_challan_received,
# #             self.document_gr_lr_received,
# #             self.document_other_received,
# #         ])

# #     @property
# #     def documents_total_count(self):
# #         return 6


# # # ============================================================
# # # DELIVERY ORDER ITEM
# # # ============================================================

# # class DeliveryOrderItem(models.Model):

# #     delivery_order = models.ForeignKey(
# #         DeliveryOrder,
# #         on_delete=models.CASCADE,
# #         related_name="items",
# #     )

# #     product = models.ForeignKey(
# #         "products.Product",
# #         on_delete=models.PROTECT,
# #         related_name="delivery_order_items",
# #     )

# #     description = models.CharField(max_length=250, blank=True)

# #     quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )

# #     uom = models.CharField(max_length=20, default="KG")

# #     rate = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=2,
# #         validators=[MinValueValidator(MONEY_ZERO)],
# #     )

# #     discount_percent = models.DecimalField(
# #         max_digits=6,
# #         decimal_places=2,
# #         default=MONEY_ZERO,
# #         validators=[
# #             MinValueValidator(MONEY_ZERO),
# #             MaxValueValidator(Decimal("100.00")),
# #         ],
# #     )

# #     gst_percent = models.DecimalField(
# #         max_digits=5,
# #         decimal_places=2,
# #         default=Decimal("18.00"),
# #         validators=[
# #             MinValueValidator(MONEY_ZERO),
# #             MaxValueValidator(Decimal("100.00")),
# #         ],
# #     )

# #     batch_lot_number = models.CharField(max_length=100, blank=True)
# #     remarks = models.CharField(max_length=250, blank=True)

# #     class Meta:
# #         ordering = ["id"]

# #     def __str__(self):
# #         return f"{self.product} - {self.quantity} {self.uom}"

# #     @property
# #     def line_subtotal(self):
# #         gross = self.quantity * self.rate
# #         discount = gross * self.discount_percent / Decimal("100")
# #         return (gross - discount).quantize(Decimal("0.01"))

# #     @property
# #     def tax_amount(self):
# #         return (
# #             self.line_subtotal * self.gst_percent / Decimal("100")
# #         ).quantize(Decimal("0.01"))

# #     @property
# #     def line_total(self):
# #         return self.line_subtotal + self.tax_amount


# # # ============================================================
# # # DELIVERY ORDER DOCUMENT UPLOADS
# # # ============================================================

# # def delivery_order_document_upload_path(instance, filename):
# #     return (
# #         f"delivery_orders/{instance.delivery_order.do_number or 'new'}"
# #         f"/{filename}"
# #     )


# # class DeliveryOrderDocument(models.Model):

# #     DOCUMENT_TYPE_CHOICES = [
# #         ("INVOICE", "Invoice"),
# #         ("EWAY_BILL", "E-way Bill"),
# #         ("FREIGHT_RECEIPT", "Freight Receipt"),
# #         ("DELIVERY_CHALLAN", "Delivery Challan"),
# #         ("GR_LR_COPY", "GR/LR Copy"),
# #         ("OTHER", "Other Document"),
# #     ]

# #     delivery_order = models.ForeignKey(
# #         DeliveryOrder,
# #         on_delete=models.CASCADE,
# #         related_name="documents",
# #     )

# #     document_type = models.CharField(
# #         max_length=30,
# #         choices=DOCUMENT_TYPE_CHOICES,
# #     )

# #     title = models.CharField(max_length=200, blank=True)

# #     file = models.FileField(
# #         upload_to=delivery_order_document_upload_path,
# #     )

# #     remarks = models.CharField(max_length=250, blank=True)

# #     uploaded_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="uploaded_delivery_order_documents",
# #     )

# #     uploaded_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["-uploaded_at", "-id"]

# #     def __str__(self):
# #         return (
# #             f"{self.get_document_type_display()} - "
# #             f"{self.delivery_order}"
# #         )


# # # ============================================================
# # # DELIVERY ORDER ACTIVITY / AUDIT HISTORY
# # # ============================================================

# # class DeliveryOrderActivity(models.Model):

# #     ACTION_CHOICES = [
# #         ("CREATED", "Created"),
# #         ("UPDATED", "Updated"),
# #         ("BILLING_UPDATED", "Billing Updated"),
# #         ("DISPATCH_DETAILS_UPDATED", "Dispatch Details Updated"),
# #         ("DOCUMENTS_UPDATED", "Document Checklist Updated"),
# #         ("DOCUMENT_UPLOADED", "Document Uploaded"),
# #         ("DISPATCHED", "Dispatched"),
# #         ("CANCELLED", "Cancelled"),
# #     ]

# #     delivery_order = models.ForeignKey(
# #         DeliveryOrder,
# #         on_delete=models.CASCADE,
# #         related_name="activities",
# #     )

# #     action = models.CharField(
# #         max_length=40,
# #         choices=ACTION_CHOICES,
# #     )

# #     description = models.TextField(blank=True)

# #     performed_by = models.ForeignKey(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.SET_NULL,
# #         null=True,
# #         blank=True,
# #         related_name="delivery_order_activities",
# #     )

# #     performed_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["-performed_at", "-id"]
# #         verbose_name = "Delivery Order Activity"
# #         verbose_name_plural = "Delivery Order Activities"

# #     def __str__(self):
# #         return (
# #             f"{self.delivery_order} - "
# #             f"{self.get_action_display()}"
# #         )












# from decimal import Decimal

# from django.conf import settings
# from django.core.validators import MinValueValidator, MaxValueValidator
# from django.db import models
# from django.utils import timezone


# ZERO = Decimal("0.000")
# MONEY_ZERO = Decimal("0.00")


# WAREHOUSE_CHOICES = [
#     (
#         "Bhiwandi Office & Warehouse (Maharashtra)",
#         "Bhiwandi Office & Warehouse (Maharashtra)",
#     ),
#     ("Delhi Warehouse", "Delhi Warehouse"),
#     (
#         "Ahmedabad Warehouse (Gujarat)",
#         "Ahmedabad Warehouse (Gujarat)",
#     ),
# ]


# # ============================================================
# # CUSTOMER
# # ============================================================

# class Customer(models.Model):

#     STATUS_CHOICES = [
#         ("ACTIVE", "Active"),
#         ("INACTIVE", "Inactive"),
#     ]

#     customer_code = models.CharField(
#         max_length=30,
#         unique=True,
#         blank=True,
#     )
#     company_name = models.CharField(max_length=200)
#     contact_person = models.CharField(max_length=150, blank=True)
#     mobile = models.CharField(max_length=20, blank=True)
#     alternate_mobile = models.CharField(max_length=20, blank=True)
#     email = models.EmailField(blank=True)

#     gstin = models.CharField(max_length=15, blank=True)
#     pan_number = models.CharField(max_length=10, blank=True)

#     billing_address = models.TextField()
#     billing_city = models.CharField(max_length=100, blank=True)
#     billing_state = models.CharField(max_length=100, blank=True)
#     billing_pincode = models.CharField(max_length=10, blank=True)

#     shipping_address = models.TextField(blank=True)
#     shipping_city = models.CharField(max_length=100, blank=True)
#     shipping_state = models.CharField(max_length=100, blank=True)
#     shipping_pincode = models.CharField(max_length=10, blank=True)

#     payment_terms = models.CharField(
#         max_length=100,
#         blank=True,
#         help_text="Example: Advance, 15 Days, 30 Days",
#     )

#     credit_limit = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     status = models.CharField(
#         max_length=10,
#         choices=STATUS_CHOICES,
#         default="ACTIVE",
#     )

#     remarks = models.TextField(blank=True)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["company_name"]

#     def __str__(self):
#         if self.customer_code:
#             return f"{self.customer_code} - {self.company_name}"
#         return self.company_name


# # ============================================================
# # SALES ORDER
# # ============================================================

# class SalesOrder(models.Model):

#     STATUS_CHOICES = [
#         ("DRAFT", "Draft"),
#         ("PENDING", "Pending Approval"),
#         ("APPROVED", "Approved"),
#         ("PARTIAL", "Partially Delivered"),
#         ("DELIVERED", "Delivered"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     TAX_TYPE_CHOICES = [
#         ("INTRA", "Intra-state (CGST + SGST)"),
#         ("INTER", "Inter-state (IGST)"),
#     ]

#     order_number = models.CharField(
#         max_length=40,
#         unique=True,
#         blank=True,
#     )

#     order_date = models.DateField(default=timezone.localdate)

#     customer = models.ForeignKey(
#         Customer,
#         on_delete=models.PROTECT,
#         related_name="sales_orders",
#     )

#     warehouse = models.CharField(
#         max_length=100,
#         choices=WAREHOUSE_CHOICES,
#     )

#     customer_reference = models.CharField(max_length=100, blank=True)

#     expected_delivery_date = models.DateField(
#         null=True,
#         blank=True,
#     )

#     tax_type = models.CharField(
#         max_length=10,
#         choices=TAX_TYPE_CHOICES,
#         default="INTRA",
#     )

#     status = models.CharField(
#         max_length=12,
#         choices=STATUS_CHOICES,
#         default="DRAFT",
#     )

#     remarks = models.TextField(blank=True)
#     internal_notes = models.TextField(blank=True)

#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="created_sales_orders",
#     )

#     approved_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="approved_sales_orders",
#     )

#     approved_at = models.DateTimeField(null=True, blank=True)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["-order_date", "-id"]

#     def __str__(self):
#         return self.order_number or f"Sales Order #{self.pk}"

#     @property
#     def subtotal(self):
#         return sum(
#             (item.line_subtotal for item in self.items.all()),
#             MONEY_ZERO,
#         )

#     @property
#     def total_tax(self):
#         return sum(
#             (item.tax_amount for item in self.items.all()),
#             MONEY_ZERO,
#         )

#     @property
#     def grand_total(self):
#         return self.subtotal + self.total_tax

#     @property
#     def total_quantity(self):
#         return sum(
#             (item.quantity for item in self.items.all()),
#             ZERO,
#         )

#     @property
#     def delivered_quantity(self):
#         return sum(
#             (item.delivered_quantity for item in self.items.all()),
#             ZERO,
#         )

#     @property
#     def pending_quantity(self):
#         return max(
#             self.total_quantity - self.delivered_quantity,
#             ZERO,
#         )


# # ============================================================
# # SALES ORDER ITEM
# # ============================================================

# class SalesOrderItem(models.Model):

#     sales_order = models.ForeignKey(
#         SalesOrder,
#         on_delete=models.CASCADE,
#         related_name="items",
#     )

#     product = models.ForeignKey(
#         "products.Product",
#         on_delete=models.PROTECT,
#         related_name="sales_order_items",
#     )

#     description = models.CharField(max_length=250, blank=True)

#     quantity = models.DecimalField(
#         max_digits=14,
#         decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )

#     uom = models.CharField(max_length=20, default="KG")

#     rate = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     discount_percent = models.DecimalField(
#         max_digits=6,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[
#             MinValueValidator(MONEY_ZERO),
#             MaxValueValidator(Decimal("100.00")),
#         ],
#     )

#     gst_percent = models.DecimalField(
#         max_digits=5,
#         decimal_places=2,
#         default=Decimal("18.00"),
#         validators=[
#             MinValueValidator(MONEY_ZERO),
#             MaxValueValidator(Decimal("100.00")),
#         ],
#     )

#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["id"]

#     def __str__(self):
#         return f"{self.product} - {self.quantity} {self.uom}"

#     @property
#     def line_subtotal(self):
#         gross = self.quantity * self.rate
#         discount = gross * self.discount_percent / Decimal("100")
#         return (gross - discount).quantize(Decimal("0.01"))

#     @property
#     def tax_amount(self):
#         return (
#             self.line_subtotal * self.gst_percent / Decimal("100")
#         ).quantize(Decimal("0.01"))

#     @property
#     def line_total(self):
#         return self.line_subtotal + self.tax_amount

#     @property
#     def delivered_quantity(self):
#         return sum(
#             (
#                 item.quantity
#                 for item in self.delivery_items.filter(
#                     delivery_challan__status="DISPATCHED"
#                 )
#             ),
#             ZERO,
#         )

#     @property
#     def pending_quantity(self):
#         return max(self.quantity - self.delivered_quantity, ZERO)


# # ============================================================
# # STOCK RESERVATION
# # ============================================================

# class StockReservation(models.Model):

#     STATUS_CHOICES = [
#         ("ACTIVE", "Active"),
#         ("PARTIAL", "Partially Used"),
#         ("RELEASED", "Released"),
#         ("CONSUMED", "Consumed"),
#     ]

#     sales_order_item = models.ForeignKey(
#         SalesOrderItem,
#         on_delete=models.CASCADE,
#         related_name="reservations",
#     )

#     warehouse_stock = models.ForeignKey(
#         "products.WarehouseStock",
#         on_delete=models.PROTECT,
#         related_name="sales_reservations",
#     )

#     reserved_quantity = models.DecimalField(
#         max_digits=14,
#         decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )

#     dispatched_quantity = models.DecimalField(
#         max_digits=14,
#         decimal_places=3,
#         default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )

#     status = models.CharField(
#         max_length=10,
#         choices=STATUS_CHOICES,
#         default="ACTIVE",
#     )

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["id"]

#     def __str__(self):
#         return (
#             f"{self.sales_order_item.sales_order.order_number} "
#             f"- {self.reserved_quantity}"
#         )

#     @property
#     def remaining_quantity(self):
#         return max(
#             self.reserved_quantity - self.dispatched_quantity,
#             ZERO,
#         )


# # ============================================================
# # DELIVERY CHALLAN
# # ============================================================

# class DeliveryChallan(models.Model):

#     STATUS_CHOICES = [
#         ("DRAFT", "Draft"),
#         ("DISPATCHED", "Dispatched"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     challan_number = models.CharField(
#         max_length=40,
#         unique=True,
#         blank=True,
#     )

#     challan_date = models.DateField(default=timezone.localdate)

#     sales_order = models.ForeignKey(
#         SalesOrder,
#         on_delete=models.PROTECT,
#         related_name="delivery_challans",
#     )

#     customer = models.ForeignKey(
#         Customer,
#         on_delete=models.PROTECT,
#         related_name="delivery_challans",
#     )

#     warehouse = models.CharField(max_length=100)

#     vehicle_number = models.CharField(max_length=30, blank=True)

#     transporter_name = models.CharField(max_length=150, blank=True)

#     transport_document_number = models.CharField(
#         max_length=100,
#         blank=True,
#     )

#     dispatch_remarks = models.TextField(blank=True)

#     status = models.CharField(
#         max_length=12,
#         choices=STATUS_CHOICES,
#         default="DRAFT",
#     )

#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="created_delivery_challans",
#     )

#     dispatched_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="dispatched_delivery_challans",
#     )

#     dispatched_at = models.DateTimeField(null=True, blank=True)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["-challan_date", "-id"]

#     def __str__(self):
#         return self.challan_number or f"Delivery Challan #{self.pk}"

#     @property
#     def total_quantity(self):
#         return sum(
#             (item.quantity for item in self.items.all()),
#             ZERO,
#         )


# # ============================================================
# # DELIVERY CHALLAN ITEM
# # ============================================================

# class DeliveryChallanItem(models.Model):

#     delivery_challan = models.ForeignKey(
#         DeliveryChallan,
#         on_delete=models.CASCADE,
#         related_name="items",
#     )

#     sales_order_item = models.ForeignKey(
#         SalesOrderItem,
#         on_delete=models.PROTECT,
#         related_name="delivery_items",
#     )

#     product = models.ForeignKey(
#         "products.Product",
#         on_delete=models.PROTECT,
#         related_name="delivery_challan_items",
#     )

#     quantity = models.DecimalField(
#         max_digits=14,
#         decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )

#     uom = models.CharField(max_length=20, default="KG")

#     batch_lot_number = models.CharField(max_length=100, blank=True)

#     remarks = models.CharField(max_length=250, blank=True)

#     class Meta:
#         ordering = ["id"]

#     def __str__(self):
#         return f"{self.product} - {self.quantity} {self.uom}"


# # ============================================================
# # SALES INVOICE
# # ============================================================

# class SalesInvoice(models.Model):

#     STATUS_CHOICES = [
#         ("DRAFT", "Draft"),
#         ("ISSUED", "Issued"),
#         ("PARTIAL", "Partially Paid"),
#         ("PAID", "Paid"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     invoice_number = models.CharField(
#         max_length=40,
#         unique=True,
#         blank=True,
#     )

#     invoice_date = models.DateField(default=timezone.localdate)

#     due_date = models.DateField(null=True, blank=True)

#     sales_order = models.ForeignKey(
#         SalesOrder,
#         on_delete=models.PROTECT,
#         related_name="invoices",
#     )

#     delivery_challan = models.ForeignKey(
#         DeliveryChallan,
#         on_delete=models.PROTECT,
#         null=True,
#         blank=True,
#         related_name="invoices",
#     )

#     customer = models.ForeignKey(
#         Customer,
#         on_delete=models.PROTECT,
#         related_name="sales_invoices",
#     )

#     status = models.CharField(
#         max_length=12,
#         choices=STATUS_CHOICES,
#         default="DRAFT",
#     )

#     amount_received = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     payment_remarks = models.TextField(blank=True)
#     remarks = models.TextField(blank=True)

#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="created_sales_invoices",
#     )

#     issued_at = models.DateTimeField(null=True, blank=True)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["-invoice_date", "-id"]

#     def __str__(self):
#         return self.invoice_number or f"Sales Invoice #{self.pk}"

#     @property
#     def subtotal(self):
#         return sum(
#             (item.line_subtotal for item in self.items.all()),
#             MONEY_ZERO,
#         )

#     @property
#     def total_tax(self):
#         return sum(
#             (item.tax_amount for item in self.items.all()),
#             MONEY_ZERO,
#         )

#     @property
#     def grand_total(self):
#         return self.subtotal + self.total_tax

#     @property
#     def balance_amount(self):
#         return max(
#             self.grand_total - self.amount_received,
#             MONEY_ZERO,
#         )

#     def update_payment_status(self):
#         if self.status in ("CANCELLED", "DRAFT"):
#             return

#         if self.amount_received >= self.grand_total:
#             self.status = "PAID"
#         elif self.amount_received > MONEY_ZERO:
#             self.status = "PARTIAL"
#         else:
#             self.status = "ISSUED"

#         self.save(update_fields=["status", "updated_at"])


# # ============================================================
# # SALES INVOICE ITEM
# # ============================================================

# class SalesInvoiceItem(models.Model):

#     sales_invoice = models.ForeignKey(
#         SalesInvoice,
#         on_delete=models.CASCADE,
#         related_name="items",
#     )

#     sales_order_item = models.ForeignKey(
#         SalesOrderItem,
#         on_delete=models.PROTECT,
#         related_name="invoice_items",
#     )

#     product = models.ForeignKey(
#         "products.Product",
#         on_delete=models.PROTECT,
#         related_name="sales_invoice_items",
#     )

#     description = models.CharField(max_length=250, blank=True)

#     quantity = models.DecimalField(
#         max_digits=14,
#         decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )

#     uom = models.CharField(max_length=20, default="KG")

#     rate = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     discount_percent = models.DecimalField(
#         max_digits=6,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[
#             MinValueValidator(MONEY_ZERO),
#             MaxValueValidator(Decimal("100.00")),
#         ],
#     )

#     gst_percent = models.DecimalField(
#         max_digits=5,
#         decimal_places=2,
#         default=Decimal("18.00"),
#         validators=[
#             MinValueValidator(MONEY_ZERO),
#             MaxValueValidator(Decimal("100.00")),
#         ],
#     )

#     class Meta:
#         ordering = ["id"]

#     def __str__(self):
#         return f"{self.product} - {self.quantity} {self.uom}"

#     @property
#     def line_subtotal(self):
#         gross = self.quantity * self.rate
#         discount = gross * self.discount_percent / Decimal("100")
#         return (gross - discount).quantize(Decimal("0.01"))

#     @property
#     def tax_amount(self):
#         return (
#             self.line_subtotal * self.gst_percent / Decimal("100")
#         ).quantize(Decimal("0.01"))

#     @property
#     def line_total(self):
#         return self.line_subtotal + self.tax_amount


# # ============================================================
# # DELIVERY ORDER
# # HEAD OFFICE CREATES AND ASSIGNS TO WAREHOUSE
# # WAREHOUSE UPDATES DISPATCH DETAILS AND DISPATCHES
# # ============================================================

# class DeliveryOrder(models.Model):

#     STATUS_CHOICES = [
#         ("ASSIGNED", "Assigned to Warehouse"),
#         ("DISPATCHED", "Dispatched"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     TAX_TYPE_CHOICES = [
#         ("INTRA", "Intra-state (CGST + SGST)"),
#         ("INTER", "Inter-state (IGST)"),
#     ]

#     BILLING_OPTION_CHOICES = [
#         ("UNBILLED", "Unbilled"),
#         ("BILL", "Bill"),
#     ]

#     # HEAD OFFICE DETAILS

#     do_number = models.CharField(
#         max_length=40,
#         unique=True,
#         blank=True,
#     )

#     do_date = models.DateField(default=timezone.localdate)

#     customer = models.ForeignKey(
#         Customer,
#         on_delete=models.PROTECT,
#         related_name="delivery_orders",
#     )

#     warehouse = models.CharField(
#         max_length=120,
#         choices=WAREHOUSE_CHOICES,
#     )

#     customer_reference = models.CharField(max_length=100, blank=True)

#     expected_delivery_date = models.DateField(
#         null=True,
#         blank=True,
#     )

#     tax_type = models.CharField(
#         max_length=10,
#         choices=TAX_TYPE_CHOICES,
#         default="INTRA",
#     )

#     remarks = models.TextField(blank=True)
#     internal_notes = models.TextField(blank=True)

#     status = models.CharField(
#         max_length=12,
#         choices=STATUS_CHOICES,
#         default="ASSIGNED",
#     )

#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="created_delivery_orders",
#     )

#     updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="updated_delivery_orders",
#     )

#     # HEAD OFFICE BILLING DETAILS

#     billing_option = models.CharField(
#         max_length=10,
#         choices=BILLING_OPTION_CHOICES,
#         default="UNBILLED",
#     )

#     billing_invoice_number = models.CharField(
#         max_length=100,
#         blank=True,
#     )

#     billing_invoice_date = models.DateField(
#         null=True,
#         blank=True,
#     )

#     billing_updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="updated_delivery_order_billing",
#     )

#     billing_updated_at = models.DateTimeField(
#         null=True,
#         blank=True,
#     )

#     # WAREHOUSE DISPATCH DETAILS

#     batch_lot_number = models.CharField(
#         max_length=100,
#         blank=True,
#     )

#     vehicle_number = models.CharField(
#         max_length=30,
#         blank=True,
#     )

#     transporter_name = models.CharField(
#         max_length=150,
#         blank=True,
#     )

#     transporter_mobile = models.CharField(
#         max_length=20,
#         blank=True,
#     )

#     gr_number = models.CharField(
#         max_length=100,
#         blank=True,
#     )

#     challan_number = models.CharField(
#         max_length=100,
#         blank=True,
#     )

#     freight_charges = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     labour_charges = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     # Kept separate from the Head Office billing invoice number.
#     invoice_number = models.CharField(
#         max_length=100,
#         blank=True,
#         help_text="Warehouse dispatch invoice reference.",
#     )

#     eway_bill_number = models.CharField(
#         max_length=100,
#         blank=True,
#     )

#     dispatch_remarks = models.TextField(blank=True)

#     dispatch_details_updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="updated_delivery_order_dispatch_details",
#     )

#     dispatch_details_updated_at = models.DateTimeField(
#         null=True,
#         blank=True,
#     )

#     dispatched_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="dispatched_delivery_orders",
#     )

#     dispatched_at = models.DateTimeField(null=True, blank=True)

#     # DOCUMENT RECEIVED CHECKLIST

#     document_invoice_received = models.BooleanField(default=False)
#     document_eway_bill_received = models.BooleanField(default=False)
#     document_freight_receipt_received = models.BooleanField(default=False)
#     document_delivery_challan_received = models.BooleanField(default=False)
#     document_gr_lr_received = models.BooleanField(default=False)
#     document_other_received = models.BooleanField(default=False)

#     document_checklist_updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="updated_delivery_order_document_checklists",
#     )

#     document_checklist_updated_at = models.DateTimeField(
#         null=True,
#         blank=True,
#     )

#     # GENERAL AUDIT

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["-do_date", "-id"]

#     def __str__(self):
#         return self.do_number or f"Delivery Order #{self.pk}"

#     @property
#     def total_quantity(self):
#         return sum(
#             (item.quantity for item in self.items.all()),
#             ZERO,
#         )

#     @property
#     def subtotal(self):
#         return sum(
#             (item.line_subtotal for item in self.items.all()),
#             MONEY_ZERO,
#         )

#     @property
#     def total_tax(self):
#         return sum(
#             (item.tax_amount for item in self.items.all()),
#             MONEY_ZERO,
#         )

#     @property
#     def grand_total(self):
#         return self.subtotal + self.total_tax

#     @property
#     def is_billed(self):
#         return self.billing_option == "BILL"

#     @property
#     def billing_status(self):
#         return dict(self.BILLING_OPTION_CHOICES).get(
#             self.billing_option,
#             self.billing_option,
#         )

#     @property
#     def is_dispatched(self):
#         return self.status == "DISPATCHED"

#     @property
#     def documents_received_count(self):
#         return sum([
#             self.document_invoice_received,
#             self.document_eway_bill_received,
#             self.document_freight_receipt_received,
#             self.document_delivery_challan_received,
#             self.document_gr_lr_received,
#             self.document_other_received,
#         ])

#     @property
#     def documents_total_count(self):
#         return 6


# # ============================================================
# # DELIVERY ORDER ITEM
# # ============================================================

# class DeliveryOrderItem(models.Model):

#     delivery_order = models.ForeignKey(
#         DeliveryOrder,
#         on_delete=models.CASCADE,
#         related_name="items",
#     )

#     product = models.ForeignKey(
#         "products.Product",
#         on_delete=models.PROTECT,
#         related_name="delivery_order_items",
#     )

#     description = models.CharField(max_length=250, blank=True)

#     quantity = models.DecimalField(
#         max_digits=14,
#         decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )

#     uom = models.CharField(max_length=20, default="KG")

#     rate = models.DecimalField(
#         max_digits=14,
#         decimal_places=2,
#         validators=[MinValueValidator(MONEY_ZERO)],
#     )

#     discount_percent = models.DecimalField(
#         max_digits=6,
#         decimal_places=2,
#         default=MONEY_ZERO,
#         validators=[
#             MinValueValidator(MONEY_ZERO),
#             MaxValueValidator(Decimal("100.00")),
#         ],
#     )

#     gst_percent = models.DecimalField(
#         max_digits=5,
#         decimal_places=2,
#         default=Decimal("18.00"),
#         validators=[
#             MinValueValidator(MONEY_ZERO),
#             MaxValueValidator(Decimal("100.00")),
#         ],
#     )

#     batch_lot_number = models.CharField(max_length=100, blank=True)
#     remarks = models.CharField(max_length=250, blank=True)

#     class Meta:
#         ordering = ["id"]

#     def __str__(self):
#         return f"{self.product} - {self.quantity} {self.uom}"

#     @property
#     def line_subtotal(self):
#         gross = self.quantity * self.rate
#         discount = gross * self.discount_percent / Decimal("100")
#         return (gross - discount).quantize(Decimal("0.01"))

#     @property
#     def tax_amount(self):
#         return (
#             self.line_subtotal * self.gst_percent / Decimal("100")
#         ).quantize(Decimal("0.01"))

#     @property
#     def line_total(self):
#         return self.line_subtotal + self.tax_amount


# # ============================================================
# # DELIVERY ORDER DOCUMENT UPLOADS
# # ============================================================

# def delivery_order_document_upload_path(instance, filename):
#     return (
#         f"delivery_orders/{instance.delivery_order.do_number or 'new'}"
#         f"/{filename}"
#     )


# class DeliveryOrderDocument(models.Model):

#     DOCUMENT_TYPE_CHOICES = [
#         ("INVOICE", "Invoice"),
#         ("EWAY_BILL", "E-way Bill"),
#         ("FREIGHT_RECEIPT", "Freight Receipt"),
#         ("DELIVERY_CHALLAN", "Delivery Challan"),
#         ("GR_LR_COPY", "GR/LR Copy"),
#         ("OTHER", "Other Document"),
#     ]

#     delivery_order = models.ForeignKey(
#         DeliveryOrder,
#         on_delete=models.CASCADE,
#         related_name="documents",
#     )

#     document_type = models.CharField(
#         max_length=30,
#         choices=DOCUMENT_TYPE_CHOICES,
#     )

#     title = models.CharField(max_length=200, blank=True)

#     file = models.FileField(
#         upload_to=delivery_order_document_upload_path,
#     )

#     remarks = models.CharField(max_length=250, blank=True)

#     uploaded_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="uploaded_delivery_order_documents",
#     )

#     uploaded_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-uploaded_at", "-id"]

#     def __str__(self):
#         return (
#             f"{self.get_document_type_display()} - "
#             f"{self.delivery_order}"
#         )


# # ============================================================
# # DELIVERY ORDER ACTIVITY / AUDIT HISTORY
# # ============================================================

# class DeliveryOrderActivity(models.Model):

#     ACTION_CHOICES = [
#         ("CREATED", "Created"),
#         ("UPDATED", "Updated"),
#         ("BILLING_UPDATED", "Billing Updated"),
#         ("DISPATCH_DETAILS_UPDATED", "Dispatch Details Updated"),
#         ("DOCUMENTS_UPDATED", "Document Checklist Updated"),
#         ("DOCUMENT_UPLOADED", "Document Uploaded"),
#         ("DISPATCHED", "Dispatched"),
#         ("CANCELLED", "Cancelled"),
#     ]

#     delivery_order = models.ForeignKey(
#         DeliveryOrder,
#         on_delete=models.CASCADE,
#         related_name="activities",
#     )

#     action = models.CharField(
#         max_length=40,
#         choices=ACTION_CHOICES,
#     )

#     description = models.TextField(blank=True)

#     performed_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="delivery_order_activities",
#     )

#     performed_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-performed_at", "-id"]
#         verbose_name = "Delivery Order Activity"
#         verbose_name_plural = "Delivery Order Activities"

#     def __str__(self):
#         return (
#             f"{self.delivery_order} - "
#             f"{self.get_action_display()}"
#         )



        

















from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


ZERO = Decimal("0.000")
MONEY_ZERO = Decimal("0.00")


WAREHOUSE_CHOICES = [
    ("Bhiwandi Office & Warehouse (Maharashtra)", "Bhiwandi Office & Warehouse (Maharashtra)"),
    ("Delhi Warehouse", "Delhi Warehouse"),
    ("Ahmedabad Warehouse (Gujarat)", "Ahmedabad Warehouse (Gujarat)"),
]


# ============================================================
# CUSTOMER
# ============================================================

class Customer(models.Model):

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("INACTIVE", "Inactive"),
    ]

    customer_code = models.CharField(max_length=30, unique=True, blank=True)
    company_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150, blank=True)
    mobile = models.CharField(max_length=20, blank=True)
    alternate_mobile = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    gstin = models.CharField(max_length=15, blank=True)
    pan_number = models.CharField(max_length=10, blank=True)

    billing_address = models.TextField()
    billing_city = models.CharField(max_length=100, blank=True)
    billing_state = models.CharField(max_length=100, blank=True)
    billing_pincode = models.CharField(max_length=10, blank=True)

    shipping_address = models.TextField(blank=True)
    shipping_city = models.CharField(max_length=100, blank=True)
    shipping_state = models.CharField(max_length=100, blank=True)
    shipping_pincode = models.CharField(max_length=10, blank=True)

    payment_terms = models.CharField(
        max_length=100, blank=True,
        help_text="Example: Advance, 15 Days, 30 Days",
    )

    credit_limit = models.DecimalField(
        max_digits=14, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO)],
    )

    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default="ACTIVE",
    )

    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["company_name"]

    def __str__(self):
        if self.customer_code:
            return f"{self.customer_code} - {self.company_name}"
        return self.company_name


# ============================================================
# SALES ORDER
# ============================================================

class SalesOrder(models.Model):

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PENDING", "Pending Approval"),
        ("APPROVED", "Approved"),
        ("PARTIAL", "Partially Delivered"),
        ("DELIVERED", "Delivered"),
        ("CANCELLED", "Cancelled"),
    ]

    TAX_TYPE_CHOICES = [
        ("INTRA", "Intra-state (CGST + SGST)"),
        ("INTER", "Inter-state (IGST)"),
    ]

    order_number = models.CharField(max_length=40, unique=True, blank=True)
    order_date = models.DateField(default=timezone.localdate)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="sales_orders")
    warehouse = models.CharField(max_length=100, choices=WAREHOUSE_CHOICES)
    customer_reference = models.CharField(max_length=100, blank=True)
    expected_delivery_date = models.DateField(null=True, blank=True)
    tax_type = models.CharField(max_length=10, choices=TAX_TYPE_CHOICES, default="INTRA")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="DRAFT")
    remarks = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="created_sales_orders",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="approved_sales_orders",
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-order_date", "-id"]

    def __str__(self):
        return self.order_number or f"Sales Order #{self.pk}"

    @property
    def subtotal(self):
        return sum((item.line_subtotal for item in self.items.all()), MONEY_ZERO)

    @property
    def total_tax(self):
        return sum((item.tax_amount for item in self.items.all()), MONEY_ZERO)

    @property
    def grand_total(self):
        return self.subtotal + self.total_tax

    @property
    def total_quantity(self):
        return sum((item.quantity for item in self.items.all()), ZERO)

    @property
    def delivered_quantity(self):
        return sum((item.delivered_quantity for item in self.items.all()), ZERO)

    @property
    def pending_quantity(self):
        return max(self.total_quantity - self.delivered_quantity, ZERO)


# ============================================================
# SALES ORDER ITEM
# ============================================================

class SalesOrderItem(models.Model):

    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        "products.Product", on_delete=models.PROTECT, related_name="sales_order_items",
    )
    description = models.CharField(max_length=250, blank=True)
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    uom = models.CharField(max_length=20, default="KG")
    rate = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(MONEY_ZERO)],
    )
    discount_percent = models.DecimalField(
        max_digits=6, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO), MaxValueValidator(Decimal("100.00"))],
    )
    gst_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("18.00"),
        validators=[MinValueValidator(MONEY_ZERO), MaxValueValidator(Decimal("100.00"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product} - {self.quantity} {self.uom}"

    @property
    def line_subtotal(self):
        gross = self.quantity * self.rate
        discount = gross * self.discount_percent / Decimal("100")
        return (gross - discount).quantize(Decimal("0.01"))

    @property
    def tax_amount(self):
        return (self.line_subtotal * self.gst_percent / Decimal("100")).quantize(Decimal("0.01"))

    @property
    def line_total(self):
        return self.line_subtotal + self.tax_amount

    @property
    def delivered_quantity(self):
        return sum(
            (item.quantity for item in self.delivery_items.filter(delivery_challan__status="DISPATCHED")),
            ZERO,
        )

    @property
    def pending_quantity(self):
        return max(self.quantity - self.delivered_quantity, ZERO)


# ============================================================
# STOCK RESERVATION
# ============================================================

class StockReservation(models.Model):

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("PARTIAL", "Partially Used"),
        ("RELEASED", "Released"),
        ("CONSUMED", "Consumed"),
    ]

    sales_order_item = models.ForeignKey(SalesOrderItem, on_delete=models.CASCADE, related_name="reservations")
    warehouse_stock = models.ForeignKey(
        "products.WarehouseStock", on_delete=models.PROTECT, related_name="sales_reservations",
    )
    reserved_quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    dispatched_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="ACTIVE")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.sales_order_item.sales_order.order_number} - {self.reserved_quantity}"

    @property
    def remaining_quantity(self):
        return max(self.reserved_quantity - self.dispatched_quantity, ZERO)


# ============================================================
# DELIVERY CHALLAN
# ============================================================

class DeliveryChallan(models.Model):

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("DISPATCHED", "Dispatched"),
        ("CANCELLED", "Cancelled"),
    ]

    challan_number = models.CharField(max_length=40, unique=True, blank=True)
    challan_date = models.DateField(default=timezone.localdate)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.PROTECT, related_name="delivery_challans")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="delivery_challans")
    warehouse = models.CharField(max_length=100)
    vehicle_number = models.CharField(max_length=30, blank=True)
    transporter_name = models.CharField(max_length=150, blank=True)
    transport_document_number = models.CharField(max_length=100, blank=True)
    dispatch_remarks = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="DRAFT")

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="created_delivery_challans",
    )
    dispatched_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="dispatched_delivery_challans",
    )
    dispatched_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-challan_date", "-id"]

    def __str__(self):
        return self.challan_number or f"Delivery Challan #{self.pk}"

    @property
    def total_quantity(self):
        return sum((item.quantity for item in self.items.all()), ZERO)


# ============================================================
# DELIVERY CHALLAN ITEM
# ============================================================

class DeliveryChallanItem(models.Model):

    delivery_challan = models.ForeignKey(DeliveryChallan, on_delete=models.CASCADE, related_name="items")
    sales_order_item = models.ForeignKey(
        SalesOrderItem, on_delete=models.PROTECT, related_name="delivery_items",
    )
    product = models.ForeignKey(
        "products.Product", on_delete=models.PROTECT, related_name="delivery_challan_items",
    )
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    uom = models.CharField(max_length=20, default="KG")
    batch_lot_number = models.CharField(max_length=100, blank=True)
    remarks = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product} - {self.quantity} {self.uom}"


# ============================================================
# SALES INVOICE
# ============================================================

class SalesInvoice(models.Model):

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("ISSUED", "Issued"),
        ("PARTIAL", "Partially Paid"),
        ("PAID", "Paid"),
        ("CANCELLED", "Cancelled"),
    ]

    invoice_number = models.CharField(max_length=40, unique=True, blank=True)
    invoice_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(null=True, blank=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.PROTECT, related_name="invoices")
    delivery_challan = models.ForeignKey(
        DeliveryChallan, on_delete=models.PROTECT,
        null=True, blank=True, related_name="invoices",
    )
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="sales_invoices")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="DRAFT")
    amount_received = models.DecimalField(
        max_digits=14, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO)],
    )
    payment_remarks = models.TextField(blank=True)
    remarks = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="created_sales_invoices",
    )
    issued_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-invoice_date", "-id"]

    def __str__(self):
        return self.invoice_number or f"Sales Invoice #{self.pk}"

    @property
    def subtotal(self):
        return sum((item.line_subtotal for item in self.items.all()), MONEY_ZERO)

    @property
    def total_tax(self):
        return sum((item.tax_amount for item in self.items.all()), MONEY_ZERO)

    @property
    def grand_total(self):
        return self.subtotal + self.total_tax

    @property
    def balance_amount(self):
        return max(self.grand_total - self.amount_received, MONEY_ZERO)

    def update_payment_status(self):
        if self.status in ("CANCELLED", "DRAFT"):
            return
        if self.amount_received >= self.grand_total:
            self.status = "PAID"
        elif self.amount_received > MONEY_ZERO:
            self.status = "PARTIAL"
        else:
            self.status = "ISSUED"
        self.save(update_fields=["status", "updated_at"])


# ============================================================
# SALES INVOICE ITEM
# ============================================================

class SalesInvoiceItem(models.Model):

    sales_invoice = models.ForeignKey(SalesInvoice, on_delete=models.CASCADE, related_name="items")
    sales_order_item = models.ForeignKey(
        SalesOrderItem, on_delete=models.PROTECT, related_name="invoice_items",
    )
    product = models.ForeignKey(
        "products.Product", on_delete=models.PROTECT, related_name="sales_invoice_items",
    )
    description = models.CharField(max_length=250, blank=True)
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    uom = models.CharField(max_length=20, default="KG")
    rate = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(MONEY_ZERO)],
    )
    discount_percent = models.DecimalField(
        max_digits=6, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO), MaxValueValidator(Decimal("100.00"))],
    )
    gst_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("18.00"),
        validators=[MinValueValidator(MONEY_ZERO), MaxValueValidator(Decimal("100.00"))],
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product} - {self.quantity} {self.uom}"

    @property
    def line_subtotal(self):
        gross = self.quantity * self.rate
        discount = gross * self.discount_percent / Decimal("100")
        return (gross - discount).quantize(Decimal("0.01"))

    @property
    def tax_amount(self):
        return (self.line_subtotal * self.gst_percent / Decimal("100")).quantize(Decimal("0.01"))

    @property
    def line_total(self):
        return self.line_subtotal + self.tax_amount


# ============================================================
# DELIVERY ORDER
# ============================================================

class DeliveryOrder(models.Model):

    STATUS_CHOICES = [
        ("ASSIGNED", "Assigned to Warehouse"),
        ("DISPATCHED", "Dispatched"),
        ("CANCELLED", "Cancelled"),
    ]

    TAX_TYPE_CHOICES = [
        ("INTRA", "Intra-state (CGST + SGST)"),
        ("INTER", "Inter-state (IGST)"),
    ]

    BILLING_OPTION_CHOICES = [
        ("UNBILLED", "Unbilled"),
        ("BILL", "Bill"),
    ]

    do_number = models.CharField(max_length=40, unique=True, blank=True)
    do_date = models.DateField(default=timezone.localdate)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="delivery_orders")
    warehouse = models.CharField(max_length=120, choices=WAREHOUSE_CHOICES)
    customer_reference = models.CharField(max_length=100, blank=True)
    expected_delivery_date = models.DateField(null=True, blank=True)
    tax_type = models.CharField(max_length=10, choices=TAX_TYPE_CHOICES, default="INTRA")
    remarks = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="ASSIGNED")

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="created_delivery_orders",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="updated_delivery_orders",
    )

    billing_option = models.CharField(
        max_length=10, choices=BILLING_OPTION_CHOICES, default="UNBILLED",
    )
    billing_invoice_number = models.CharField(max_length=100, blank=True)
    billing_invoice_date = models.DateField(null=True, blank=True)
    billing_updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="updated_delivery_order_billing",
    )
    billing_updated_at = models.DateTimeField(null=True, blank=True)

    # Header-level legacy fields (kept for backward compatibility)
    batch_lot_number = models.CharField(max_length=100, blank=True)
    vehicle_number = models.CharField(max_length=30, blank=True)
    transporter_name = models.CharField(max_length=150, blank=True)
    transporter_mobile = models.CharField(max_length=20, blank=True)
    gr_number = models.CharField(max_length=100, blank=True)
    challan_number = models.CharField(max_length=100, blank=True)
    freight_charges = models.DecimalField(
        max_digits=14, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO)],
    )
    labour_charges = models.DecimalField(
        max_digits=14, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO)],
    )
    invoice_number = models.CharField(
        max_length=100, blank=True,
        help_text="Warehouse dispatch invoice reference.",
    )
    eway_bill_number = models.CharField(max_length=100, blank=True)
    dispatch_remarks = models.TextField(blank=True)

    dispatch_details_updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="updated_delivery_order_dispatch_details",
    )
    dispatch_details_updated_at = models.DateTimeField(null=True, blank=True)
    dispatched_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="dispatched_delivery_orders",
    )
    dispatched_at = models.DateTimeField(null=True, blank=True)

    # Document checklist
    document_invoice_received = models.BooleanField(default=False)
    document_eway_bill_received = models.BooleanField(default=False)
    document_freight_receipt_received = models.BooleanField(default=False)
    document_delivery_challan_received = models.BooleanField(default=False)
    document_gr_lr_received = models.BooleanField(default=False)
    document_other_received = models.BooleanField(default=False)

    document_checklist_updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="updated_delivery_order_document_checklists",
    )
    document_checklist_updated_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-do_date", "-id"]

    def __str__(self):
        return self.do_number or f"Delivery Order #{self.pk}"

    @property
    def total_quantity(self):
        return sum((item.quantity for item in self.items.all()), ZERO)

    @property
    def subtotal(self):
        return sum((item.line_subtotal for item in self.items.all()), MONEY_ZERO)

    @property
    def total_tax(self):
        return sum((item.tax_amount for item in self.items.all()), MONEY_ZERO)

    @property
    def grand_total(self):
        return self.subtotal + self.total_tax

    @property
    def is_billed(self):
        return self.billing_option == "BILL"

    @property
    def billing_status(self):
        return dict(self.BILLING_OPTION_CHOICES).get(self.billing_option, self.billing_option)

    @property
    def is_dispatched(self):
        return self.status == "DISPATCHED"

    @property
    def documents_received_count(self):
        return sum([
            self.document_invoice_received,
            self.document_eway_bill_received,
            self.document_freight_receipt_received,
            self.document_delivery_challan_received,
            self.document_gr_lr_received,
            self.document_other_received,
        ])

    @property
    def documents_total_count(self):
        return 6


# ============================================================
# DELIVERY ORDER ITEM
# ============================================================

class DeliveryOrderItem(models.Model):

    delivery_order = models.ForeignKey(DeliveryOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        "products.Product", on_delete=models.PROTECT, related_name="delivery_order_items",
    )
    description = models.CharField(max_length=250, blank=True)
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    uom = models.CharField(max_length=20, default="KG")
    rate = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(MONEY_ZERO)],
    )
    discount_percent = models.DecimalField(
        max_digits=6, decimal_places=2, default=MONEY_ZERO,
        validators=[MinValueValidator(MONEY_ZERO), MaxValueValidator(Decimal("100.00"))],
    )
    gst_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("18.00"),
        validators=[MinValueValidator(MONEY_ZERO), MaxValueValidator(Decimal("100.00"))],
    )
    # Legacy single batch field — not used for dispatch anymore
    batch_lot_number = models.CharField(max_length=100, blank=True)
    remarks = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product} - {self.quantity} {self.uom}"

    @property
    def line_subtotal(self):
        gross = self.quantity * self.rate
        discount = gross * self.discount_percent / Decimal("100")
        return (gross - discount).quantize(Decimal("0.01"))

    @property
    def tax_amount(self):
        return (self.line_subtotal * self.gst_percent / Decimal("100")).quantize(Decimal("0.01"))

    @property
    def line_total(self):
        return self.line_subtotal + self.tax_amount

    @property
    def total_batch_quantity(self):
        return sum((b.quantity for b in self.dispatch_batches.all()), ZERO)

    @property
    def batch_summary(self):
        batches = list(self.dispatch_batches.all())
        if not batches:
            return ""
        return ", ".join(f"{b.batch_lot_number} ({b.quantity})" for b in batches)


# ============================================================
# DELIVERY ORDER DISPATCH BATCH — Multiple lots per product
# ============================================================

class DeliveryOrderDispatchBatch(models.Model):

    delivery_order_item = models.ForeignKey(
        DeliveryOrderItem, on_delete=models.CASCADE, related_name="dispatch_batches",
    )
    batch_lot_number = models.CharField(
        max_length=100, help_text="Batch / Lot number for this quantity",
    )
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    remarks = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "Dispatch Batch / Lot"
        verbose_name_plural = "Dispatch Batches / Lots"

    def __str__(self):
        return f"{self.delivery_order_item.product} - Lot {self.batch_lot_number} - {self.quantity}"


# ============================================================
# DELIVERY ORDER DOCUMENT UPLOADS
# ============================================================

def delivery_order_document_upload_path(instance, filename):
    return f"delivery_orders/{instance.delivery_order.do_number or 'new'}/{filename}"


class DeliveryOrderDocument(models.Model):

    DOCUMENT_TYPE_CHOICES = [
        ("INVOICE", "Invoice"),
        ("EWAY_BILL", "E-way Bill"),
        ("FREIGHT_RECEIPT", "Freight Receipt"),
        ("DELIVERY_CHALLAN", "Delivery Challan"),
        ("GR_LR_COPY", "GR/LR Copy"),
        ("OTHER", "Other Document"),
    ]

    delivery_order = models.ForeignKey(DeliveryOrder, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPE_CHOICES)
    title = models.CharField(max_length=200, blank=True)
    file = models.FileField(upload_to=delivery_order_document_upload_path)
    remarks = models.CharField(max_length=250, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="uploaded_delivery_order_documents",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.delivery_order}"


# ============================================================
# DELIVERY ORDER ACTIVITY / AUDIT HISTORY
# ============================================================

class DeliveryOrderActivity(models.Model):

    ACTION_CHOICES = [
        ("CREATED", "Created"),
        ("UPDATED", "Updated"),
        ("BILLING_UPDATED", "Billing Updated"),
        ("DISPATCH_DETAILS_UPDATED", "Dispatch Details Updated"),
        ("DOCUMENTS_UPDATED", "Document Checklist Updated"),
        ("DOCUMENT_UPLOADED", "Document Uploaded"),
        ("DISPATCHED", "Dispatched"),
        ("CANCELLED", "Cancelled"),
    ]

    delivery_order = models.ForeignKey(DeliveryOrder, on_delete=models.CASCADE, related_name="activities")
    action = models.CharField(max_length=40, choices=ACTION_CHOICES)
    description = models.TextField(blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="delivery_order_activities",
    )
    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-performed_at", "-id"]
        verbose_name = "Delivery Order Activity"
        verbose_name_plural = "Delivery Order Activities"

    def __str__(self):
        return f"{self.delivery_order} - {self.get_action_display()}"