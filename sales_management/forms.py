



# # from decimal import Decimal

# # from django import forms
# # from django.core.exceptions import ValidationError
# # from django.forms import inlineformset_factory

# # from products.models import Product

# # from .models import (
# #     Customer,
# #     SalesOrder,
# #     SalesOrderItem,
# #     DeliveryChallan,
# #     DeliveryChallanItem,
# #     SalesInvoice,
# #     SalesInvoiceItem,
# #     DeliveryOrder,
# #     DeliveryOrderItem,
# #     DeliveryOrderDispatchBatch,
# #     DeliveryOrderDocument,
# # )


# # ZERO = Decimal("0.000")
# # MONEY_ZERO = Decimal("0.00")
# # HUNDRED = Decimal("100.00")


# # # ============================================================
# # # COMMON FORM STYLING
# # # ============================================================

# # FORM_CONTROL = "form-control"
# # FORM_SELECT = "form-select"
# # FORM_CHECK = "form-check-input"


# # class StyledModelForm(forms.ModelForm):

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.apply_styles()

# #     def apply_styles(self):
# #         for name, field in self.fields.items():
# #             widget = field.widget

# #             if isinstance(widget, forms.CheckboxInput):
# #                 widget.attrs["class"] = FORM_CHECK
# #             elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
# #                 widget.attrs["class"] = FORM_SELECT
# #             elif isinstance(widget, forms.RadioSelect):
# #                 widget.attrs["class"] = FORM_CHECK
# #             else:
# #                 widget.attrs["class"] = FORM_CONTROL

# #             if isinstance(widget, forms.DateInput):
# #                 widget.attrs.setdefault("type", "date")

# #             if isinstance(widget, forms.NumberInput):
# #                 widget.attrs.setdefault("step", "any")

# #             if field.required:
# #                 widget.attrs["required"] = "required"

# #             widget.attrs.setdefault("autocomplete", "off")


# # # ============================================================
# # # COMMON VALIDATION HELPERS
# # # ============================================================

# # def validate_percentage(value, field_label):
# #     if value is None:
# #         return value
# #     if value < Decimal("0") or value > HUNDRED:
# #         raise ValidationError(f"{field_label} must be between 0 and 100.")
# #     return value


# # def validate_positive_quantity(value, field_label):
# #     if value is None or value <= ZERO:
# #         raise ValidationError(f"{field_label} must be greater than zero.")
# #     return value


# # def validate_nonnegative_amount(value, field_label):
# #     if value is None:
# #         return MONEY_ZERO
# #     if value < MONEY_ZERO:
# #         raise ValidationError(f"{field_label} cannot be negative.")
# #     return value


# # # ============================================================
# # # CUSTOMER FORM
# # # ============================================================

# # class CustomerForm(StyledModelForm):

# #     class Meta:
# #         model = Customer
# #         fields = ["company_name"]
# #         widgets = {
# #             "company_name": forms.TextInput(
# #                 attrs={"placeholder": "Enter customer company name"}
# #             ),
# #         }


# # # ============================================================
# # # SALES ORDER FORM
# # # ============================================================

# # class SalesOrderForm(StyledModelForm):

# #     class Meta:
# #         model = SalesOrder
# #         fields = [
# #             "order_date", "customer", "warehouse", "customer_reference",
# #             "expected_delivery_date", "tax_type", "remarks", "internal_notes",
# #         ]
# #         widgets = {
# #             "order_date": forms.DateInput(attrs={"type": "date"}),
# #             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
# #             "customer_reference": forms.TextInput(
# #                 attrs={"placeholder": "Customer PO / Reference Number"}
# #             ),
# #             "remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Order remarks"}),
# #             "internal_notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Internal notes"}),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["customer"].queryset = (
# #             Customer.objects.filter(status="ACTIVE").order_by("company_name")
# #         )


# # # ============================================================
# # # SALES ORDER ITEM FORM
# # # ============================================================

# # class SalesOrderItemForm(StyledModelForm):

# #     class Meta:
# #         model = SalesOrderItem
# #         fields = [
# #             "product", "description", "quantity", "uom", "rate",
# #             "discount_percent", "gst_percent",
# #         ]
# #         widgets = {
# #             "product": forms.Select(),
# #             "description": forms.TextInput(attrs={"placeholder": "Product description"}),
# #             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
# #             "uom": forms.TextInput(attrs={"placeholder": "KG"}),
# #             "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
# #             "discount_percent": forms.NumberInput(
# #                 attrs={"min": "0", "max": "100", "step": "0.01"}
# #             ),
# #             "gst_percent": forms.NumberInput(
# #                 attrs={"min": "0", "max": "100", "step": "0.01"}
# #             ),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["product"].queryset = Product.objects.all().order_by("code")
# #         self.fields["uom"].initial = "KG"
# #         self.fields["discount_percent"].initial = MONEY_ZERO
# #         self.fields["gst_percent"].initial = Decimal("18.00")

# #     def clean_quantity(self):
# #         return validate_positive_quantity(self.cleaned_data.get("quantity"), "Quantity")

# #     def clean_discount_percent(self):
# #         return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

# #     def clean_gst_percent(self):
# #         return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")


# # SalesOrderItemFormSet = inlineformset_factory(
# #     SalesOrder, SalesOrderItem, form=SalesOrderItemForm,
# #     extra=1, can_delete=True,
# # )


# # # ============================================================
# # # DELIVERY CHALLAN FORM
# # # ============================================================

# # class DeliveryChallanForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryChallan
# #         fields = [
# #             "challan_date", "sales_order", "customer", "warehouse",
# #             "vehicle_number", "transporter_name",
# #             "transport_document_number", "dispatch_remarks",
# #         ]
# #         widgets = {
# #             "challan_date": forms.DateInput(attrs={"type": "date"}),
# #             "vehicle_number": forms.TextInput(attrs={"placeholder": "Vehicle number"}),
# #             "transporter_name": forms.TextInput(attrs={"placeholder": "Transporter name"}),
# #             "transport_document_number": forms.TextInput(
# #                 attrs={"placeholder": "Transport document / LR number"}
# #             ),
# #             "dispatch_remarks": forms.Textarea(attrs={"rows": 3}),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["sales_order"].queryset = (
# #             SalesOrder.objects.filter(status__in=["APPROVED", "PARTIAL"])
# #             .select_related("customer").order_by("-order_date", "-id")
# #         )
# #         self.fields["customer"].queryset = (
# #             Customer.objects.filter(status="ACTIVE").order_by("company_name")
# #         )


# # # ============================================================
# # # DELIVERY CHALLAN ITEM FORM
# # # ============================================================

# # class DeliveryChallanItemForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryChallanItem
# #         fields = [
# #             "sales_order_item", "product", "quantity", "uom",
# #             "batch_lot_number", "remarks",
# #         ]
# #         widgets = {
# #             "sales_order_item": forms.Select(),
# #             "product": forms.Select(),
# #             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
# #             "uom": forms.TextInput(),
# #             "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
# #             "remarks": forms.TextInput(),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         sales_order = kwargs.pop("sales_order", None)
# #         super().__init__(*args, **kwargs)

# #         self.fields["sales_order_item"].queryset = SalesOrderItem.objects.none()
# #         self.fields["product"].queryset = Product.objects.all().order_by("code")

# #         if sales_order:
# #             self.fields["sales_order_item"].queryset = (
# #                 SalesOrderItem.objects.filter(sales_order=sales_order)
# #                 .select_related("product").order_by("id")
# #             )
# #         elif self.instance and self.instance.pk:
# #             self.fields["sales_order_item"].queryset = (
# #                 SalesOrderItem.objects.filter(
# #                     sales_order=self.instance.sales_order_item.sales_order
# #                 ).select_related("product").order_by("id")
# #             )

# #         self.fields["uom"].initial = "KG"

# #     def clean(self):
# #         cleaned_data = super().clean()
# #         sales_order_item = cleaned_data.get("sales_order_item")
# #         product = cleaned_data.get("product")
# #         if sales_order_item and product:
# #             if sales_order_item.product_id != product.pk:
# #                 self.add_error(
# #                     "product",
# #                     "Selected product does not match the Sales Order item.",
# #                 )
# #         return cleaned_data

# #     def clean_quantity(self):
# #         return validate_positive_quantity(
# #             self.cleaned_data.get("quantity"), "Dispatch quantity"
# #         )


# # DeliveryChallanItemFormSet = inlineformset_factory(
# #     DeliveryChallan, DeliveryChallanItem, form=DeliveryChallanItemForm,
# #     extra=1, can_delete=True,
# # )


# # # ============================================================
# # # SALES INVOICE FORM
# # # ============================================================

# # class SalesInvoiceForm(StyledModelForm):

# #     class Meta:
# #         model = SalesInvoice
# #         fields = [
# #             "invoice_date", "due_date", "sales_order",
# #             "delivery_challan", "customer", "remarks",
# #         ]
# #         widgets = {
# #             "invoice_date": forms.DateInput(attrs={"type": "date"}),
# #             "due_date": forms.DateInput(attrs={"type": "date"}),
# #             "remarks": forms.Textarea(attrs={"rows": 3}),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["sales_order"].queryset = (
# #             SalesOrder.objects.filter(
# #                 status__in=["APPROVED", "PARTIAL", "DELIVERED"]
# #             ).select_related("customer").order_by("-order_date", "-id")
# #         )
# #         self.fields["delivery_challan"].queryset = (
# #             DeliveryChallan.objects.filter(status="DISPATCHED")
# #             .select_related("sales_order", "customer").order_by("-challan_date", "-id")
# #         )
# #         self.fields["customer"].queryset = (
# #             Customer.objects.filter(status="ACTIVE").order_by("company_name")
# #         )

# #     def clean(self):
# #         cleaned_data = super().clean()
# #         sales_order = cleaned_data.get("sales_order")
# #         delivery_challan = cleaned_data.get("delivery_challan")
# #         customer = cleaned_data.get("customer")

# #         if sales_order and customer and sales_order.customer_id != customer.pk:
# #             self.add_error("customer", "Customer must match the selected Sales Order.")

# #         if delivery_challan and sales_order:
# #             if delivery_challan.sales_order_id != sales_order.pk:
# #                 self.add_error(
# #                     "delivery_challan",
# #                     "Delivery Challan must belong to the selected Sales Order.",
# #                 )
# #             if delivery_challan.status != "DISPATCHED":
# #                 self.add_error(
# #                     "delivery_challan",
# #                     "Only dispatched Delivery Challans can be invoiced.",
# #                 )

# #         if delivery_challan and customer:
# #             if delivery_challan.customer_id != customer.pk:
# #                 self.add_error(
# #                     "customer",
# #                     "Customer must match the selected Delivery Challan.",
# #                 )

# #         return cleaned_data


# # # ============================================================
# # # SALES INVOICE ITEM FORM
# # # ============================================================

# # class SalesInvoiceItemForm(StyledModelForm):

# #     class Meta:
# #         model = SalesInvoiceItem
# #         fields = [
# #             "sales_order_item", "product", "description", "quantity",
# #             "uom", "rate", "discount_percent", "gst_percent",
# #         ]
# #         widgets = {
# #             "sales_order_item": forms.Select(),
# #             "product": forms.Select(),
# #             "description": forms.TextInput(),
# #             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
# #             "uom": forms.TextInput(),
# #             "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
# #             "discount_percent": forms.NumberInput(
# #                 attrs={"min": "0", "max": "100", "step": "0.01"}
# #             ),
# #             "gst_percent": forms.NumberInput(
# #                 attrs={"min": "0", "max": "100", "step": "0.01"}
# #             ),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         sales_order = kwargs.pop("sales_order", None)
# #         super().__init__(*args, **kwargs)

# #         self.fields["sales_order_item"].queryset = SalesOrderItem.objects.none()
# #         self.fields["product"].queryset = Product.objects.all().order_by("code")

# #         if sales_order:
# #             self.fields["sales_order_item"].queryset = (
# #                 SalesOrderItem.objects.filter(sales_order=sales_order)
# #                 .select_related("product").order_by("id")
# #             )
# #         elif self.instance and self.instance.pk:
# #             self.fields["sales_order_item"].queryset = (
# #                 SalesOrderItem.objects.filter(
# #                     sales_order=self.instance.sales_order_item.sales_order
# #                 ).select_related("product").order_by("id")
# #             )

# #         self.fields["uom"].initial = "KG"
# #         self.fields["discount_percent"].initial = MONEY_ZERO
# #         self.fields["gst_percent"].initial = Decimal("18.00")

# #     def clean(self):
# #         cleaned_data = super().clean()
# #         sales_order_item = cleaned_data.get("sales_order_item")
# #         product = cleaned_data.get("product")
# #         if sales_order_item and product:
# #             if sales_order_item.product_id != product.pk:
# #                 self.add_error(
# #                     "product",
# #                     "Selected product does not match the Sales Order item.",
# #                 )
# #         return cleaned_data

# #     def clean_quantity(self):
# #         return validate_positive_quantity(
# #             self.cleaned_data.get("quantity"), "Invoice quantity"
# #         )

# #     def clean_discount_percent(self):
# #         return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

# #     def clean_gst_percent(self):
# #         return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")


# # SalesInvoiceItemFormSet = inlineformset_factory(
# #     SalesInvoice, SalesInvoiceItem, form=SalesInvoiceItemForm,
# #     extra=1, can_delete=True,
# # )


# # # ============================================================
# # # SALES PAYMENT FORM
# # # ============================================================

# # class SalesPaymentForm(StyledModelForm):

# #     class Meta:
# #         model = SalesInvoice
# #         fields = ["amount_received", "payment_remarks"]
# #         widgets = {
# #             "amount_received": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
# #             "payment_remarks": forms.Textarea(
# #                 attrs={"rows": 3, "placeholder": "Payment reference / remarks"}
# #             ),
# #         }

# #     def clean_amount_received(self):
# #         return validate_nonnegative_amount(
# #             self.cleaned_data.get("amount_received"), "Received amount"
# #         )


# # # ============================================================
# # # DELIVERY ORDER - HEAD OFFICE FORM
# # # ============================================================

# # class DeliveryOrderHeadOfficeForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryOrder
# #         fields = [
# #             "do_date", "customer", "warehouse", "customer_reference",
# #             "expected_delivery_date", "tax_type", "remarks", "internal_notes",
# #             "billing_option", "billing_invoice_number", "billing_invoice_date",
# #         ]
# #         widgets = {
# #             "do_date": forms.DateInput(attrs={"type": "date"}),
# #             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
# #             "customer_reference": forms.TextInput(
# #                 attrs={"placeholder": "Customer PO / Reference Number"}
# #             ),
# #             "remarks": forms.Textarea(attrs={"rows": 3}),
# #             "internal_notes": forms.Textarea(attrs={"rows": 3}),
# #             "billing_option": forms.Select(),
# #             "billing_invoice_number": forms.TextInput(
# #                 attrs={"placeholder": "Billing invoice number"}
# #             ),
# #             "billing_invoice_date": forms.DateInput(attrs={"type": "date"}),
# #         }

# #     def __init__(self, *args, user=None, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self._user = user
# #         self.fields["customer"].queryset = (
# #             Customer.objects.filter(status="ACTIVE").order_by("company_name")
# #         )
# #         self.fields["billing_option"].initial = "UNBILLED"
# #         self.fields["billing_invoice_number"].required = False
# #         self.fields["billing_invoice_date"].required = False

# #         if user is not None:
# #             profile = getattr(user, "profile", None)
# #             if profile and not profile.is_head_office and profile.role not in (
# #                 "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER",
# #             ):
# #                 self.fields["warehouse"].choices = [
# #                     (profile.location, profile.location)
# #                 ]
# #                 self.fields["warehouse"].initial = profile.location
# #                 self.fields["warehouse"].disabled = True

# #     def clean_warehouse(self):
# #         warehouse = self.cleaned_data.get("warehouse")
# #         user = getattr(self, "_user", None)
# #         if user and warehouse:
# #             profile = getattr(user, "profile", None)
# #             if profile and not profile.is_head_office:
# #                 if not profile.can_access_warehouse(warehouse):
# #                     raise ValidationError("You cannot assign this warehouse.")
# #         return warehouse

# #     def clean_billing_invoice_number(self):
# #         return (self.cleaned_data.get("billing_invoice_number") or "").strip()

# #     def clean(self):
# #         cleaned_data = super().clean()
# #         billing_option = cleaned_data.get("billing_option")
# #         invoice_number = cleaned_data.get("billing_invoice_number")
# #         invoice_date = cleaned_data.get("billing_invoice_date")

# #         if billing_option == "BILL":
# #             if not invoice_number:
# #                 self.add_error(
# #                     "billing_invoice_number",
# #                     "Billing invoice number is required when Bill is selected.",
# #                 )
# #             if not invoice_date:
# #                 self.add_error(
# #                     "billing_invoice_date",
# #                     "Billing invoice date is required when Bill is selected.",
# #                 )
# #         elif billing_option == "UNBILLED":
# #             cleaned_data["billing_invoice_number"] = ""
# #             cleaned_data["billing_invoice_date"] = None

# #         return cleaned_data


# # # ============================================================
# # # DELIVERY ORDER - BILLING UPDATE FORM
# # # ============================================================

# # class DeliveryOrderBillingForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryOrder
# #         fields = ["billing_option", "billing_invoice_number", "billing_invoice_date"]
# #         widgets = {
# #             "billing_option": forms.Select(),
# #             "billing_invoice_number": forms.TextInput(
# #                 attrs={"placeholder": "Billing invoice number"}
# #             ),
# #             "billing_invoice_date": forms.DateInput(attrs={"type": "date"}),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["billing_invoice_number"].required = False
# #         self.fields["billing_invoice_date"].required = False

# #     def clean_billing_invoice_number(self):
# #         return (self.cleaned_data.get("billing_invoice_number") or "").strip()

# #     def clean(self):
# #         cleaned_data = super().clean()
# #         billing_option = cleaned_data.get("billing_option")
# #         invoice_number = cleaned_data.get("billing_invoice_number")
# #         invoice_date = cleaned_data.get("billing_invoice_date")

# #         if billing_option == "BILL":
# #             if not invoice_number:
# #                 self.add_error(
# #                     "billing_invoice_number",
# #                     "Billing invoice number is required when Bill is selected.",
# #                 )
# #             if not invoice_date:
# #                 self.add_error(
# #                     "billing_invoice_date",
# #                     "Billing invoice date is required when Bill is selected.",
# #                 )
# #         elif billing_option == "UNBILLED":
# #             cleaned_data["billing_invoice_number"] = ""
# #             cleaned_data["billing_invoice_date"] = None

# #         return cleaned_data


# # # ============================================================
# # # DELIVERY ORDER ITEM FORM
# # # ============================================================

# # class DeliveryOrderItemForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryOrderItem
# #         fields = [
# #             "product", "description", "quantity", "uom", "rate",
# #             "discount_percent", "gst_percent", "batch_lot_number", "remarks",
# #         ]
# #         widgets = {
# #             "product": forms.Select(),
# #             "description": forms.TextInput(attrs={"placeholder": "Product description"}),
# #             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
# #             "uom": forms.TextInput(attrs={"placeholder": "KG"}),
# #             "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
# #             "discount_percent": forms.NumberInput(
# #                 attrs={"min": "0", "max": "100", "step": "0.01"}
# #             ),
# #             "gst_percent": forms.NumberInput(
# #                 attrs={"min": "0", "max": "100", "step": "0.01"}
# #             ),
# #             "batch_lot_number": forms.TextInput(
# #                 attrs={"placeholder": "Batch / Lot Number"}
# #             ),
# #             "remarks": forms.TextInput(attrs={"placeholder": "Material remarks"}),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["product"].queryset = Product.objects.all().order_by("code")
# #         self.fields["uom"].initial = "KG"
# #         self.fields["discount_percent"].initial = MONEY_ZERO
# #         self.fields["gst_percent"].initial = Decimal("18.00")

# #     def clean_quantity(self):
# #         return validate_positive_quantity(
# #             self.cleaned_data.get("quantity"), "Delivery Order quantity"
# #         )

# #     def clean_discount_percent(self):
# #         return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

# #     def clean_gst_percent(self):
# #         return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")

# #     def clean_rate(self):
# #         return validate_nonnegative_amount(self.cleaned_data.get("rate"), "Rate")


# # DeliveryOrderItemFormSet = inlineformset_factory(
# #     DeliveryOrder, DeliveryOrderItem, form=DeliveryOrderItemForm,
# #     extra=1, can_delete=True,
# # )


# # # ============================================================
# # # DELIVERY ORDER - WAREHOUSE DISPATCH BATCH FORM (MULTI-LOT)
# # # ============================================================

# # class DeliveryOrderDispatchBatchForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryOrderDispatchBatch
# #         fields = ["batch_lot_number", "quantity", "remarks"]
# #         widgets = {
# #             "batch_lot_number": forms.TextInput(
# #                 attrs={"placeholder": "Batch / Lot Number"}
# #             ),
# #             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
# #             "remarks": forms.TextInput(attrs={"placeholder": "Remarks (optional)"}),
# #         }

# #     def clean_batch_lot_number(self):
# #         value = (self.cleaned_data.get("batch_lot_number") or "").strip()
# #         if not value:
# #             raise ValidationError("Batch / Lot number is required.")
# #         return value

# #     def clean_quantity(self):
# #         return validate_positive_quantity(
# #             self.cleaned_data.get("quantity"), "Batch quantity"
# #         )


# # DeliveryOrderDispatchBatchFormSet = inlineformset_factory(
# #     DeliveryOrderItem, DeliveryOrderDispatchBatch,
# #     form=DeliveryOrderDispatchBatchForm,
# #     extra=1, can_delete=True,
# # )


# # # ============================================================
# # # DELIVERY ORDER - WAREHOUSE DISPATCH FORM (HEADER)
# # # ============================================================

# # class DeliveryOrderDispatchForm(StyledModelForm):
# #     """
# #     Warehouse header dispatch information.
# #     Batch/lot numbers are handled per-item via
# #     DeliveryOrderDispatchBatchFormSet.
# #     """

# #     class Meta:
# #         model = DeliveryOrder
# #         fields = [
# #             "vehicle_number",
# #             "transporter_name",
# #             "transporter_mobile",
# #             "gr_number",
# #             "challan_number",
# #             "eway_bill_number",
# #             "freight_charges",
# #             "labour_charges",
# #             "invoice_number",
# #             "dispatch_remarks",
# #         ]
# #         widgets = {
# #             "vehicle_number": forms.TextInput(attrs={"placeholder": "Vehicle Number"}),
# #             "transporter_name": forms.TextInput(attrs={"placeholder": "Transporter Name"}),
# #             "transporter_mobile": forms.TextInput(attrs={"placeholder": "Transporter Mobile"}),
# #             "gr_number": forms.TextInput(attrs={"placeholder": "GR / LR Number"}),
# #             "challan_number": forms.TextInput(attrs={"placeholder": "Delivery Challan Number"}),
# #             "eway_bill_number": forms.TextInput(attrs={"placeholder": "E-Way Bill Number"}),
# #             "freight_charges": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
# #             "labour_charges": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
# #             "invoice_number": forms.TextInput(
# #                 attrs={"placeholder": "Warehouse dispatch invoice reference"}
# #             ),
# #             "dispatch_remarks": forms.Textarea(
# #                 attrs={"rows": 3, "placeholder": "Dispatch remarks"}
# #             ),
# #         }

# #     def clean_freight_charges(self):
# #         return validate_nonnegative_amount(
# #             self.cleaned_data.get("freight_charges"), "Freight charges"
# #         )

# #     def clean_labour_charges(self):
# #         return validate_nonnegative_amount(
# #             self.cleaned_data.get("labour_charges"), "Labour charges"
# #         )


# # # ============================================================
# # # DELIVERY ORDER - DOCUMENT CHECKLIST FORM
# # # ============================================================

# # class DeliveryOrderDocumentChecklistForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryOrder
# #         fields = [
# #             "document_invoice_received",
# #             "document_eway_bill_received",
# #             "document_freight_receipt_received",
# #             "document_delivery_challan_received",
# #             "document_gr_lr_received",
# #             "document_other_received",
# #         ]


# # # ============================================================
# # # DELIVERY ORDER - DOCUMENT UPLOAD FORM
# # # ============================================================

# # class DeliveryOrderDocumentForm(StyledModelForm):

# #     class Meta:
# #         model = DeliveryOrderDocument
# #         fields = ["document_type", "title", "file", "remarks"]
# #         widgets = {
# #             "document_type": forms.Select(),
# #             "title": forms.TextInput(attrs={"placeholder": "Document title"}),
# #             "file": forms.ClearableFileInput(),
# #             "remarks": forms.TextInput(attrs={"placeholder": "Document remarks"}),
# #         }

# #     def clean_file(self):
# #         uploaded_file = self.cleaned_data.get("file")
# #         if uploaded_file:
# #             max_size = 10 * 1024 * 1024
# #             if uploaded_file.size > max_size:
# #                 raise ValidationError("File size cannot exceed 10 MB.")
# #         return uploaded_file















# from decimal import Decimal

# from django import forms
# from django.core.exceptions import ValidationError
# from django.forms import inlineformset_factory

# from products.models import Product

# from .models import (
#     Customer,
#     SalesOrder,
#     SalesOrderItem,
#     DeliveryChallan,
#     DeliveryChallanItem,
#     SalesInvoice,
#     SalesInvoiceItem,
#     DeliveryOrder,
#     DeliveryOrderItem,
#     DeliveryOrderDispatchBatch,
#     DeliveryOrderDocument,
# )


# ZERO = Decimal("0.000")
# MONEY_ZERO = Decimal("0.00")
# HUNDRED = Decimal("100.00")


# # ============================================================
# # COMMON FORM STYLING
# # ============================================================

# FORM_CONTROL = "form-control"
# FORM_SELECT = "form-select"
# FORM_CHECK = "form-check-input"


# class StyledModelForm(forms.ModelForm):

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.apply_styles()

#     def apply_styles(self):
#         for name, field in self.fields.items():
#             widget = field.widget
#             if isinstance(widget, forms.CheckboxInput):
#                 widget.attrs["class"] = FORM_CHECK
#             elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
#                 widget.attrs["class"] = FORM_SELECT
#             elif isinstance(widget, forms.RadioSelect):
#                 widget.attrs["class"] = FORM_CHECK
#             else:
#                 widget.attrs["class"] = FORM_CONTROL

#             if isinstance(widget, forms.DateInput):
#                 widget.attrs.setdefault("type", "date")
#             if isinstance(widget, forms.NumberInput):
#                 widget.attrs.setdefault("step", "any")
#             if field.required:
#                 widget.attrs["required"] = "required"
#             widget.attrs.setdefault("autocomplete", "off")


# # ============================================================
# # VALIDATION HELPERS
# # ============================================================

# def validate_percentage(value, field_label):
#     if value is None:
#         return value
#     if value < Decimal("0") or value > HUNDRED:
#         raise ValidationError(f"{field_label} must be between 0 and 100.")
#     return value


# def validate_positive_quantity(value, field_label):
#     if value is None or value <= ZERO:
#         raise ValidationError(f"{field_label} must be greater than zero.")
#     return value


# def validate_nonnegative_amount(value, field_label):
#     if value is None:
#         return MONEY_ZERO
#     if value < MONEY_ZERO:
#         raise ValidationError(f"{field_label} cannot be negative.")
#     return value


# # ============================================================
# # CUSTOMER
# # ============================================================

# class CustomerForm(StyledModelForm):

#     class Meta:
#         model = Customer
#         fields = ["company_name"]
#         widgets = {
#             "company_name": forms.TextInput(attrs={"placeholder": "Enter customer company name"}),
#         }


# # ============================================================
# # SALES ORDER
# # ============================================================

# class SalesOrderForm(StyledModelForm):

#     class Meta:
#         model = SalesOrder
#         fields = [
#             "order_date", "customer", "warehouse", "customer_reference",
#             "expected_delivery_date", "tax_type", "remarks", "internal_notes",
#         ]
#         widgets = {
#             "order_date": forms.DateInput(attrs={"type": "date"}),
#             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
#             "customer_reference": forms.TextInput(attrs={"placeholder": "Customer PO / Reference Number"}),
#             "remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Order remarks"}),
#             "internal_notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Internal notes"}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")


# class SalesOrderItemForm(StyledModelForm):

#     class Meta:
#         model = SalesOrderItem
#         fields = ["product", "description", "quantity", "uom", "rate", "discount_percent", "gst_percent"]
#         widgets = {
#             "product": forms.Select(),
#             "description": forms.TextInput(attrs={"placeholder": "Product description"}),
#             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
#             "uom": forms.TextInput(attrs={"placeholder": "KG"}),
#             "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
#             "discount_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
#             "gst_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["product"].queryset = Product.objects.all().order_by("code")
#         self.fields["uom"].initial = "KG"
#         self.fields["discount_percent"].initial = MONEY_ZERO
#         self.fields["gst_percent"].initial = Decimal("18.00")

#     def clean_quantity(self):
#         return validate_positive_quantity(self.cleaned_data.get("quantity"), "Quantity")

#     def clean_discount_percent(self):
#         return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

#     def clean_gst_percent(self):
#         return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")


# SalesOrderItemFormSet = inlineformset_factory(
#     SalesOrder, SalesOrderItem, form=SalesOrderItemForm, extra=1, can_delete=True,
# )


# # ============================================================
# # DELIVERY CHALLAN
# # ============================================================

# class DeliveryChallanForm(StyledModelForm):

#     class Meta:
#         model = DeliveryChallan
#         fields = [
#             "challan_date", "sales_order", "customer", "warehouse",
#             "vehicle_number", "transporter_name", "transport_document_number", "dispatch_remarks",
#         ]
#         widgets = {
#             "challan_date": forms.DateInput(attrs={"type": "date"}),
#             "vehicle_number": forms.TextInput(attrs={"placeholder": "Vehicle number"}),
#             "transporter_name": forms.TextInput(attrs={"placeholder": "Transporter name"}),
#             "transport_document_number": forms.TextInput(attrs={"placeholder": "Transport document / LR number"}),
#             "dispatch_remarks": forms.Textarea(attrs={"rows": 3}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["sales_order"].queryset = (
#             SalesOrder.objects.filter(status__in=["APPROVED", "PARTIAL"])
#             .select_related("customer").order_by("-order_date", "-id")
#         )
#         self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")


# class DeliveryChallanItemForm(StyledModelForm):

#     class Meta:
#         model = DeliveryChallanItem
#         fields = ["sales_order_item", "product", "quantity", "uom", "batch_lot_number", "remarks"]
#         widgets = {
#             "sales_order_item": forms.Select(),
#             "product": forms.Select(),
#             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
#             "uom": forms.TextInput(),
#             "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
#             "remarks": forms.TextInput(),
#         }

#     def __init__(self, *args, **kwargs):
#         sales_order = kwargs.pop("sales_order", None)
#         super().__init__(*args, **kwargs)
#         self.fields["sales_order_item"].queryset = SalesOrderItem.objects.none()
#         self.fields["product"].queryset = Product.objects.all().order_by("code")

#         if sales_order:
#             self.fields["sales_order_item"].queryset = (
#                 SalesOrderItem.objects.filter(sales_order=sales_order)
#                 .select_related("product").order_by("id")
#             )
#         elif self.instance and self.instance.pk:
#             self.fields["sales_order_item"].queryset = (
#                 SalesOrderItem.objects.filter(
#                     sales_order=self.instance.sales_order_item.sales_order
#                 ).select_related("product").order_by("id")
#             )

#         self.fields["uom"].initial = "KG"

#     def clean(self):
#         cleaned_data = super().clean()
#         soi = cleaned_data.get("sales_order_item")
#         product = cleaned_data.get("product")
#         if soi and product and soi.product_id != product.pk:
#             self.add_error("product", "Selected product does not match the Sales Order item.")
#         return cleaned_data

#     def clean_quantity(self):
#         return validate_positive_quantity(self.cleaned_data.get("quantity"), "Dispatch quantity")


# DeliveryChallanItemFormSet = inlineformset_factory(
#     DeliveryChallan, DeliveryChallanItem, form=DeliveryChallanItemForm, extra=1, can_delete=True,
# )


# # ============================================================
# # SALES INVOICE
# # ============================================================

# class SalesInvoiceForm(StyledModelForm):

#     class Meta:
#         model = SalesInvoice
#         fields = ["invoice_date", "due_date", "sales_order", "delivery_challan", "customer", "remarks"]
#         widgets = {
#             "invoice_date": forms.DateInput(attrs={"type": "date"}),
#             "due_date": forms.DateInput(attrs={"type": "date"}),
#             "remarks": forms.Textarea(attrs={"rows": 3}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["sales_order"].queryset = (
#             SalesOrder.objects.filter(status__in=["APPROVED", "PARTIAL", "DELIVERED"])
#             .select_related("customer").order_by("-order_date", "-id")
#         )
#         self.fields["delivery_challan"].queryset = (
#             DeliveryChallan.objects.filter(status="DISPATCHED")
#             .select_related("sales_order", "customer").order_by("-challan_date", "-id")
#         )
#         self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")

#     def clean(self):
#         cleaned_data = super().clean()
#         so = cleaned_data.get("sales_order")
#         dc = cleaned_data.get("delivery_challan")
#         customer = cleaned_data.get("customer")

#         if so and customer and so.customer_id != customer.pk:
#             self.add_error("customer", "Customer must match the selected Sales Order.")
#         if dc and so:
#             if dc.sales_order_id != so.pk:
#                 self.add_error("delivery_challan", "Delivery Challan must belong to the selected Sales Order.")
#             if dc.status != "DISPATCHED":
#                 self.add_error("delivery_challan", "Only dispatched Delivery Challans can be invoiced.")
#         if dc and customer and dc.customer_id != customer.pk:
#             self.add_error("customer", "Customer must match the selected Delivery Challan.")
#         return cleaned_data


# class SalesInvoiceItemForm(StyledModelForm):

#     class Meta:
#         model = SalesInvoiceItem
#         fields = [
#             "sales_order_item", "product", "description", "quantity",
#             "uom", "rate", "discount_percent", "gst_percent",
#         ]
#         widgets = {
#             "sales_order_item": forms.Select(),
#             "product": forms.Select(),
#             "description": forms.TextInput(),
#             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
#             "uom": forms.TextInput(),
#             "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
#             "discount_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
#             "gst_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
#         }

#     def __init__(self, *args, **kwargs):
#         sales_order = kwargs.pop("sales_order", None)
#         super().__init__(*args, **kwargs)
#         self.fields["sales_order_item"].queryset = SalesOrderItem.objects.none()
#         self.fields["product"].queryset = Product.objects.all().order_by("code")

#         if sales_order:
#             self.fields["sales_order_item"].queryset = (
#                 SalesOrderItem.objects.filter(sales_order=sales_order)
#                 .select_related("product").order_by("id")
#             )
#         elif self.instance and self.instance.pk:
#             self.fields["sales_order_item"].queryset = (
#                 SalesOrderItem.objects.filter(
#                     sales_order=self.instance.sales_order_item.sales_order
#                 ).select_related("product").order_by("id")
#             )

#         self.fields["uom"].initial = "KG"
#         self.fields["discount_percent"].initial = MONEY_ZERO
#         self.fields["gst_percent"].initial = Decimal("18.00")

#     def clean(self):
#         cleaned_data = super().clean()
#         soi = cleaned_data.get("sales_order_item")
#         product = cleaned_data.get("product")
#         if soi and product and soi.product_id != product.pk:
#             self.add_error("product", "Selected product does not match the Sales Order item.")
#         return cleaned_data

#     def clean_quantity(self):
#         return validate_positive_quantity(self.cleaned_data.get("quantity"), "Invoice quantity")

#     def clean_discount_percent(self):
#         return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

#     def clean_gst_percent(self):
#         return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")


# SalesInvoiceItemFormSet = inlineformset_factory(
#     SalesInvoice, SalesInvoiceItem, form=SalesInvoiceItemForm, extra=1, can_delete=True,
# )


# # ============================================================
# # SALES PAYMENT
# # ============================================================

# class SalesPaymentForm(StyledModelForm):

#     class Meta:
#         model = SalesInvoice
#         fields = ["amount_received", "payment_remarks"]
#         widgets = {
#             "amount_received": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
#             "payment_remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Payment reference / remarks"}),
#         }

#     def clean_amount_received(self):
#         return validate_nonnegative_amount(self.cleaned_data.get("amount_received"), "Received amount")


# # ============================================================
# # DELIVERY ORDER — HEAD OFFICE
# # ============================================================

# class DeliveryOrderHeadOfficeForm(StyledModelForm):

#     class Meta:
#         model = DeliveryOrder
#         fields = [
#             "do_date", "customer", "warehouse", "customer_reference",
#             "expected_delivery_date", "tax_type", "remarks", "internal_notes",
#             "billing_option", "billing_invoice_number", "billing_invoice_date",
#         ]
#         widgets = {
#             "do_date": forms.DateInput(attrs={"type": "date"}),
#             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
#             "customer_reference": forms.TextInput(attrs={"placeholder": "Customer PO / Reference Number"}),
#             "remarks": forms.Textarea(attrs={"rows": 3}),
#             "internal_notes": forms.Textarea(attrs={"rows": 3}),
#             "billing_option": forms.Select(),
#             "billing_invoice_number": forms.TextInput(attrs={"placeholder": "Billing invoice number"}),
#             "billing_invoice_date": forms.DateInput(attrs={"type": "date"}),
#         }

#     def __init__(self, *args, user=None, **kwargs):
#         super().__init__(*args, **kwargs)
#         self._user = user
#         self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")
#         self.fields["billing_option"].initial = "UNBILLED"
#         self.fields["billing_invoice_number"].required = False
#         self.fields["billing_invoice_date"].required = False

#         if user is not None:
#             profile = getattr(user, "profile", None)
#             if profile and not profile.is_head_office and profile.role not in (
#                 "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER",
#             ):
#                 self.fields["warehouse"].choices = [(profile.location, profile.location)]
#                 self.fields["warehouse"].initial = profile.location
#                 self.fields["warehouse"].disabled = True

#     def clean_warehouse(self):
#         warehouse = self.cleaned_data.get("warehouse")
#         user = getattr(self, "_user", None)
#         if user and warehouse:
#             profile = getattr(user, "profile", None)
#             if profile and not profile.is_head_office:
#                 if not profile.can_access_warehouse(warehouse):
#                     raise ValidationError("You cannot assign this warehouse.")
#         return warehouse

#     def clean_billing_invoice_number(self):
#         return (self.cleaned_data.get("billing_invoice_number") or "").strip()

#     def clean(self):
#         cleaned_data = super().clean()
#         opt = cleaned_data.get("billing_option")
#         num = cleaned_data.get("billing_invoice_number")
#         date = cleaned_data.get("billing_invoice_date")
#         if opt == "BILL":
#             if not num:
#                 self.add_error("billing_invoice_number", "Billing invoice number is required when Bill is selected.")
#             if not date:
#                 self.add_error("billing_invoice_date", "Billing invoice date is required when Bill is selected.")
#         elif opt == "UNBILLED":
#             cleaned_data["billing_invoice_number"] = ""
#             cleaned_data["billing_invoice_date"] = None
#         return cleaned_data


# class DeliveryOrderBillingForm(StyledModelForm):

#     class Meta:
#         model = DeliveryOrder
#         fields = ["billing_option", "billing_invoice_number", "billing_invoice_date"]
#         widgets = {
#             "billing_option": forms.Select(),
#             "billing_invoice_number": forms.TextInput(attrs={"placeholder": "Billing invoice number"}),
#             "billing_invoice_date": forms.DateInput(attrs={"type": "date"}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["billing_invoice_number"].required = False
#         self.fields["billing_invoice_date"].required = False

#     def clean_billing_invoice_number(self):
#         return (self.cleaned_data.get("billing_invoice_number") or "").strip()

#     def clean(self):
#         cleaned_data = super().clean()
#         opt = cleaned_data.get("billing_option")
#         num = cleaned_data.get("billing_invoice_number")
#         date = cleaned_data.get("billing_invoice_date")
#         if opt == "BILL":
#             if not num:
#                 self.add_error("billing_invoice_number", "Billing invoice number is required when Bill is selected.")
#             if not date:
#                 self.add_error("billing_invoice_date", "Billing invoice date is required when Bill is selected.")
#         elif opt == "UNBILLED":
#             cleaned_data["billing_invoice_number"] = ""
#             cleaned_data["billing_invoice_date"] = None
#         return cleaned_data


# # ============================================================
# # DELIVERY ORDER ITEM
# # ============================================================

# class DeliveryOrderItemForm(StyledModelForm):

#     class Meta:
#         model = DeliveryOrderItem
#         fields = [
#             "product", "description", "quantity", "uom", "rate",
#             "discount_percent", "gst_percent", "batch_lot_number", "remarks",
#         ]
#         widgets = {
#             "product": forms.Select(),
#             "description": forms.TextInput(attrs={"placeholder": "Product description"}),
#             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
#             "uom": forms.TextInput(attrs={"placeholder": "KG"}),
#             "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
#             "discount_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
#             "gst_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
#             "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
#             "remarks": forms.TextInput(attrs={"placeholder": "Material remarks"}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["product"].queryset = Product.objects.all().order_by("code")
#         self.fields["uom"].initial = "KG"
#         self.fields["discount_percent"].initial = MONEY_ZERO
#         self.fields["gst_percent"].initial = Decimal("18.00")

#     def clean_quantity(self):
#         return validate_positive_quantity(self.cleaned_data.get("quantity"), "Delivery Order quantity")

#     def clean_discount_percent(self):
#         return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

#     def clean_gst_percent(self):
#         return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")

#     def clean_rate(self):
#         return validate_nonnegative_amount(self.cleaned_data.get("rate"), "Rate")


# DeliveryOrderItemFormSet = inlineformset_factory(
#     DeliveryOrder, DeliveryOrderItem, form=DeliveryOrderItemForm, extra=1, can_delete=True,
# )


# # ============================================================
# # DELIVERY ORDER — DISPATCH BATCH (MULTI-LOT)
# # ============================================================

# class DeliveryOrderDispatchBatchForm(StyledModelForm):

#     class Meta:
#         model = DeliveryOrderDispatchBatch
#         fields = ["batch_lot_number", "quantity", "remarks"]
#         widgets = {
#             "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
#             "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
#             "remarks": forms.TextInput(attrs={"placeholder": "Remarks (optional)"}),
#         }

#     def clean_batch_lot_number(self):
#         value = (self.cleaned_data.get("batch_lot_number") or "").strip()
#         if not value:
#             raise ValidationError("Batch / Lot number is required.")
#         return value

#     def clean_quantity(self):
#         return validate_positive_quantity(self.cleaned_data.get("quantity"), "Batch quantity")


# DeliveryOrderDispatchBatchFormSet = inlineformset_factory(
#     DeliveryOrderItem, DeliveryOrderDispatchBatch,
#     form=DeliveryOrderDispatchBatchForm, extra=1, can_delete=True,
# )


# # ============================================================
# # DELIVERY ORDER — DISPATCH HEADER
# # ============================================================

# class DeliveryOrderDispatchForm(StyledModelForm):
#     """
#     Warehouse header dispatch information.
#     Batch/lot numbers are handled per-item via
#     DeliveryOrderDispatchBatchFormSet.
#     """

#     class Meta:
#         model = DeliveryOrder
#         fields = [
#             "vehicle_number", "transporter_name", "transporter_mobile",
#             "gr_number", "challan_number", "eway_bill_number",
#             "freight_charges", "labour_charges", "invoice_number", "dispatch_remarks",
#         ]
#         widgets = {
#             "vehicle_number": forms.TextInput(attrs={"placeholder": "Vehicle Number"}),
#             "transporter_name": forms.TextInput(attrs={"placeholder": "Transporter Name"}),
#             "transporter_mobile": forms.TextInput(attrs={"placeholder": "Transporter Mobile"}),
#             "gr_number": forms.TextInput(attrs={"placeholder": "GR / LR Number"}),
#             "challan_number": forms.TextInput(attrs={"placeholder": "Delivery Challan Number"}),
#             "eway_bill_number": forms.TextInput(attrs={"placeholder": "E-Way Bill Number"}),
#             "freight_charges": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
#             "labour_charges": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
#             "invoice_number": forms.TextInput(attrs={"placeholder": "Warehouse dispatch invoice reference"}),
#             "dispatch_remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Dispatch remarks"}),
#         }

#     def clean_freight_charges(self):
#         return validate_nonnegative_amount(self.cleaned_data.get("freight_charges"), "Freight charges")

#     def clean_labour_charges(self):
#         return validate_nonnegative_amount(self.cleaned_data.get("labour_charges"), "Labour charges")


# # ============================================================
# # DELIVERY ORDER — DOCUMENT CHECKLIST
# # ============================================================

# class DeliveryOrderDocumentChecklistForm(StyledModelForm):

#     class Meta:
#         model = DeliveryOrder
#         fields = [
#             "document_invoice_received",
#             "document_eway_bill_received",
#             "document_freight_receipt_received",
#             "document_delivery_challan_received",
#             "document_gr_lr_received",
#             "document_other_received",
#         ]


# # ============================================================
# # DELIVERY ORDER — DOCUMENT UPLOAD
# # ============================================================

# class DeliveryOrderDocumentForm(StyledModelForm):

#     class Meta:
#         model = DeliveryOrderDocument
#         fields = ["document_type", "title", "file", "remarks"]
#         widgets = {
#             "document_type": forms.Select(),
#             "title": forms.TextInput(attrs={"placeholder": "Document title"}),
#             "file": forms.ClearableFileInput(),
#             "remarks": forms.TextInput(attrs={"placeholder": "Document remarks"}),
#         }

#     def clean_file(self):
#         uploaded_file = self.cleaned_data.get("file")
#         if uploaded_file and uploaded_file.size > 10 * 1024 * 1024:
#             raise ValidationError("File size cannot exceed 10 MB.")
#         return uploaded_file























from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.forms import inlineformset_factory

from products.models import Product

from .models import (
    Customer,
    SalesOrder,
    SalesOrderItem,
    DeliveryChallan,
    DeliveryChallanItem,
    SalesInvoice,
    SalesInvoiceItem,
    DeliveryOrder,
    DeliveryOrderItem,
    DeliveryOrderDispatchBatch,
    DeliveryOrderDocument,
)

ZERO = Decimal("0.000")
MONEY_ZERO = Decimal("0.00")
HUNDRED = Decimal("100.00")

# ============================================================
# COMMON FORM STYLING
# ============================================================

FORM_CONTROL = "form-control"
FORM_SELECT = "form-select"
FORM_CHECK = "form-check-input"


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()

    def apply_styles(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = FORM_CHECK
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs["class"] = FORM_SELECT
            elif isinstance(widget, forms.RadioSelect):
                widget.attrs["class"] = FORM_CHECK
            else:
                widget.attrs["class"] = FORM_CONTROL

            if isinstance(widget, forms.DateInput):
                widget.attrs.setdefault("type", "date")
            if isinstance(widget, forms.NumberInput):
                widget.attrs.setdefault("step", "any")
            if field.required:
                widget.attrs["required"] = "required"
            widget.attrs.setdefault("autocomplete", "off")


# ============================================================
# VALIDATION HELPERS
# ============================================================

def validate_percentage(value, field_label):
    if value is None:
        return value
    if value < Decimal("0") or value > HUNDRED:
        raise ValidationError(f"{field_label} must be between 0 and 100.")
    return value


def validate_positive_quantity(value, field_label):
    if value is None or value <= ZERO:
        raise ValidationError(f"{field_label} must be greater than zero.")
    return value


def validate_nonnegative_amount(value, field_label):
    if value is None:
        return MONEY_ZERO
    if value < MONEY_ZERO:
        raise ValidationError(f"{field_label} cannot be negative.")
    return value


# ============================================================
# CUSTOMER
# ============================================================

class CustomerForm(StyledModelForm):
    class Meta:
        model = Customer
        fields = ["company_name"]
        widgets = {
            "company_name": forms.TextInput(attrs={"placeholder": "Enter customer company name"}),
        }


# ============================================================
# SALES ORDER
# ============================================================

class SalesOrderForm(StyledModelForm):
    class Meta:
        model = SalesOrder
        fields = [
            "order_date", "customer", "warehouse", "customer_reference",
            "expected_delivery_date", "tax_type", "remarks", "internal_notes",
        ]
        widgets = {
            "order_date": forms.DateInput(attrs={"type": "date"}),
            "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
            "customer_reference": forms.TextInput(attrs={"placeholder": "Customer PO / Reference Number"}),
            "remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Order remarks"}),
            "internal_notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Internal notes"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")


class SalesOrderItemForm(StyledModelForm):
    class Meta:
        model = SalesOrderItem
        fields = ["product", "description", "quantity", "uom", "rate", "discount_percent", "gst_percent"]
        widgets = {
            "product": forms.Select(),
            "description": forms.TextInput(attrs={"placeholder": "Product description"}),
            "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
            "uom": forms.TextInput(attrs={"placeholder": "KG"}),
            "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "discount_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
            "gst_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.all().order_by("code")
        self.fields["uom"].initial = "KG"
        self.fields["discount_percent"].initial = MONEY_ZERO
        self.fields["gst_percent"].initial = Decimal("18.00")

    def clean_quantity(self):
        return validate_positive_quantity(self.cleaned_data.get("quantity"), "Quantity")

    def clean_discount_percent(self):
        return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

    def clean_gst_percent(self):
        return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")


SalesOrderItemFormSet = inlineformset_factory(
    SalesOrder, SalesOrderItem, form=SalesOrderItemForm, extra=1, can_delete=True,
)


# ============================================================
# DELIVERY CHALLAN
# ============================================================

class DeliveryChallanForm(StyledModelForm):
    class Meta:
        model = DeliveryChallan
        fields = [
            "challan_date", "sales_order", "customer", "warehouse",
            "vehicle_number", "transporter_name", "transport_document_number", "dispatch_remarks",
        ]
        widgets = {
            "challan_date": forms.DateInput(attrs={"type": "date"}),
            "vehicle_number": forms.TextInput(attrs={"placeholder": "Vehicle number"}),
            "transporter_name": forms.TextInput(attrs={"placeholder": "Transporter name"}),
            "transport_document_number": forms.TextInput(attrs={"placeholder": "Transport document / LR number"}),
            "dispatch_remarks": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sales_order"].queryset = (
            SalesOrder.objects.filter(status__in=["APPROVED", "PARTIAL"])
            .select_related("customer").order_by("-order_date", "-id")
        )
        self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")


class DeliveryChallanItemForm(StyledModelForm):
    class Meta:
        model = DeliveryChallanItem
        fields = ["sales_order_item", "product", "quantity", "uom", "batch_lot_number", "remarks"]
        widgets = {
            "sales_order_item": forms.Select(),
            "product": forms.Select(),
            "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
            "uom": forms.TextInput(),
            "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
            "remarks": forms.TextInput(),
        }

    def __init__(self, *args, **kwargs):
        sales_order = kwargs.pop("sales_order", None)
        super().__init__(*args, **kwargs)
        self.fields["sales_order_item"].queryset = SalesOrderItem.objects.none()
        self.fields["product"].queryset = Product.objects.all().order_by("code")

        if sales_order:
            self.fields["sales_order_item"].queryset = (
                SalesOrderItem.objects.filter(sales_order=sales_order)
                .select_related("product").order_by("id")
            )
        elif self.instance and self.instance.pk:
            self.fields["sales_order_item"].queryset = (
                SalesOrderItem.objects.filter(
                    sales_order=self.instance.sales_order_item.sales_order
                ).select_related("product").order_by("id")
            )

        self.fields["uom"].initial = "KG"

    def clean(self):
        cleaned_data = super().clean()
        soi = cleaned_data.get("sales_order_item")
        product = cleaned_data.get("product")
        if soi and product and soi.product_id != product.pk:
            self.add_error("product", "Selected product does not match the Sales Order item.")
        return cleaned_data

    def clean_quantity(self):
        return validate_positive_quantity(self.cleaned_data.get("quantity"), "Dispatch quantity")


DeliveryChallanItemFormSet = inlineformset_factory(
    DeliveryChallan, DeliveryChallanItem, form=DeliveryChallanItemForm, extra=1, can_delete=True,
)


# ============================================================
# SALES INVOICE
# ============================================================

class SalesInvoiceForm(StyledModelForm):
    class Meta:
        model = SalesInvoice
        fields = ["invoice_date", "due_date", "sales_order", "delivery_challan", "customer", "remarks"]
        widgets = {
            "invoice_date": forms.DateInput(attrs={"type": "date"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "remarks": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sales_order"].queryset = (
            SalesOrder.objects.filter(status__in=["APPROVED", "PARTIAL", "DELIVERED"])
            .select_related("customer").order_by("-order_date", "-id")
        )
        self.fields["delivery_challan"].queryset = (
            DeliveryChallan.objects.filter(status="DISPATCHED")
            .select_related("sales_order", "customer").order_by("-challan_date", "-id")
        )
        self.fields["customer"].queryset = Customer.objects.filter(status="ACTIVE").order_by("company_name")

    def clean(self):
        cleaned_data = super().clean()
        so = cleaned_data.get("sales_order")
        dc = cleaned_data.get("delivery_challan")
        customer = cleaned_data.get("customer")

        if so and customer and so.customer_id != customer.pk:
            self.add_error("customer", "Customer must match the selected Sales Order.")
        if dc and so:
            if dc.sales_order_id != so.pk:
                self.add_error("delivery_challan", "Delivery Challan must belong to the selected Sales Order.")
            if dc.status != "DISPATCHED":
                self.add_error("delivery_challan", "Only dispatched Delivery Challans can be invoiced.")
        if dc and customer and dc.customer_id != customer.pk:
            self.add_error("customer", "Customer must match the selected Delivery Challan.")
        return cleaned_data


class SalesInvoiceItemForm(StyledModelForm):
    class Meta:
        model = SalesInvoiceItem
        fields = [
            "sales_order_item", "product", "description", "quantity",
            "uom", "rate", "discount_percent", "gst_percent",
        ]
        widgets = {
            "sales_order_item": forms.Select(),
            "product": forms.Select(),
            "description": forms.TextInput(),
            "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
            "uom": forms.TextInput(),
            "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "discount_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
            "gst_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        sales_order = kwargs.pop("sales_order", None)
        super().__init__(*args, **kwargs)
        self.fields["sales_order_item"].queryset = SalesOrderItem.objects.none()
        self.fields["product"].queryset = Product.objects.all().order_by("code")

        if sales_order:
            self.fields["sales_order_item"].queryset = (
                SalesOrderItem.objects.filter(sales_order=sales_order)
                .select_related("product").order_by("id")
            )
        elif self.instance and self.instance.pk:
            self.fields["sales_order_item"].queryset = (
                SalesOrderItem.objects.filter(
                    sales_order=self.instance.sales_order_item.sales_order
                ).select_related("product").order_by("id")
            )

        self.fields["uom"].initial = "KG"
        self.fields["discount_percent"].initial = MONEY_ZERO
        self.fields["gst_percent"].initial = Decimal("18.00")

    def clean(self):
        cleaned_data = super().clean()
        soi = cleaned_data.get("sales_order_item")
        product = cleaned_data.get("product")
        if soi and product and soi.product_id != product.pk:
            self.add_error("product", "Selected product does not match the Sales Order item.")
        return cleaned_data

    def clean_quantity(self):
        return validate_positive_quantity(self.cleaned_data.get("quantity"), "Invoice quantity")

    def clean_discount_percent(self):
        return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

    def clean_gst_percent(self):
        return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")


SalesInvoiceItemFormSet = inlineformset_factory(
    SalesInvoice, SalesInvoiceItem, form=SalesInvoiceItemForm, extra=1, can_delete=True,
)


# ============================================================
# SALES PAYMENT
# ============================================================

class SalesPaymentForm(StyledModelForm):
    class Meta:
        model = SalesInvoice
        fields = ["amount_received", "payment_remarks"]
        widgets = {
            "amount_received": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "payment_remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Payment reference / remarks"}),
        }

    def clean_amount_received(self):
        return validate_nonnegative_amount(self.cleaned_data.get("amount_received"), "Received amount")


# ============================================================
# DELIVERY ORDER — HEAD OFFICE (CUSTOMER TEXT INPUT FIXED)
# ============================================================

class DeliveryOrderHeadOfficeForm(StyledModelForm):
    customer_name = forms.CharField(
        max_length=200,
        label="Customer",
        widget=forms.TextInput(attrs={
            "class": FORM_CONTROL,
            "placeholder": "Enter customer company name",
            "autocomplete": "off",
        })
    )

    class Meta:
        model = DeliveryOrder
        fields = [
            "do_date", "warehouse", "customer_reference",
            "expected_delivery_date", "tax_type", "remarks", "internal_notes",
            "billing_option", "billing_invoice_number", "billing_invoice_date",
        ]
        widgets = {
            "do_date": forms.DateInput(attrs={"type": "date"}),
            "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
            "customer_reference": forms.TextInput(attrs={"placeholder": "Customer PO / Reference Number"}),
            "remarks": forms.Textarea(attrs={"rows": 3}),
            "internal_notes": forms.Textarea(attrs={"rows": 3}),
            "billing_option": forms.Select(),
            "billing_invoice_number": forms.TextInput(attrs={"placeholder": "Billing invoice number"}),
            "billing_invoice_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._user = user
        self.fields["billing_option"].initial = "UNBILLED"
        self.fields["billing_invoice_number"].required = False
        self.fields["billing_invoice_date"].required = False

        if self.instance and self.instance.pk:
            self.fields["customer_name"].initial = self.instance.customer.company_name

        if user is not None:
            profile = getattr(user, "profile", None)
            if profile and not profile.is_head_office and profile.role not in (
                "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER",
            ):
                self.fields["warehouse"].choices = [(profile.location, profile.location)]
                self.fields["warehouse"].initial = profile.location
                self.fields["warehouse"].disabled = True

    def clean_warehouse(self):
        warehouse = self.cleaned_data.get("warehouse")
        user = getattr(self, "_user", None)
        if user and warehouse:
            profile = getattr(user, "profile", None)
            if profile and not profile.is_head_office:
                if not profile.can_access_warehouse(warehouse):
                    raise ValidationError("You cannot assign this warehouse.")
        return warehouse

    def clean_billing_invoice_number(self):
        return (self.cleaned_data.get("billing_invoice_number") or "").strip()

    def clean(self):
        cleaned_data = super().clean()
        opt = cleaned_data.get("billing_option")
        num = cleaned_data.get("billing_invoice_number")
        date = cleaned_data.get("billing_invoice_date")
        if opt == "BILL":
            if not num:
                self.add_error("billing_invoice_number", "Billing invoice number is required when Bill is selected.")
            if not date:
                self.add_error("billing_invoice_date", "Billing invoice date is required when Bill is selected.")
        elif opt == "UNBILLED":
            cleaned_data["billing_invoice_number"] = ""
            cleaned_data["billing_invoice_date"] = None
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        customer_name = self.cleaned_data.get("customer_name", "").strip()

        if customer_name:
            customer = Customer.objects.filter(company_name__iexact=customer_name).first()
            if not customer:
                # Generate unique customer code to prevent IntegrityError
                codes = Customer.objects.filter(
                    customer_code__startswith="AVG-CUS-"
                ).values_list("customer_code", flat=True)
                highest_number = 0
                for code in codes:
                    try:
                        highest_number = max(highest_number, int(code.split("-")[-1]))
                    except (ValueError, IndexError):
                        continue
                new_code = f"AVG-CUS-{highest_number + 1:05d}"

                customer = Customer.objects.create(
                    company_name=customer_name,
                    customer_code=new_code,
                    status="ACTIVE",
                )
            instance.customer = customer

        if commit:
            instance.save()
        return instance


class DeliveryOrderBillingForm(StyledModelForm):
    class Meta:
        model = DeliveryOrder
        fields = ["billing_option", "billing_invoice_number", "billing_invoice_date"]
        widgets = {
            "billing_option": forms.Select(),
            "billing_invoice_number": forms.TextInput(attrs={"placeholder": "Billing invoice number"}),
            "billing_invoice_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["billing_invoice_number"].required = False
        self.fields["billing_invoice_date"].required = False

    def clean_billing_invoice_number(self):
        return (self.cleaned_data.get("billing_invoice_number") or "").strip()

    def clean(self):
        cleaned_data = super().clean()
        opt = cleaned_data.get("billing_option")
        num = cleaned_data.get("billing_invoice_number")
        date = cleaned_data.get("billing_invoice_date")
        if opt == "BILL":
            if not num:
                self.add_error("billing_invoice_number", "Billing invoice number is required when Bill is selected.")
            if not date:
                self.add_error("billing_invoice_date", "Billing invoice date is required when Bill is selected.")
        elif opt == "UNBILLED":
            cleaned_data["billing_invoice_number"] = ""
            cleaned_data["billing_invoice_date"] = None
        return cleaned_data


# ============================================================
# DELIVERY ORDER ITEM
# ============================================================

class DeliveryOrderItemForm(StyledModelForm):
    class Meta:
        model = DeliveryOrderItem
        fields = [
            "product", "description", "quantity", "uom", "rate",
            "discount_percent", "gst_percent", "batch_lot_number", "remarks",
        ]
        widgets = {
            "product": forms.Select(),
            "description": forms.TextInput(attrs={"placeholder": "Product description"}),
            "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
            "uom": forms.TextInput(attrs={"placeholder": "KG"}),
            "rate": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "discount_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
            "gst_percent": forms.NumberInput(attrs={"min": "0", "max": "100", "step": "0.01"}),
            "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
            "remarks": forms.TextInput(attrs={"placeholder": "Material remarks"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.all().order_by("code")
        self.fields["uom"].initial = "KG"
        self.fields["discount_percent"].initial = MONEY_ZERO
        self.fields["gst_percent"].initial = Decimal("18.00")

    def clean_quantity(self):
        return validate_positive_quantity(self.cleaned_data.get("quantity"), "Delivery Order quantity")

    def clean_discount_percent(self):
        return validate_percentage(self.cleaned_data.get("discount_percent"), "Discount")

    def clean_gst_percent(self):
        return validate_percentage(self.cleaned_data.get("gst_percent"), "GST")

    def clean_rate(self):
        return validate_nonnegative_amount(self.cleaned_data.get("rate"), "Rate")


DeliveryOrderItemFormSet = inlineformset_factory(
    DeliveryOrder, DeliveryOrderItem, form=DeliveryOrderItemForm, extra=1, can_delete=True,
)


# ============================================================
# DELIVERY ORDER — DISPATCH BATCH (MULTI-LOT)
# ============================================================

class DeliveryOrderDispatchBatchForm(StyledModelForm):
    class Meta:
        model = DeliveryOrderDispatchBatch
        fields = ["batch_lot_number", "quantity", "remarks"]
        widgets = {
            "batch_lot_number": forms.TextInput(attrs={"placeholder": "Batch / Lot Number"}),
            "quantity": forms.NumberInput(attrs={"min": "0.001", "step": "0.001"}),
            "remarks": forms.TextInput(attrs={"placeholder": "Remarks (optional)"}),
        }

    def clean_batch_lot_number(self):
        value = (self.cleaned_data.get("batch_lot_number") or "").strip()
        if not value:
            raise ValidationError("Batch / Lot number is required.")
        return value

    def clean_quantity(self):
        return validate_positive_quantity(self.cleaned_data.get("quantity"), "Batch quantity")


DeliveryOrderDispatchBatchFormSet = inlineformset_factory(
    DeliveryOrderItem, DeliveryOrderDispatchBatch,
    form=DeliveryOrderDispatchBatchForm, extra=1, can_delete=True,
)


# ============================================================
# DELIVERY ORDER — DISPATCH HEADER
# ============================================================

class DeliveryOrderDispatchForm(StyledModelForm):
    class Meta:
        model = DeliveryOrder
        fields = [
            "vehicle_number", "transporter_name", "transporter_mobile",
            "gr_number", "challan_number", "eway_bill_number",
            "freight_charges", "labour_charges", "invoice_number", "dispatch_remarks",
        ]
        widgets = {
            "vehicle_number": forms.TextInput(attrs={"placeholder": "Vehicle Number"}),
            "transporter_name": forms.TextInput(attrs={"placeholder": "Transporter Name"}),
            "transporter_mobile": forms.TextInput(attrs={"placeholder": "Transporter Mobile"}),
            "gr_number": forms.TextInput(attrs={"placeholder": "GR / LR Number"}),
            "challan_number": forms.TextInput(attrs={"placeholder": "Delivery Challan Number"}),
            "eway_bill_number": forms.TextInput(attrs={"placeholder": "E-Way Bill Number"}),
            "freight_charges": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "labour_charges": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "invoice_number": forms.TextInput(attrs={"placeholder": "Warehouse dispatch invoice reference"}),
            "dispatch_remarks": forms.Textarea(attrs={"rows": 3, "placeholder": "Dispatch remarks"}),
        }

    def clean_freight_charges(self):
        return validate_nonnegative_amount(self.cleaned_data.get("freight_charges"), "Freight charges")

    def clean_labour_charges(self):
        return validate_nonnegative_amount(self.cleaned_data.get("labour_charges"), "Labour charges")


# ============================================================
# DELIVERY ORDER — DOCUMENT CHECKLIST
# ============================================================

class DeliveryOrderDocumentChecklistForm(StyledModelForm):
    class Meta:
        model = DeliveryOrder
        fields = [
            "document_invoice_received",
            "document_eway_bill_received",
            "document_freight_receipt_received",
            "document_delivery_challan_received",
            "document_gr_lr_received",
            "document_other_received",
        ]


# ============================================================
# DELIVERY ORDER — DOCUMENT UPLOAD
# ============================================================

class DeliveryOrderDocumentForm(StyledModelForm):
    class Meta:
        model = DeliveryOrderDocument
        fields = ["document_type", "title", "file", "remarks"]
        widgets = {
            "document_type": forms.Select(),
            "title": forms.TextInput(attrs={"placeholder": "Document title"}),
            "file": forms.ClearableFileInput(),
            "remarks": forms.TextInput(attrs={"placeholder": "Document remarks"}),
        }

    def clean_file(self):
        uploaded_file = self.cleaned_data.get("file")
        if uploaded_file and uploaded_file.size > 10 * 1024 * 1024:
            raise ValidationError("File size cannot exceed 10 MB.")
        return uploaded_file