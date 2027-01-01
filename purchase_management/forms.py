

# # # from decimal import Decimal
# # # from uuid import uuid4

# # # from django import forms
# # # from django.core.exceptions import ValidationError
# # # from django.db import IntegrityError
# # # from django.db.models import Q
# # # from django.forms import inlineformset_factory, BaseInlineFormSet

# # # from products.models import Product

# # # from .models import (
# # #     Supplier, GoodsReceipt, GoodsReceiptItem,
# # #     PurchaseOrder, PurchaseOrderItem,
# # # )


# # # ZERO = Decimal("0.000")


# # # def style_form(form):
# # #     for field in form.fields.values():
# # #         widget = field.widget
# # #         existing_class = widget.attrs.get("class", "")
# # #         if isinstance(widget, (forms.CheckboxInput,
# # #                                forms.CheckboxSelectMultiple)):
# # #             widget.attrs["class"] = f"{existing_class} check-control".strip()
# # #         else:
# # #             widget.attrs["class"] = f"{existing_class} form-control".strip()
# # #         if field.required:
# # #             widget.attrs["required"] = "required"


# # # # ============================================================
# # # # SUPPLIER FORM
# # # # ============================================================

# # # class SupplierForm(forms.ModelForm):
# # #     class Meta:
# # #         model = Supplier
# # #         fields = ["name"]
# # #         widgets = {
# # #             "name": forms.TextInput(attrs={
# # #                 "placeholder": "Enter supplier name",
# # #                 "autocomplete": "off",
# # #             }),
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         super().__init__(*args, **kwargs)
# # #         style_form(self)

# # #     def clean_name(self):
# # #         name = (self.cleaned_data.get("name") or "").strip()
# # #         if not name:
# # #             raise ValidationError("Supplier name is required.")
# # #         duplicate = Supplier.objects.filter(name__iexact=name)
# # #         if self.instance.pk:
# # #             duplicate = duplicate.exclude(pk=self.instance.pk)
# # #         if duplicate.exists():
# # #             raise ValidationError(
# # #                 "A supplier with this name already exists."
# # #             )
# # #         return name

# # #     def save(self, commit=True):
# # #         supplier = super().save(commit=False)
# # #         if not supplier.supplier_code:
# # #             supplier.supplier_code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# # #         if commit:
# # #             supplier.save()
# # #             self.save_m2m()
# # #         return supplier


# # # # ============================================================
# # # # PURCHASE ORDER FORMS
# # # # po_number is ALWAYS required from the user (never auto-generated)
# # # # ============================================================

# # # class PurchaseOrderForm(forms.ModelForm):
# # #     supplier_name = forms.CharField(
# # #         max_length=180, required=True, label="Supplier Name",
# # #         widget=forms.TextInput(attrs={
# # #             "placeholder": "Enter supplier name",
# # #             "autocomplete": "off",
# # #         }),
# # #     )

# # #     class Meta:
# # #         model = PurchaseOrder
# # #         fields = [
# # #             "po_number", "po_date", "warehouse",
# # #             "expected_delivery_date", "remarks", "status",
# # #         ]
# # #         widgets = {
# # #             "po_number": forms.TextInput(attrs={
# # #                 "placeholder": "Enter PO number (e.g. PO-2026-001)",
# # #                 "autocomplete": "off",
# # #             }),
# # #             "po_date": forms.DateInput(attrs={"type": "date"}),
# # #             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
# # #             "remarks": forms.Textarea(attrs={"rows": 2}),
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         super().__init__(*args, **kwargs)

# # #         # Pre-fill supplier_name on edit
# # #         if self.instance and self.instance.pk and self.instance.supplier_id:
# # #             self.fields["supplier_name"].initial = self.instance.supplier.name

# # #         # PO number is ALWAYS required from the user
# # #         self.fields["po_number"].required = True

# # #         style_form(self)

# # #     def clean_po_number(self):
# # #         po_number = (self.cleaned_data.get("po_number") or "").strip()

# # #         if not po_number:
# # #             raise ValidationError("PO number is required.")

# # #         # Case-insensitive uniqueness check
# # #         qs = PurchaseOrder.objects.filter(po_number__iexact=po_number)
# # #         if self.instance and self.instance.pk:
# # #             qs = qs.exclude(pk=self.instance.pk)

# # #         if qs.exists():
# # #             existing = qs.first()
# # #             raise ValidationError(
# # #                 f"PO number '{po_number}' already exists "
# # #                 f"(used by {existing.po_number}). "
# # #                 "Please enter a different PO number."
# # #             )

# # #         return po_number

# # #     def clean_supplier_name(self):
# # #         name = (self.cleaned_data.get("supplier_name") or "").strip()
# # #         if not name:
# # #             raise ValidationError("Supplier name is required.")
# # #         return name

# # #     def save(self, commit=True):
# # #         po = super().save(commit=False)
# # #         supplier_name = self.cleaned_data.get("supplier_name", "").strip()
# # #         supplier = Supplier.objects.filter(name__iexact=supplier_name).first()

# # #         if supplier is None:
# # #             for _ in range(5):
# # #                 code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# # #                 try:
# # #                     supplier = Supplier.objects.create(
# # #                         supplier_code=code, name=supplier_name,
# # #                         is_active=True,
# # #                     )
# # #                     break
# # #                 except IntegrityError:
# # #                     continue
# # #             else:
# # #                 raise ValidationError(
# # #                     "Could not generate a unique supplier code."
# # #                 )
# # #         elif not supplier.is_active:
# # #             raise ValidationError(
# # #                 f"Supplier '{supplier_name}' is inactive."
# # #             )

# # #         po.supplier = supplier
# # #         if commit:
# # #             po.save()
# # #             self.save_m2m()
# # #         return po


# # # class PurchaseOrderItemForm(forms.ModelForm):
# # #     class Meta:
# # #         model = PurchaseOrderItem
# # #         fields = [
# # #             "product", "grade", "quantity", "uom", "price", "remarks",
# # #         ]
# # #         widgets = {
# # #             "quantity": forms.NumberInput(
# # #                 attrs={"step": "0.001", "min": "0.001"}
# # #             ),
# # #             "price": forms.NumberInput(
# # #                 attrs={"step": "0.01", "min": "0"}
# # #             ),
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         super().__init__(*args, **kwargs)
# # #         self.fields["product"].queryset = Product.objects.order_by("code")
# # #         style_form(self)


# # # PurchaseOrderItemFormSet = inlineformset_factory(
# # #     PurchaseOrder, PurchaseOrderItem, form=PurchaseOrderItemForm,
# # #     extra=1, can_delete=True, min_num=1, validate_min=True,
# # # )


# # # # ============================================================
# # # # GRN HEADER FORM
# # # # ============================================================

# # # class GoodsReceiptForm(forms.ModelForm):
# # #     BILLING_CHOICES = [("UNBILLED", "Unbilled"), ("BILL", "Bill")]

# # #     supplier_name = forms.CharField(
# # #         max_length=180, required=True, label="Supplier Name",
# # #         widget=forms.TextInput(attrs={
# # #             "placeholder": "Enter supplier name",
# # #             "autocomplete": "off",
# # #         }),
# # #     )
# # #     billing_option = forms.ChoiceField(
# # #         choices=BILLING_CHOICES, initial="UNBILLED", required=True,
# # #         label="Billing Status",
# # #         widget=forms.Select(attrs={"class": "billing-option"}),
# # #     )
# # #     invoice_number = forms.CharField(
# # #         required=False, max_length=100, label="Invoice Number",
# # #         widget=forms.TextInput(
# # #             attrs={"placeholder": "Enter supplier invoice number"}
# # #         ),
# # #     )
# # #     invoice_date = forms.DateField(
# # #         required=False, label="Invoice Date",
# # #         widget=forms.DateInput(attrs={"type": "date"}),
# # #     )

# # #     class Meta:
# # #         model = GoodsReceipt
# # #         fields = [
# # #             "grn_date", "po_number", "po_date", "warehouse",
# # #             "invoice_received", "eway_bill_received", "gr_received",
# # #             "coa_received", "remarks", "received_by", "designation",
# # #             "signature_name",
# # #         ]
# # #         widgets = {
# # #             "grn_date": forms.DateInput(attrs={"type": "date"}),
# # #             "po_date": forms.DateInput(attrs={"type": "date"}),
# # #             "remarks": forms.Textarea(attrs={"rows": 3}),
# # #             "received_by": forms.TextInput(
# # #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# # #             ),
# # #             "designation": forms.TextInput(
# # #                 attrs={"placeholder": "e.g. Store Manager"}
# # #             ),
# # #             "signature_name": forms.TextInput(
# # #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# # #             ),
# # #         }
# # #         labels = {
# # #             "grn_date": "GRN Date",
# # #             "po_number": "Purchase Order Number",
# # #             "po_date": "Purchase Order Date",
# # #             "warehouse": "Receiving Warehouse",
# # #             "invoice_received": "Invoice Received",
# # #             "eway_bill_received": "E-Way Bill Received",
# # #             "gr_received": "GR Received",
# # #             "coa_received": "COA Received",
# # #             "received_by": "Received By",
# # #             "designation": "Designation",
# # #             "signature_name": "Signature Name",
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         user = kwargs.pop("user", None)
# # #         super().__init__(*args, **kwargs)
# # #         if self.instance.pk and self.instance.supplier_id:
# # #             self.fields["supplier_name"].initial = self.instance.supplier.name
# # #         if user and user.is_authenticated and not self.instance.pk:
# # #             full_name = user.get_full_name().strip() or user.get_username()
# # #             if not self.initial.get("received_by"):
# # #                 self.initial["received_by"] = full_name
# # #             if not self.initial.get("signature_name"):
# # #                 self.initial["signature_name"] = full_name
# # #             designation = getattr(user, "designation", "") or ""
# # #             if designation and not self.initial.get("designation"):
# # #                 self.initial["designation"] = designation
# # #         style_form(self)

# # #     def clean_supplier_name(self):
# # #         name = (self.cleaned_data.get("supplier_name") or "").strip()
# # #         if not name:
# # #             raise ValidationError("Supplier name is required.")
# # #         return name

# # #     def clean_invoice_number(self):
# # #         return (self.cleaned_data.get("invoice_number") or "").strip()

# # #     def clean(self):
# # #         cleaned = super().clean()
# # #         billing_option = cleaned.get("billing_option")
# # #         invoice_number = (cleaned.get("invoice_number") or "").strip()
# # #         invoice_date = cleaned.get("invoice_date")
# # #         if billing_option == "BILL":
# # #             if not invoice_number:
# # #                 self.add_error(
# # #                     "invoice_number",
# # #                     "Invoice number is required when Bill is selected.",
# # #                 )
# # #             if not invoice_date:
# # #                 self.add_error(
# # #                     "invoice_date",
# # #                     "Invoice date is required when Bill is selected.",
# # #                 )
# # #         elif billing_option == "UNBILLED":
# # #             cleaned["invoice_number"] = ""
# # #             cleaned["invoice_date"] = None
# # #         return cleaned

# # #     def _create_supplier(self, supplier_name):
# # #         for _ in range(5):
# # #             code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# # #             try:
# # #                 return Supplier.objects.create(
# # #                     supplier_code=code, name=supplier_name, is_active=True,
# # #                 )
# # #             except IntegrityError:
# # #                 continue
# # #         raise ValidationError("Could not generate a unique supplier code.")

# # #     def save(self, commit=True):
# # #         grn = super().save(commit=False)
# # #         supplier_name = self.cleaned_data.get("supplier_name", "").strip()
# # #         supplier = Supplier.objects.filter(name__iexact=supplier_name).first()
# # #         if supplier is None:
# # #             supplier = self._create_supplier(supplier_name)
# # #         elif not supplier.is_active:
# # #             raise ValidationError(
# # #                 f"Supplier '{supplier_name}' is inactive."
# # #             )
# # #         grn.supplier = supplier
# # #         if commit:
# # #             grn.save()
# # #             self.save_m2m()
# # #         return grn


# # # # ============================================================
# # # # GRN TRANSPORT FORM
# # # # ============================================================

# # # class GoodsReceiptTransportForm(forms.ModelForm):
# # #     class Meta:
# # #         model = GoodsReceipt
# # #         fields = [
# # #             "grn_date", "invoice_received", "eway_bill_received",
# # #             "gr_received", "coa_received", "remarks",
# # #             "received_by", "designation", "signature_name",
# # #             "collection_mode", "vehicle_number", "transporter_name",
# # #             "transporter_mobile", "eway_bill_number",
# # #             "supplier_invoice_number", "freight_cost", "labour_charge",
# # #         ]
# # #         widgets = {
# # #             "grn_date": forms.DateInput(attrs={"type": "date"}),
# # #             "remarks": forms.Textarea(attrs={"rows": 2}),
# # #             "received_by": forms.TextInput(
# # #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# # #             ),
# # #             "designation": forms.TextInput(
# # #                 attrs={"placeholder": "e.g. Store Manager"}
# # #             ),
# # #             "signature_name": forms.TextInput(
# # #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# # #             ),
# # #             "freight_cost": forms.NumberInput(
# # #                 attrs={"step": "0.01", "min": "0"}
# # #             ),
# # #             "labour_charge": forms.NumberInput(
# # #                 attrs={"step": "0.01", "min": "0"}
# # #             ),
# # #         }
# # #         labels = {
# # #             "grn_date": "GRN Date",
# # #             "invoice_received": "Invoice Received",
# # #             "eway_bill_received": "E-Way Bill Received",
# # #             "gr_received": "GR Received",
# # #             "coa_received": "COA Received",
# # #             "remarks": "Remarks",
# # #             "received_by": "Received By",
# # #             "designation": "Designation",
# # #             "signature_name": "Signature Name",
# # #             "collection_mode": "Collection Mode",
# # #             "vehicle_number": "Vehicle Number",
# # #             "transporter_name": "Transporter Name",
# # #             "transporter_mobile": "Transporter Mobile",
# # #             "eway_bill_number": "E-Way Bill Number",
# # #             "supplier_invoice_number": "Supplier Invoice Number",
# # #             "freight_cost": "Freight Cost (₹)",
# # #             "labour_charge": "Labour Charge (₹)",
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         user = kwargs.pop("user", None)
# # #         super().__init__(*args, **kwargs)
# # #         if user and user.is_authenticated and not self.instance.pk:
# # #             full_name = user.get_full_name().strip() or user.get_username()
# # #             self.initial.setdefault("received_by", full_name)
# # #             self.initial.setdefault("signature_name", full_name)
# # #             designation = getattr(user, "designation", "") or ""
# # #             if designation:
# # #                 self.initial.setdefault("designation", designation)
# # #         style_form(self)


# # # # ============================================================
# # # # GRN ITEM FORM
# # # # ============================================================

# # # class GoodsReceiptItemForm(forms.ModelForm):
# # #     class Meta:
# # #         model = GoodsReceiptItem
# # #         fields = [
# # #             "po_item", "product", "grade", "batch_lot_number", "rate",
# # #             "received_quantity", "accepted_quantity",
# # #             "rejected_quantity", "deviation_quantity",
# # #             "material_status", "remarks",
# # #         ]
# # #         widgets = {
# # #             "batch_lot_number": forms.TextInput(
# # #                 attrs={"placeholder": "Enter batch / lot number"}
# # #             ),
# # #             "rate": forms.NumberInput(attrs={
# # #                 "step": "0.01", "min": "0",
# # #                 "placeholder": "Rate", "class": "rate-input",
# # #             }),
# # #             "received_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001", "min": "0.001",
# # #                 "placeholder": "Received Qty", "class": "received-qty",
# # #             }),
# # #             "accepted_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001", "min": "0",
# # #                 "placeholder": "Accepted Qty", "class": "accepted-qty",
# # #             }),
# # #             "rejected_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001", "min": "0",
# # #                 "placeholder": "Rejected Qty", "class": "rejected-qty",
# # #             }),
# # #             "deviation_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001", "min": "0",
# # #                 "placeholder": "Deviation Qty", "class": "deviation-qty",
# # #             }),
# # #             "material_status": forms.HiddenInput(),
# # #             "remarks": forms.Textarea(
# # #                 attrs={"rows": 2, "placeholder": "Material remarks"}
# # #             ),
# # #         }
# # #         labels = {
# # #             "po_item": "PO Item",
# # #             "product": "Material",
# # #             "grade": "Grade",
# # #             "batch_lot_number": "Batch / Lot Number",
# # #             "rate": "Rate (₹)",
# # #             "received_quantity": "Received Qty",
# # #             "accepted_quantity": "Accepted Qty",
# # #             "rejected_quantity": "Rejected Qty",
# # #             "deviation_quantity": "Deviation Qty",
# # #             "material_status": "Material Status",
# # #             "remarks": "Remarks",
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         product_q = kwargs.pop("product_q", "")
# # #         purchase_order = kwargs.pop("purchase_order", None)
# # #         super().__init__(*args, **kwargs)
# # #         self._purchase_order = purchase_order

# # #         products = Product.objects.all().order_by("code")
# # #         if product_q:
# # #             products = products.filter(
# # #                 Q(code__icontains=product_q)
# # #                 | Q(name__icontains=product_q)
# # #             )
# # #         if self.instance and self.instance.product_id:
# # #             selected_product = Product.objects.filter(
# # #                 pk=self.instance.product_id
# # #             )
# # #             products = selected_product | products
# # #         self.fields["product"].queryset = (
# # #             products.distinct().order_by("code")
# # #         )
# # #         self.fields["product"].empty_label = "Select Material"
# # #         self.fields["product"].required = True

# # #         po_items = PurchaseOrderItem.objects.select_related(
# # #             "purchase_order", "product",
# # #         )
# # #         if purchase_order is not None:
# # #             po_items = po_items.filter(purchase_order=purchase_order)
# # #         if self.instance and self.instance.po_item_id:
# # #             po_items = po_items | PurchaseOrderItem.objects.filter(
# # #                 pk=self.instance.po_item_id
# # #             ).select_related("purchase_order", "product")
# # #         self.fields["po_item"].queryset = (
# # #             po_items.distinct().order_by("id")
# # #         )
# # #         self.fields["po_item"].required = False
# # #         self.fields["po_item"].empty_label = "— Optional —"
# # #         style_form(self)

# # #     def clean(self):
# # #         cleaned = super().clean()
# # #         received = cleaned.get("received_quantity")
# # #         if received is None:
# # #             return cleaned

# # #         accepted = cleaned.get("accepted_quantity") or ZERO
# # #         rejected = cleaned.get("rejected_quantity") or ZERO
# # #         deviation = cleaned.get("deviation_quantity") or ZERO
# # #         rate = cleaned.get("rate")

# # #         if rate is not None and rate < Decimal("0.00"):
# # #             self.add_error("rate", "Rate cannot be negative.")
# # #             return cleaned

# # #         quantities = (accepted, rejected, deviation)
# # #         if received <= ZERO:
# # #             self.add_error(
# # #                 "received_quantity",
# # #                 "Received quantity must be greater than zero.",
# # #             )
# # #             return cleaned
# # #         if any(value < ZERO for value in quantities):
# # #             for field_name, value in (
# # #                 ("accepted_quantity", accepted),
# # #                 ("rejected_quantity", rejected),
# # #                 ("deviation_quantity", deviation),
# # #             ):
# # #                 if value < ZERO:
# # #                     self.add_error(field_name, "Quantity cannot be negative.")
# # #             return cleaned

# # #         if accepted + rejected + deviation != received:
# # #             self.add_error(
# # #                 "received_quantity",
# # #                 "Accepted + rejected + deviation must equal received quantity.",
# # #             )
# # #             return cleaned

# # #         po_item = cleaned.get("po_item")
# # #         product = cleaned.get("product")
# # #         if po_item:
# # #             if product and po_item.product_id != product.pk:
# # #                 self.add_error(
# # #                     "product",
# # #                     "Selected material does not match the PO item.",
# # #                 )
# # #                 return cleaned
# # #             pending = po_item.pending_quantity
# # #             if (self.instance and self.instance.pk
# # #                     and self.instance.po_item_id == po_item.pk):
# # #                 pending += self.instance.received_quantity or ZERO
# # #             if received > pending:
# # #                 self.add_error(
# # #                     "received_quantity",
# # #                     f"Cannot receive more than pending PO quantity "
# # #                     f"({pending}).",
# # #                 )
# # #                 return cleaned

# # #         if accepted == received:
# # #             cleaned["material_status"] = "ACCEPTED"
# # #         elif rejected == received:
# # #             cleaned["material_status"] = "REJECTED"
# # #         elif deviation == received:
# # #             cleaned["material_status"] = "DEVIATION"
# # #         else:
# # #             cleaned["material_status"] = "PARTIAL"
# # #         return cleaned


# # # class BaseGoodsReceiptItemFormSet(BaseInlineFormSet):
# # #     def clean(self):
# # #         super().clean()
# # #         if any(self.errors):
# # #             return
# # #         valid_items = 0
# # #         seen_po_items = {}
# # #         for form in self.forms:
# # #             if not hasattr(form, "cleaned_data"):
# # #                 continue
# # #             data = form.cleaned_data
# # #             if not data or data.get("DELETE"):
# # #                 continue
# # #             product = data.get("product")
# # #             received = data.get("received_quantity")
# # #             po_item = data.get("po_item")
# # #             if not product and received is None:
# # #                 continue
# # #             if not product:
# # #                 raise ValidationError(
# # #                     "Select a material for every entered row."
# # #                 )
# # #             if received is None:
# # #                 raise ValidationError(
# # #                     "Enter received quantity for every material."
# # #                 )
# # #             if po_item:
# # #                 if po_item.pk in seen_po_items:
# # #                     raise ValidationError(
# # #                         f"PO item '{po_item}' selected more than once."
# # #                     )
# # #                 seen_po_items[po_item.pk] = form
# # #             valid_items += 1
# # #         if valid_items == 0:
# # #             raise ValidationError(
# # #                 "Add at least one valid material to the GRN."
# # #             )


# # # GoodsReceiptItemFormSet = inlineformset_factory(
# # #     parent_model=GoodsReceipt, model=GoodsReceiptItem,
# # #     form=GoodsReceiptItemForm, formset=BaseGoodsReceiptItemFormSet,
# # #     extra=1, can_delete=True,
# # # )


# # # # ============================================================
# # # # BILLING UPDATE FORM
# # # # ============================================================

# # # class BillingUpdateForm(forms.ModelForm):
# # #     class Meta:
# # #         model = GoodsReceiptItem
# # #         fields = [
# # #             "billing_option", "billed_quantity",
# # #             "invoice_number", "invoice_date",
# # #         ]
# # #         widgets = {
# # #             "billing_option": forms.Select(attrs={"class": "billing-option"}),
# # #             "billed_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001", "min": "0",
# # #                 "placeholder": "Billed Qty",
# # #             }),
# # #             "invoice_number": forms.TextInput(
# # #                 attrs={"placeholder": "Invoice number"}
# # #             ),
# # #             "invoice_date": forms.DateInput(attrs={"type": "date"}),
# # #         }
# # #         labels = {
# # #             "billing_option": "Billing Option",
# # #             "billed_quantity": "Billed Quantity",
# # #             "invoice_number": "Invoice Number",
# # #             "invoice_date": "Invoice Date",
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         super().__init__(*args, **kwargs)
# # #         self.fields["billing_option"].required = True
# # #         style_form(self)

# # #     def clean_billed_quantity(self):
# # #         billed = self.cleaned_data.get("billed_quantity")
# # #         if billed is None:
# # #             return ZERO
# # #         if billed < ZERO:
# # #             raise ValidationError("Billed quantity cannot be negative.")
# # #         if (self.instance and self.instance.pk
# # #                 and billed > self.instance.received_quantity):
# # #             raise ValidationError(
# # #                 "Billed quantity cannot exceed received quantity "
# # #                 f"({self.instance.received_quantity})."
# # #             )
# # #         return billed

# # #     def clean(self):
# # #         cleaned = super().clean()
# # #         billing_option = cleaned.get("billing_option")
# # #         billed = cleaned.get("billed_quantity") or ZERO
# # #         invoice_number = (cleaned.get("invoice_number") or "").strip()
# # #         invoice_date = cleaned.get("invoice_date")

# # #         if billing_option == "UNBILLED":
# # #             if billed > ZERO:
# # #                 self.add_error(
# # #                     "billed_quantity",
# # #                     "Billed quantity must be zero when Unbilled is selected.",
# # #                 )
# # #             cleaned["invoice_number"] = ""
# # #             cleaned["invoice_date"] = None
# # #         elif billing_option == "BILL":
# # #             if billed <= ZERO:
# # #                 self.add_error(
# # #                     "billed_quantity",
# # #                     "Enter a billed quantity greater than zero.",
# # #                 )
# # #             if not invoice_number:
# # #                 self.add_error(
# # #                     "invoice_number", "Invoice number is required.",
# # #                 )
# # #             if not invoice_date:
# # #                 self.add_error(
# # #                     "invoice_date", "Invoice date is required.",
# # #                 )
# # #         return cleaned

# # #     def save(self, commit=True):
# # #         item = super().save(commit=False)
# # #         if not commit:
# # #             return item
# # #         if item.receipt.status != "COMPLETED":
# # #             raise ValidationError(
# # #                 "Billing updates through this form are allowed "
# # #                 "only for completed GRNs."
# # #             )
# # #         item.save(update_fields=[
# # #             "billing_option", "billed_quantity",
# # #             "invoice_number", "invoice_date",
# # #         ])
# # #         return item













# # from decimal import Decimal
# # from uuid import uuid4

# # from django import forms
# # from django.core.exceptions import ValidationError
# # from django.db import IntegrityError
# # from django.db.models import Q, Sum
# # from django.forms import inlineformset_factory, BaseInlineFormSet

# # from products.models import Product

# # from .models import (
# #     Supplier, GoodsReceipt, GoodsReceiptItem,
# #     PurchaseOrder, PurchaseOrderItem,
# # )


# # ZERO = Decimal("0.000")


# # def style_form(form):
# #     for field in form.fields.values():
# #         widget = field.widget
# #         existing_class = widget.attrs.get("class", "")
# #         if isinstance(widget, (forms.CheckboxInput,
# #                                forms.CheckboxSelectMultiple)):
# #             widget.attrs["class"] = f"{existing_class} check-control".strip()
# #         else:
# #             widget.attrs["class"] = f"{existing_class} form-control".strip()
# #         if field.required:
# #             widget.attrs["required"] = "required"


# # # ============================================================
# # # SUPPLIER FORM
# # # ============================================================

# # class SupplierForm(forms.ModelForm):
# #     class Meta:
# #         model = Supplier
# #         fields = ["name"]
# #         widgets = {
# #             "name": forms.TextInput(attrs={
# #                 "placeholder": "Enter supplier name",
# #                 "autocomplete": "off",
# #             }),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         style_form(self)

# #     def clean_name(self):
# #         name = (self.cleaned_data.get("name") or "").strip()
# #         if not name:
# #             raise ValidationError("Supplier name is required.")
# #         duplicate = Supplier.objects.filter(name__iexact=name)
# #         if self.instance.pk:
# #             duplicate = duplicate.exclude(pk=self.instance.pk)
# #         if duplicate.exists():
# #             raise ValidationError(
# #                 "A supplier with this name already exists."
# #             )
# #         return name

# #     def save(self, commit=True):
# #         supplier = super().save(commit=False)
# #         if not supplier.supplier_code:
# #             supplier.supplier_code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# #         if commit:
# #             supplier.save()
# #             self.save_m2m()
# #         return supplier


# # # ============================================================
# # # PURCHASE ORDER FORMS
# # # po_number is ALWAYS required from the user (never auto-generated)
# # # ============================================================

# # class PurchaseOrderForm(forms.ModelForm):
# #     supplier_name = forms.CharField(
# #         max_length=180, required=True, label="Supplier Name",
# #         widget=forms.TextInput(attrs={
# #             "placeholder": "Enter supplier name",
# #             "autocomplete": "off",
# #         }),
# #     )

# #     class Meta:
# #         model = PurchaseOrder
# #         fields = [
# #             "po_number", "po_date", "warehouse",
# #             "expected_delivery_date", "remarks", "status",
# #         ]
# #         widgets = {
# #             "po_number": forms.TextInput(attrs={
# #                 "placeholder": "Enter PO number (e.g. PO-2026-001)",
# #                 "autocomplete": "off",
# #             }),
# #             "po_date": forms.DateInput(attrs={"type": "date"}),
# #             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
# #             "remarks": forms.Textarea(attrs={"rows": 2}),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         if self.instance and self.instance.pk and self.instance.supplier_id:
# #             self.fields["supplier_name"].initial = self.instance.supplier.name
# #         self.fields["po_number"].required = True
# #         style_form(self)

# #     def clean_po_number(self):
# #         po_number = (self.cleaned_data.get("po_number") or "").strip()
# #         if not po_number:
# #             raise ValidationError("PO number is required.")
# #         qs = PurchaseOrder.objects.filter(po_number__iexact=po_number)
# #         if self.instance and self.instance.pk:
# #             qs = qs.exclude(pk=self.instance.pk)
# #         if qs.exists():
# #             existing = qs.first()
# #             raise ValidationError(
# #                 f"PO number '{po_number}' already exists "
# #                 f"(used by {existing.po_number}). "
# #                 "Please enter a different PO number."
# #             )
# #         return po_number

# #     def clean_supplier_name(self):
# #         name = (self.cleaned_data.get("supplier_name") or "").strip()
# #         if not name:
# #             raise ValidationError("Supplier name is required.")
# #         return name

# #     def save(self, commit=True):
# #         po = super().save(commit=False)
# #         supplier_name = self.cleaned_data.get("supplier_name", "").strip()
# #         supplier = Supplier.objects.filter(name__iexact=supplier_name).first()

# #         if supplier is None:
# #             for _ in range(5):
# #                 code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# #                 try:
# #                     supplier = Supplier.objects.create(
# #                         supplier_code=code, name=supplier_name,
# #                         is_active=True,
# #                     )
# #                     break
# #                 except IntegrityError:
# #                     continue
# #             else:
# #                 raise ValidationError(
# #                     "Could not generate a unique supplier code."
# #                 )
# #         elif not supplier.is_active:
# #             raise ValidationError(
# #                 f"Supplier '{supplier_name}' is inactive."
# #             )

# #         po.supplier = supplier
# #         if commit:
# #             po.save()
# #             self.save_m2m()
# #         return po


# # class PurchaseOrderItemForm(forms.ModelForm):
# #     class Meta:
# #         model = PurchaseOrderItem
# #         fields = [
# #             "product", "grade", "quantity", "uom", "price", "remarks",
# #         ]
# #         widgets = {
# #             "quantity": forms.NumberInput(
# #                 attrs={"step": "0.001", "min": "0.001"}
# #             ),
# #             "price": forms.NumberInput(
# #                 attrs={"step": "0.01", "min": "0"}
# #             ),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["product"].queryset = Product.objects.order_by("code")
# #         style_form(self)


# # PurchaseOrderItemFormSet = inlineformset_factory(
# #     PurchaseOrder, PurchaseOrderItem, form=PurchaseOrderItemForm,
# #     extra=1, can_delete=True, min_num=1, validate_min=True,
# # )


# # # ============================================================
# # # GRN HEADER FORM (used for standalone GRN flow — kept for compatibility)
# # # ============================================================

# # class GoodsReceiptForm(forms.ModelForm):
# #     BILLING_CHOICES = [("UNBILLED", "Unbilled"), ("BILL", "Bill")]

# #     supplier_name = forms.CharField(
# #         max_length=180, required=True, label="Supplier Name",
# #         widget=forms.TextInput(attrs={
# #             "placeholder": "Enter supplier name",
# #             "autocomplete": "off",
# #         }),
# #     )
# #     billing_option = forms.ChoiceField(
# #         choices=BILLING_CHOICES, initial="UNBILLED", required=True,
# #         label="Billing Status",
# #         widget=forms.Select(attrs={"class": "billing-option"}),
# #     )
# #     invoice_number = forms.CharField(
# #         required=False, max_length=100, label="Invoice Number",
# #         widget=forms.TextInput(
# #             attrs={"placeholder": "Enter supplier invoice number"}
# #         ),
# #     )
# #     invoice_date = forms.DateField(
# #         required=False, label="Invoice Date",
# #         widget=forms.DateInput(attrs={"type": "date"}),
# #     )

# #     class Meta:
# #         model = GoodsReceipt
# #         fields = [
# #             "grn_date", "po_number", "po_date", "warehouse",
# #             "invoice_received", "eway_bill_received", "gr_received",
# #             "coa_received", "remarks", "received_by", "designation",
# #             "signature_name",
# #         ]
# #         widgets = {
# #             "grn_date": forms.DateInput(attrs={"type": "date"}),
# #             "po_date": forms.DateInput(attrs={"type": "date"}),
# #             "remarks": forms.Textarea(attrs={"rows": 3}),
# #             "received_by": forms.TextInput(
# #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# #             ),
# #             "designation": forms.TextInput(
# #                 attrs={"placeholder": "e.g. Store Manager"}
# #             ),
# #             "signature_name": forms.TextInput(
# #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# #             ),
# #         }
# #         labels = {
# #             "grn_date": "GRN Date",
# #             "po_number": "Purchase Order Number",
# #             "po_date": "Purchase Order Date",
# #             "warehouse": "Receiving Warehouse",
# #             "invoice_received": "Invoice Received",
# #             "eway_bill_received": "E-Way Bill Received",
# #             "gr_received": "GR Received",
# #             "coa_received": "COA Received",
# #             "received_by": "Received By",
# #             "designation": "Designation",
# #             "signature_name": "Signature Name",
# #         }

# #     def __init__(self, *args, **kwargs):
# #         user = kwargs.pop("user", None)
# #         super().__init__(*args, **kwargs)
# #         if self.instance.pk and self.instance.supplier_id:
# #             self.fields["supplier_name"].initial = self.instance.supplier.name
# #         if user and user.is_authenticated and not self.instance.pk:
# #             full_name = user.get_full_name().strip() or user.get_username()
# #             if not self.initial.get("received_by"):
# #                 self.initial["received_by"] = full_name
# #             if not self.initial.get("signature_name"):
# #                 self.initial["signature_name"] = full_name
# #             designation = getattr(user, "designation", "") or ""
# #             if designation and not self.initial.get("designation"):
# #                 self.initial["designation"] = designation
# #         style_form(self)

# #     def clean_supplier_name(self):
# #         name = (self.cleaned_data.get("supplier_name") or "").strip()
# #         if not name:
# #             raise ValidationError("Supplier name is required.")
# #         return name

# #     def clean_invoice_number(self):
# #         return (self.cleaned_data.get("invoice_number") or "").strip()

# #     def clean(self):
# #         cleaned = super().clean()
# #         billing_option = cleaned.get("billing_option")
# #         invoice_number = (cleaned.get("invoice_number") or "").strip()
# #         invoice_date = cleaned.get("invoice_date")
# #         if billing_option == "BILL":
# #             if not invoice_number:
# #                 self.add_error(
# #                     "invoice_number",
# #                     "Invoice number is required when Bill is selected.",
# #                 )
# #             if not invoice_date:
# #                 self.add_error(
# #                     "invoice_date",
# #                     "Invoice date is required when Bill is selected.",
# #                 )
# #         elif billing_option == "UNBILLED":
# #             cleaned["invoice_number"] = ""
# #             cleaned["invoice_date"] = None
# #         return cleaned

# #     def _create_supplier(self, supplier_name):
# #         for _ in range(5):
# #             code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
# #             try:
# #                 return Supplier.objects.create(
# #                     supplier_code=code, name=supplier_name, is_active=True,
# #                 )
# #             except IntegrityError:
# #                 continue
# #         raise ValidationError("Could not generate a unique supplier code.")

# #     def save(self, commit=True):
# #         grn = super().save(commit=False)
# #         supplier_name = self.cleaned_data.get("supplier_name", "").strip()
# #         supplier = Supplier.objects.filter(name__iexact=supplier_name).first()
# #         if supplier is None:
# #             supplier = self._create_supplier(supplier_name)
# #         elif not supplier.is_active:
# #             raise ValidationError(
# #                 f"Supplier '{supplier_name}' is inactive."
# #             )
# #         grn.supplier = supplier
# #         if commit:
# #             grn.save()
# #             self.save_m2m()
# #         return grn


# # # ============================================================
# # # GRN TRANSPORT FORM (warehouse receiving header)
# # # ============================================================

# # class GoodsReceiptTransportForm(forms.ModelForm):
# #     class Meta:
# #         model = GoodsReceipt
# #         fields = [
# #             "grn_date", "invoice_received", "eway_bill_received",
# #             "gr_received", "coa_received", "remarks",
# #             "received_by", "designation", "signature_name",
# #             "collection_mode", "vehicle_number", "transporter_name",
# #             "transporter_mobile", "eway_bill_number",
# #             "supplier_invoice_number", "freight_cost", "labour_charge",
# #         ]
# #         widgets = {
# #             "grn_date": forms.DateInput(attrs={"type": "date"}),
# #             "remarks": forms.Textarea(attrs={"rows": 2}),
# #             "received_by": forms.TextInput(
# #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# #             ),
# #             "designation": forms.TextInput(
# #                 attrs={"placeholder": "e.g. Store Manager"}
# #             ),
# #             "signature_name": forms.TextInput(
# #                 attrs={"placeholder": "Auto-filled from logged-in user"}
# #             ),
# #             "freight_cost": forms.NumberInput(
# #                 attrs={"step": "0.01", "min": "0"}
# #             ),
# #             "labour_charge": forms.NumberInput(
# #                 attrs={"step": "0.01", "min": "0"}
# #             ),
# #         }
# #         labels = {
# #             "grn_date": "GRN Date",
# #             "invoice_received": "Invoice Received",
# #             "eway_bill_received": "E-Way Bill Received",
# #             "gr_received": "GR Received",
# #             "coa_received": "COA Received",
# #             "remarks": "Remarks",
# #             "received_by": "Received By",
# #             "designation": "Designation",
# #             "signature_name": "Signature Name",
# #             "collection_mode": "Collection Mode",
# #             "vehicle_number": "Vehicle Number",
# #             "transporter_name": "Transporter Name",
# #             "transporter_mobile": "Transporter Mobile",
# #             "eway_bill_number": "E-Way Bill Number",
# #             "supplier_invoice_number": "Supplier Invoice Number",
# #             "freight_cost": "Freight Cost (₹)",
# #             "labour_charge": "Labour Charge (₹)",
# #         }

# #     def __init__(self, *args, **kwargs):
# #         user = kwargs.pop("user", None)
# #         super().__init__(*args, **kwargs)
# #         if user and user.is_authenticated and not self.instance.pk:
# #             full_name = user.get_full_name().strip() or user.get_username()
# #             self.initial.setdefault("received_by", full_name)
# #             self.initial.setdefault("signature_name", full_name)
# #             designation = getattr(user, "designation", "") or ""
# #             if designation:
# #                 self.initial.setdefault("designation", designation)
# #         style_form(self)


# # # ============================================================
# # # MULTI-BATCH RECEIVING — one formset per PO item
# # # (dispatch-style: one product → many batch/lot rows)
# # # ============================================================

# # class GoodsReceiptBatchForm(forms.ModelForm):
# #     """One batch/lot row inside a per-product formset."""
# #     class Meta:
# #         model = GoodsReceiptItem
# #         fields = ["batch_lot_number", "received_quantity", "remarks"]
# #         widgets = {
# #             "batch_lot_number": forms.TextInput(attrs={
# #                 "placeholder": "Batch / lot number",
# #                 "class": "form-control form-control-sm",
# #             }),
# #             "received_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001",
# #                 "min": "0.001",
# #                 "placeholder": "Qty",
# #                 "class": "form-control form-control-sm batch-qty",
# #             }),
# #             "remarks": forms.TextInput(attrs={
# #                 "placeholder": "Remarks",
# #                 "class": "form-control form-control-sm",
# #             }),
# #         }
# #         labels = {
# #             "batch_lot_number": "Batch / Lot No.",
# #             "received_quantity": "Qty",
# #             "remarks": "Remarks",
# #         }

# #     def __init__(self, *args, **kwargs):
# #         self.po_item = kwargs.pop("po_item", None)
# #         super().__init__(*args, **kwargs)

# #     def clean_received_quantity(self):
# #         qty = self.cleaned_data.get("received_quantity")
# #         if qty is None or qty <= ZERO:
# #             raise ValidationError("Quantity must be greater than zero.")
# #         return qty

# #     def clean_batch_lot_number(self):
# #         value = (self.cleaned_data.get("batch_lot_number") or "").strip()
# #         return value


# # class BaseBatchFormSet(BaseInlineFormSet):
# #     """
# #     Validates that:
# #       - Every non-deleted row has both a batch/lot number and quantity > 0.
# #       - The sum of all batch quantities does not exceed the PO item's
# #         pending quantity (or the already-received + pending when editing).
# #       - At least one valid batch row exists.
# #     """
# #     def clean(self):
# #         super().clean()
# #         if any(self.errors):
# #             return

# #         po_item = getattr(self, "po_item", None)
# #         total = ZERO
# #         valid_rows = 0

# #         for form in self.forms:
# #             if not hasattr(form, "cleaned_data"):
# #                 continue
# #             data = form.cleaned_data
# #             if not data or data.get("DELETE"):
# #                 continue

# #             qty = data.get("received_quantity")
# #             batch = (data.get("batch_lot_number") or "").strip()

# #             if qty is None and not batch:
# #                 # skip untouched trailing rows
# #                 continue
# #             if qty is None:
# #                 raise ValidationError(
# #                     "Enter a quantity for every batch row."
# #                 )
# #             if not batch:
# #                 raise ValidationError(
# #                     "Enter a batch / lot number for every batch row."
# #                 )
# #             total += qty or ZERO
# #             valid_rows += 1

# #         if valid_rows == 0:
# #             raise ValidationError(
# #                 "Add at least one batch to receive this product."
# #             )

# #         if po_item is not None:
# #             max_allowed = po_item.pending_quantity
# #             # If the formset is editing existing rows (i.e. this batch was
# #             # already counted in received_quantity), add that back so the
# #             # user can edit without the form thinking they're over the limit.
# #             if self.instance and self.instance.pk:
# #                 already = (
# #                     GoodsReceiptItem.objects
# #                     .filter(receipt=self.instance, po_item=po_item)
# #                     .aggregate(t=Sum("received_quantity"))["t"]
# #                     or ZERO
# #                 )
# #                 max_allowed += already

# #             if total > max_allowed:
# #                 raise ValidationError(
# #                     f"Total batch quantity ({total}) exceeds "
# #                     f"pending PO quantity ({max_allowed})."
# #                 )


# # def make_batch_formset(grn, po_item, data=None, prefix=None):
# #     """
# #     Build a formset for the given GRN + PO item.
# #     Prefix defaults to  'batches_<po_item_id>'.
# #     """
# #     if prefix is None:
# #         prefix = f"batches_{po_item.pk}"

# #     existing_qs = (
# #         GoodsReceiptItem.objects
# #         .filter(receipt=grn, po_item=po_item)
# #         .order_by("id")
# #     )

# #     FormSet = inlineformset_factory(
# #         parent_model=GoodsReceipt,
# #         model=GoodsReceiptItem,
# #         form=GoodsReceiptBatchForm,
# #         formset=BaseBatchFormSet,
# #         extra=0,
# #         can_delete=True,
# #     )

# #     fs = FormSet(
# #         data,
# #         instance=grn,
# #         queryset=existing_qs,
# #         prefix=prefix,
# #     )

# #     fs.po_item = po_item

# #     # Attach product + po_item to every form — these won't be shown in the UI
# #     # but need to be saved on each row.
# #     for form in fs.forms:
# #         form.instance.product = po_item.product
# #         form.instance.po_item = po_item
# #         form.po_item = po_item

# #     fs.empty_form.instance.product = po_item.product
# #     fs.empty_form.instance.po_item = po_item

# #     return fs


# # # ============================================================
# # # GRN MATERIAL ITEM FORM (legacy flat formset — kept for compatibility)
# # # ============================================================

# # class GoodsReceiptItemForm(forms.ModelForm):
# #     class Meta:
# #         model = GoodsReceiptItem
# #         fields = [
# #             "po_item", "product", "grade", "batch_lot_number", "rate",
# #             "received_quantity", "accepted_quantity",
# #             "rejected_quantity", "deviation_quantity",
# #             "material_status", "remarks",
# #         ]
# #         widgets = {
# #             "batch_lot_number": forms.TextInput(
# #                 attrs={"placeholder": "Enter batch / lot number"}
# #             ),
# #             "rate": forms.NumberInput(attrs={
# #                 "step": "0.01", "min": "0",
# #                 "placeholder": "Rate", "class": "rate-input",
# #             }),
# #             "received_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0.001",
# #                 "placeholder": "Received Qty", "class": "received-qty",
# #             }),
# #             "accepted_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #                 "placeholder": "Accepted Qty", "class": "accepted-qty",
# #             }),
# #             "rejected_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #                 "placeholder": "Rejected Qty", "class": "rejected-qty",
# #             }),
# #             "deviation_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #                 "placeholder": "Deviation Qty", "class": "deviation-qty",
# #             }),
# #             "material_status": forms.HiddenInput(),
# #             "remarks": forms.Textarea(
# #                 attrs={"rows": 2, "placeholder": "Material remarks"}
# #             ),
# #         }
# #         labels = {
# #             "po_item": "PO Item",
# #             "product": "Material",
# #             "grade": "Grade",
# #             "batch_lot_number": "Batch / Lot Number",
# #             "rate": "Rate (₹)",
# #             "received_quantity": "Received Qty",
# #             "accepted_quantity": "Accepted Qty",
# #             "rejected_quantity": "Rejected Qty",
# #             "deviation_quantity": "Deviation Qty",
# #             "material_status": "Material Status",
# #             "remarks": "Remarks",
# #         }

# #     def __init__(self, *args, **kwargs):
# #         product_q = kwargs.pop("product_q", "")
# #         purchase_order = kwargs.pop("purchase_order", None)
# #         super().__init__(*args, **kwargs)
# #         self._purchase_order = purchase_order

# #         products = Product.objects.all().order_by("code")
# #         if product_q:
# #             products = products.filter(
# #                 Q(code__icontains=product_q) | Q(name__icontains=product_q)
# #             )
# #         if self.instance and self.instance.product_id:
# #             selected_product = Product.objects.filter(
# #                 pk=self.instance.product_id
# #             )
# #             products = selected_product | products
# #         self.fields["product"].queryset = (
# #             products.distinct().order_by("code")
# #         )
# #         self.fields["product"].empty_label = "Select Material"
# #         self.fields["product"].required = True

# #         po_items = PurchaseOrderItem.objects.select_related(
# #             "purchase_order", "product",
# #         )
# #         if purchase_order is not None:
# #             po_items = po_items.filter(purchase_order=purchase_order)
# #         if self.instance and self.instance.po_item_id:
# #             po_items = po_items | PurchaseOrderItem.objects.filter(
# #                 pk=self.instance.po_item_id
# #             ).select_related("purchase_order", "product")
# #         self.fields["po_item"].queryset = (
# #             po_items.distinct().order_by("id")
# #         )
# #         self.fields["po_item"].required = False
# #         self.fields["po_item"].empty_label = "— Optional —"
# #         style_form(self)

# #     def clean(self):
# #         cleaned = super().clean()
# #         received = cleaned.get("received_quantity")
# #         if received is None:
# #             return cleaned

# #         accepted = cleaned.get("accepted_quantity") or ZERO
# #         rejected = cleaned.get("rejected_quantity") or ZERO
# #         deviation = cleaned.get("deviation_quantity") or ZERO
# #         rate = cleaned.get("rate")

# #         if rate is not None and rate < Decimal("0.00"):
# #             self.add_error("rate", "Rate cannot be negative.")
# #             return cleaned

# #         if received <= ZERO:
# #             self.add_error(
# #                 "received_quantity",
# #                 "Received quantity must be greater than zero.",
# #             )
# #             return cleaned
# #         if any(v < ZERO for v in (accepted, rejected, deviation)):
# #             for fn, v in (
# #                 ("accepted_quantity", accepted),
# #                 ("rejected_quantity", rejected),
# #                 ("deviation_quantity", deviation),
# #             ):
# #                 if v < ZERO:
# #                     self.add_error(fn, "Quantity cannot be negative.")
# #             return cleaned

# #         if accepted + rejected + deviation != received:
# #             self.add_error(
# #                 "received_quantity",
# #                 "Accepted + rejected + deviation must equal received quantity.",
# #             )
# #             return cleaned

# #         po_item = cleaned.get("po_item")
# #         product = cleaned.get("product")
# #         if po_item:
# #             if product and po_item.product_id != product.pk:
# #                 self.add_error(
# #                     "product",
# #                     "Selected material does not match the PO item.",
# #                 )
# #                 return cleaned
# #             pending = po_item.pending_quantity
# #             if (self.instance and self.instance.pk
# #                     and self.instance.po_item_id == po_item.pk):
# #                 pending += self.instance.received_quantity or ZERO
# #             if received > pending:
# #                 self.add_error(
# #                     "received_quantity",
# #                     f"Cannot receive more than pending PO quantity "
# #                     f"({pending}).",
# #                 )
# #                 return cleaned

# #         if accepted == received:
# #             cleaned["material_status"] = "ACCEPTED"
# #         elif rejected == received:
# #             cleaned["material_status"] = "REJECTED"
# #         elif deviation == received:
# #             cleaned["material_status"] = "DEVIATION"
# #         else:
# #             cleaned["material_status"] = "PARTIAL"
# #         return cleaned


# # class BaseGoodsReceiptItemFormSet(BaseInlineFormSet):
# #     def clean(self):
# #         super().clean()
# #         if any(self.errors):
# #             return
# #         valid_items = 0
# #         seen_po_items = {}
# #         for form in self.forms:
# #             if not hasattr(form, "cleaned_data"):
# #                 continue
# #             data = form.cleaned_data
# #             if not data or data.get("DELETE"):
# #                 continue
# #             product = data.get("product")
# #             received = data.get("received_quantity")
# #             po_item = data.get("po_item")
# #             if not product and received is None:
# #                 continue
# #             if not product:
# #                 raise ValidationError(
# #                     "Select a material for every entered row."
# #                 )
# #             if received is None:
# #                 raise ValidationError(
# #                     "Enter received quantity for every material."
# #                 )
# #             if po_item:
# #                 if po_item.pk in seen_po_items:
# #                     raise ValidationError(
# #                         f"PO item '{po_item}' selected more than once."
# #                     )
# #                 seen_po_items[po_item.pk] = form
# #             valid_items += 1
# #         if valid_items == 0:
# #             raise ValidationError(
# #                 "Add at least one valid material to the GRN."
# #             )


# # GoodsReceiptItemFormSet = inlineformset_factory(
# #     parent_model=GoodsReceipt, model=GoodsReceiptItem,
# #     form=GoodsReceiptItemForm, formset=BaseGoodsReceiptItemFormSet,
# #     extra=1, can_delete=True,
# # )


# # # ============================================================
# # # BILLING UPDATE FORM
# # # ============================================================

# # class BillingUpdateForm(forms.ModelForm):
# #     class Meta:
# #         model = GoodsReceiptItem
# #         fields = [
# #             "billing_option", "billed_quantity",
# #             "invoice_number", "invoice_date",
# #         ]
# #         widgets = {
# #             "billing_option": forms.Select(attrs={"class": "billing-option"}),
# #             "billed_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #                 "placeholder": "Billed Qty",
# #             }),
# #             "invoice_number": forms.TextInput(
# #                 attrs={"placeholder": "Invoice number"}
# #             ),
# #             "invoice_date": forms.DateInput(attrs={"type": "date"}),
# #         }
# #         labels = {
# #             "billing_option": "Billing Option",
# #             "billed_quantity": "Billed Quantity",
# #             "invoice_number": "Invoice Number",
# #             "invoice_date": "Invoice Date",
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)
# #         self.fields["billing_option"].required = True
# #         style_form(self)

# #     def clean_billed_quantity(self):
# #         billed = self.cleaned_data.get("billed_quantity")
# #         if billed is None:
# #             return ZERO
# #         if billed < ZERO:
# #             raise ValidationError("Billed quantity cannot be negative.")
# #         if (self.instance and self.instance.pk
# #                 and billed > self.instance.received_quantity):
# #             raise ValidationError(
# #                 "Billed quantity cannot exceed received quantity "
# #                 f"({self.instance.received_quantity})."
# #             )
# #         return billed

# #     def clean(self):
# #         cleaned = super().clean()
# #         billing_option = cleaned.get("billing_option")
# #         billed = cleaned.get("billed_quantity") or ZERO
# #         invoice_number = (cleaned.get("invoice_number") or "").strip()
# #         invoice_date = cleaned.get("invoice_date")

# #         if billing_option == "UNBILLED":
# #             if billed > ZERO:
# #                 self.add_error(
# #                     "billed_quantity",
# #                     "Billed quantity must be zero when Unbilled is selected.",
# #                 )
# #             cleaned["invoice_number"] = ""
# #             cleaned["invoice_date"] = None
# #         elif billing_option == "BILL":
# #             if billed <= ZERO:
# #                 self.add_error(
# #                     "billed_quantity",
# #                     "Enter a billed quantity greater than zero.",
# #                 )
# #             if not invoice_number:
# #                 self.add_error(
# #                     "invoice_number", "Invoice number is required.",
# #                 )
# #             if not invoice_date:
# #                 self.add_error(
# #                     "invoice_date", "Invoice date is required.",
# #                 )
# #         return cleaned

# #     def save(self, commit=True):
# #         item = super().save(commit=False)
# #         if not commit:
# #             return item
# #         if item.receipt.status != "COMPLETED":
# #             raise ValidationError(
# #                 "Billing updates through this form are allowed "
# #                 "only for completed GRNs."
# #             )
# #         item.save(update_fields=[
# #             "billing_option", "billed_quantity",
# #             "invoice_number", "invoice_date",
# #         ])
# #         return item






















# from decimal import Decimal
# from uuid import uuid4

# from django import forms
# from django.core.exceptions import ValidationError
# from django.db import IntegrityError
# from django.db.models import Q, Sum
# from django.forms import inlineformset_factory, BaseInlineFormSet

# from products.models import Product

# from .models import (
#     Supplier, GoodsReceipt, GoodsReceiptItem,
#     PurchaseOrder, PurchaseOrderItem,
# )


# ZERO = Decimal("0.000")


# def style_form(form):
#     for field in form.fields.values():
#         widget = field.widget
#         existing_class = widget.attrs.get("class", "")
#         if isinstance(widget, (forms.CheckboxInput,
#                                forms.CheckboxSelectMultiple)):
#             widget.attrs["class"] = f"{existing_class} check-control".strip()
#         else:
#             widget.attrs["class"] = f"{existing_class} form-control".strip()
#         if field.required:
#             widget.attrs["required"] = "required"


# # ============================================================
# # SUPPLIER FORM
# # ============================================================

# class SupplierForm(forms.ModelForm):
#     class Meta:
#         model = Supplier
#         fields = ["name"]
#         widgets = {
#             "name": forms.TextInput(attrs={
#                 "placeholder": "Enter supplier name",
#                 "autocomplete": "off",
#             }),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         style_form(self)

#     def clean_name(self):
#         name = (self.cleaned_data.get("name") or "").strip()
#         if not name:
#             raise ValidationError("Supplier name is required.")
#         duplicate = Supplier.objects.filter(name__iexact=name)
#         if self.instance.pk:
#             duplicate = duplicate.exclude(pk=self.instance.pk)
#         if duplicate.exists():
#             raise ValidationError(
#                 "A supplier with this name already exists."
#             )
#         return name

#     def save(self, commit=True):
#         supplier = super().save(commit=False)
#         if not supplier.supplier_code:
#             supplier.supplier_code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
#         if commit:
#             supplier.save()
#             self.save_m2m()
#         return supplier


# # ============================================================
# # PURCHASE ORDER FORMS  — PO number entered manually by user
# # ============================================================

# class PurchaseOrderForm(forms.ModelForm):
#     supplier_name = forms.CharField(
#         max_length=180, required=True, label="Supplier Name",
#         widget=forms.TextInput(attrs={
#             "placeholder": "Enter supplier name",
#             "autocomplete": "off",
#         }),
#     )

#     class Meta:
#         model = PurchaseOrder
#         fields = [
#             "po_number", "po_date", "warehouse",
#             "expected_delivery_date", "remarks", "status",
#         ]
#         widgets = {
#             "po_number": forms.TextInput(attrs={
#                 "placeholder": "Enter PO number (e.g. PO-2026-001)",
#                 "autocomplete": "off",
#             }),
#             "po_date": forms.DateInput(attrs={"type": "date"}),
#             "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
#             "remarks": forms.Textarea(attrs={"rows": 2}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         if self.instance and self.instance.pk and self.instance.supplier_id:
#             self.fields["supplier_name"].initial = self.instance.supplier.name
#         self.fields["po_number"].required = True
#         style_form(self)

#     def clean_po_number(self):
#         po_number = (self.cleaned_data.get("po_number") or "").strip()
#         if not po_number:
#             raise ValidationError("PO number is required.")
#         qs = PurchaseOrder.objects.filter(po_number__iexact=po_number)
#         if self.instance and self.instance.pk:
#             qs = qs.exclude(pk=self.instance.pk)
#         if qs.exists():
#             existing = qs.first()
#             raise ValidationError(
#                 f"PO number '{po_number}' already exists "
#                 f"(used by {existing.po_number}). "
#                 "Please enter a different PO number."
#             )
#         return po_number

#     def clean_supplier_name(self):
#         name = (self.cleaned_data.get("supplier_name") or "").strip()
#         if not name:
#             raise ValidationError("Supplier name is required.")
#         return name

#     def save(self, commit=True):
#         po = super().save(commit=False)
#         supplier_name = self.cleaned_data.get("supplier_name", "").strip()
#         supplier = Supplier.objects.filter(name__iexact=supplier_name).first()

#         if supplier is None:
#             for _ in range(5):
#                 code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
#                 try:
#                     supplier = Supplier.objects.create(
#                         supplier_code=code, name=supplier_name,
#                         is_active=True,
#                     )
#                     break
#                 except IntegrityError:
#                     continue
#             else:
#                 raise ValidationError(
#                     "Could not generate a unique supplier code."
#                 )
#         elif not supplier.is_active:
#             raise ValidationError(
#                 f"Supplier '{supplier_name}' is inactive."
#             )

#         po.supplier = supplier
#         if commit:
#             po.save()
#             self.save_m2m()
#         return po


# class PurchaseOrderItemForm(forms.ModelForm):
#     class Meta:
#         model = PurchaseOrderItem
#         fields = [
#             "product", "grade", "quantity", "uom", "price", "remarks",
#         ]
#         widgets = {
#             "quantity": forms.NumberInput(
#                 attrs={"step": "0.001", "min": "0.001"}
#             ),
#             "price": forms.NumberInput(
#                 attrs={"step": "0.01", "min": "0"}
#             ),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["product"].queryset = Product.objects.order_by("code")
#         style_form(self)


# PurchaseOrderItemFormSet = inlineformset_factory(
#     PurchaseOrder, PurchaseOrderItem, form=PurchaseOrderItemForm,
#     extra=1, can_delete=True, min_num=1, validate_min=True,
# )


# # ============================================================
# # GRN HEADER FORM (standalone — kept for compatibility)
# # ============================================================

# class GoodsReceiptForm(forms.ModelForm):
#     BILLING_CHOICES = [("UNBILLED", "Unbilled"), ("BILL", "Bill")]

#     supplier_name = forms.CharField(
#         max_length=180, required=True, label="Supplier Name",
#         widget=forms.TextInput(attrs={
#             "placeholder": "Enter supplier name",
#             "autocomplete": "off",
#         }),
#     )
#     billing_option = forms.ChoiceField(
#         choices=BILLING_CHOICES, initial="UNBILLED", required=True,
#         label="Billing Status",
#         widget=forms.Select(attrs={"class": "billing-option"}),
#     )
#     invoice_number = forms.CharField(
#         required=False, max_length=100, label="Invoice Number",
#         widget=forms.TextInput(
#             attrs={"placeholder": "Enter supplier invoice number"}
#         ),
#     )
#     invoice_date = forms.DateField(
#         required=False, label="Invoice Date",
#         widget=forms.DateInput(attrs={"type": "date"}),
#     )

#     class Meta:
#         model = GoodsReceipt
#         fields = [
#             "grn_date", "po_number", "po_date", "warehouse",
#             "invoice_received", "eway_bill_received", "gr_received",
#             "coa_received", "remarks", "received_by", "designation",
#             "signature_name",
#         ]
#         widgets = {
#             "grn_date": forms.DateInput(attrs={"type": "date"}),
#             "po_date": forms.DateInput(attrs={"type": "date"}),
#             "remarks": forms.Textarea(attrs={"rows": 3}),
#             "received_by": forms.TextInput(
#                 attrs={"placeholder": "Your full name"}
#             ),
#             "designation": forms.TextInput(
#                 attrs={"placeholder": "Your designation"}
#             ),
#             "signature_name": forms.TextInput(
#                 attrs={"placeholder": "Name to sign with"}
#             ),
#         }
#         labels = {
#             "grn_date": "GRN Date",
#             "po_number": "Purchase Order Number",
#             "po_date": "Purchase Order Date",
#             "warehouse": "Receiving Warehouse",
#             "invoice_received": "Invoice Received",
#             "eway_bill_received": "E-Way Bill Received",
#             "gr_received": "GR Received",
#             "coa_received": "COA Received",
#             "received_by": "Received By",
#             "designation": "Designation",
#             "signature_name": "Signature Name",
#         }

#     def __init__(self, *args, **kwargs):
#         user = kwargs.pop("user", None)
#         super().__init__(*args, **kwargs)

#         if self.instance.pk and self.instance.supplier_id:
#             self.fields["supplier_name"].initial = self.instance.supplier.name

#         # ---------- AUTO-FILL from user account + profile ----------
#         if user and user.is_authenticated and not self.instance.pk:
#             profile = getattr(user, "profile", None)

#             full_name = (
#                 (user.get_full_name() or "").strip()
#                 or user.get_username()
#             )

#             designation = ""
#             if profile is not None:
#                 designation = (
#                     getattr(profile, "designation", "") or ""
#                 ).strip()
#                 if not designation:
#                     role_display = getattr(profile, "get_role_display", None)
#                     if callable(role_display):
#                         designation = role_display() or ""

#             if not self.initial.get("received_by"):
#                 self.initial["received_by"] = full_name
#             if not self.initial.get("signature_name"):
#                 self.initial["signature_name"] = full_name
#             if designation and not self.initial.get("designation"):
#                 self.initial["designation"] = designation

#         style_form(self)

#     def clean_supplier_name(self):
#         name = (self.cleaned_data.get("supplier_name") or "").strip()
#         if not name:
#             raise ValidationError("Supplier name is required.")
#         return name

#     def clean_invoice_number(self):
#         return (self.cleaned_data.get("invoice_number") or "").strip()

#     def clean(self):
#         cleaned = super().clean()
#         billing_option = cleaned.get("billing_option")
#         invoice_number = (cleaned.get("invoice_number") or "").strip()
#         invoice_date = cleaned.get("invoice_date")
#         if billing_option == "BILL":
#             if not invoice_number:
#                 self.add_error(
#                     "invoice_number",
#                     "Invoice number is required when Bill is selected.",
#                 )
#             if not invoice_date:
#                 self.add_error(
#                     "invoice_date",
#                     "Invoice date is required when Bill is selected.",
#                 )
#         elif billing_option == "UNBILLED":
#             cleaned["invoice_number"] = ""
#             cleaned["invoice_date"] = None
#         return cleaned

#     def _create_supplier(self, supplier_name):
#         for _ in range(5):
#             code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
#             try:
#                 return Supplier.objects.create(
#                     supplier_code=code, name=supplier_name, is_active=True,
#                 )
#             except IntegrityError:
#                 continue
#         raise ValidationError("Could not generate a unique supplier code.")

#     def save(self, commit=True):
#         grn = super().save(commit=False)
#         supplier_name = self.cleaned_data.get("supplier_name", "").strip()
#         supplier = Supplier.objects.filter(name__iexact=supplier_name).first()
#         if supplier is None:
#             supplier = self._create_supplier(supplier_name)
#         elif not supplier.is_active:
#             raise ValidationError(
#                 f"Supplier '{supplier_name}' is inactive."
#             )
#         grn.supplier = supplier
#         if commit:
#             grn.save()
#             self.save_m2m()
#         return grn


# # ============================================================
# # GRN TRANSPORT FORM (warehouse receiving header)
# # Auto-fills: received_by / designation / signature_name
# # ============================================================

# class GoodsReceiptTransportForm(forms.ModelForm):
#     class Meta:
#         model = GoodsReceipt
#         fields = [
#             "grn_date", "invoice_received", "eway_bill_received",
#             "gr_received", "coa_received", "remarks",
#             "received_by", "designation", "signature_name",
#             "collection_mode", "vehicle_number", "transporter_name",
#             "transporter_mobile", "eway_bill_number",
#             "supplier_invoice_number", "freight_cost", "labour_charge",
#         ]
#         widgets = {
#             "grn_date": forms.DateInput(attrs={"type": "date"}),
#             "remarks": forms.Textarea(attrs={"rows": 2}),
#             "received_by": forms.TextInput(
#                 attrs={"placeholder": "Your full name"}
#             ),
#             "designation": forms.TextInput(
#                 attrs={"placeholder": "Your designation"}
#             ),
#             "signature_name": forms.TextInput(
#                 attrs={"placeholder": "Name to sign with"}
#             ),
#             "freight_cost": forms.NumberInput(
#                 attrs={"step": "0.01", "min": "0"}
#             ),
#             "labour_charge": forms.NumberInput(
#                 attrs={"step": "0.01", "min": "0"}
#             ),
#         }
#         labels = {
#             "grn_date": "GRN Date",
#             "invoice_received": "Invoice Received",
#             "eway_bill_received": "E-Way Bill Received",
#             "gr_received": "GR Received",
#             "coa_received": "COA Received",
#             "remarks": "Remarks",
#             "received_by": "Received By",
#             "designation": "Designation",
#             "signature_name": "Signature Name",
#             "collection_mode": "Collection Mode",
#             "vehicle_number": "Vehicle Number",
#             "transporter_name": "Transporter Name",
#             "transporter_mobile": "Transporter Mobile",
#             "eway_bill_number": "E-Way Bill Number",
#             "supplier_invoice_number": "Supplier Invoice Number",
#             "freight_cost": "Freight Cost (₹)",
#             "labour_charge": "Labour Charge (₹)",
#         }

#     def __init__(self, *args, **kwargs):
#         user = kwargs.pop("user", None)
#         super().__init__(*args, **kwargs)

#         # Only pre-fill on new / draft GRNs — never overwrite saved values.
#         is_new_or_draft = (
#             not self.instance.pk
#             or self.instance.status in {"PENDING", "RECEIVING"}
#         )

#         if user and user.is_authenticated and is_new_or_draft:
#             profile = getattr(user, "profile", None)

#             # ---- Received By ----
#             full_name = (
#                 (user.get_full_name() or "").strip()
#                 or user.get_username()
#             )

#             # ---- Designation (profile → role fallback) ----
#             designation = ""
#             if profile is not None:
#                 designation = (
#                     getattr(profile, "designation", "") or ""
#                 ).strip()
#                 if not designation:
#                     role_display = getattr(profile, "get_role_display", None)
#                     if callable(role_display):
#                         designation = role_display() or ""

#             # ---- Signature Name ----
#             signature = full_name

#             # ---- Apply only if the field is currently empty ----
#             if not self.initial.get("received_by"):
#                 self.initial["received_by"] = full_name
#             if not self.initial.get("signature_name"):
#                 self.initial["signature_name"] = signature
#             if designation and not self.initial.get("designation"):
#                 self.initial["designation"] = designation

#         style_form(self)


# # ============================================================
# # MULTI-BATCH RECEIVING — one formset per PO item
# # ============================================================

# class GoodsReceiptBatchForm(forms.ModelForm):
#     """One batch/lot row inside a per-product formset."""
#     class Meta:
#         model = GoodsReceiptItem
#         fields = ["batch_lot_number", "received_quantity", "remarks"]
#         widgets = {
#             "batch_lot_number": forms.TextInput(attrs={
#                 "placeholder": "Batch / lot number",
#                 "class": "form-control form-control-sm",
#             }),
#             "received_quantity": forms.NumberInput(attrs={
#                 "step": "0.001",
#                 "min": "0.001",
#                 "placeholder": "Qty",
#                 "class": "form-control form-control-sm batch-qty",
#             }),
#             "remarks": forms.TextInput(attrs={
#                 "placeholder": "Remarks",
#                 "class": "form-control form-control-sm",
#             }),
#         }
#         labels = {
#             "batch_lot_number": "Batch / Lot No.",
#             "received_quantity": "Qty",
#             "remarks": "Remarks",
#         }

#     def __init__(self, *args, **kwargs):
#         self.po_item = kwargs.pop("po_item", None)
#         super().__init__(*args, **kwargs)

#     def clean_received_quantity(self):
#         qty = self.cleaned_data.get("received_quantity")
#         if qty is None or qty <= ZERO:
#             raise ValidationError("Quantity must be greater than zero.")
#         return qty

#     def clean_batch_lot_number(self):
#         return (self.cleaned_data.get("batch_lot_number") or "").strip()


# class BaseBatchFormSet(BaseInlineFormSet):
#     """
#     Validates that:
#       - Every non-deleted row has batch/lot + quantity > 0.
#       - Sum of quantities does not exceed PO item pending qty
#         (or already-received + pending when editing).
#       - At least one valid batch row exists.
#     """
#     def clean(self):
#         super().clean()
#         if any(self.errors):
#             return

#         po_item = getattr(self, "po_item", None)
#         total = ZERO
#         valid_rows = 0

#         for form in self.forms:
#             if not hasattr(form, "cleaned_data"):
#                 continue
#             data = form.cleaned_data
#             if not data or data.get("DELETE"):
#                 continue

#             qty = data.get("received_quantity")
#             batch = (data.get("batch_lot_number") or "").strip()

#             if qty is None and not batch:
#                 continue
#             if qty is None:
#                 raise ValidationError(
#                     "Enter a quantity for every batch row."
#                 )
#             if not batch:
#                 raise ValidationError(
#                     "Enter a batch / lot number for every batch row."
#                 )
#             total += qty or ZERO
#             valid_rows += 1

#         if valid_rows == 0:
#             raise ValidationError(
#                 "Add at least one batch to receive this product."
#             )

#         if po_item is not None:
#             max_allowed = po_item.pending_quantity
#             if self.instance and self.instance.pk:
#                 already = (
#                     GoodsReceiptItem.objects
#                     .filter(receipt=self.instance, po_item=po_item)
#                     .aggregate(t=Sum("received_quantity"))["t"]
#                     or ZERO
#                 )
#                 max_allowed += already
#             if total > max_allowed:
#                 raise ValidationError(
#                     f"Total batch quantity ({total}) exceeds "
#                     f"pending PO quantity ({max_allowed})."
#                 )


# def make_batch_formset(grn, po_item, data=None, prefix=None):
#     """Build one formset for the given GRN + PO item."""
#     if prefix is None:
#         prefix = f"batches_{po_item.pk}"

#     existing_qs = (
#         GoodsReceiptItem.objects
#         .filter(receipt=grn, po_item=po_item)
#         .order_by("id")
#     )

#     FormSet = inlineformset_factory(
#         parent_model=GoodsReceipt,
#         model=GoodsReceiptItem,
#         form=GoodsReceiptBatchForm,
#         formset=BaseBatchFormSet,
#         extra=0,
#         can_delete=True,
#     )

#     fs = FormSet(
#         data,
#         instance=grn,
#         queryset=existing_qs,
#         prefix=prefix,
#     )

#     fs.po_item = po_item

#     # Attach product + po_item to every form — saved automatically on save.
#     for form in fs.forms:
#         form.instance.product = po_item.product
#         form.instance.po_item = po_item
#         form.po_item = po_item

#     fs.empty_form.instance.product = po_item.product
#     fs.empty_form.instance.po_item = po_item

#     return fs


# # ============================================================
# # GRN MATERIAL ITEM FORM (flat formset — kept for compatibility)
# # ============================================================

# class GoodsReceiptItemForm(forms.ModelForm):
#     class Meta:
#         model = GoodsReceiptItem
#         fields = [
#             "po_item", "product", "grade", "batch_lot_number", "rate",
#             "received_quantity", "accepted_quantity",
#             "rejected_quantity", "deviation_quantity",
#             "material_status", "remarks",
#         ]
#         widgets = {
#             "batch_lot_number": forms.TextInput(
#                 attrs={"placeholder": "Enter batch / lot number"}
#             ),
#             "rate": forms.NumberInput(attrs={
#                 "step": "0.01", "min": "0",
#                 "placeholder": "Rate", "class": "rate-input",
#             }),
#             "received_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0.001",
#                 "placeholder": "Received Qty", "class": "received-qty",
#             }),
#             "accepted_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#                 "placeholder": "Accepted Qty", "class": "accepted-qty",
#             }),
#             "rejected_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#                 "placeholder": "Rejected Qty", "class": "rejected-qty",
#             }),
#             "deviation_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#                 "placeholder": "Deviation Qty", "class": "deviation-qty",
#             }),
#             "material_status": forms.HiddenInput(),
#             "remarks": forms.Textarea(
#                 attrs={"rows": 2, "placeholder": "Material remarks"}
#             ),
#         }
#         labels = {
#             "po_item": "PO Item",
#             "product": "Material",
#             "grade": "Grade",
#             "batch_lot_number": "Batch / Lot Number",
#             "rate": "Rate (₹)",
#             "received_quantity": "Received Qty",
#             "accepted_quantity": "Accepted Qty",
#             "rejected_quantity": "Rejected Qty",
#             "deviation_quantity": "Deviation Qty",
#             "material_status": "Material Status",
#             "remarks": "Remarks",
#         }

#     def __init__(self, *args, **kwargs):
#         product_q = kwargs.pop("product_q", "")
#         purchase_order = kwargs.pop("purchase_order", None)
#         super().__init__(*args, **kwargs)
#         self._purchase_order = purchase_order

#         products = Product.objects.all().order_by("code")
#         if product_q:
#             products = products.filter(
#                 Q(code__icontains=product_q) | Q(name__icontains=product_q)
#             )
#         if self.instance and self.instance.product_id:
#             selected_product = Product.objects.filter(
#                 pk=self.instance.product_id
#             )
#             products = selected_product | products
#         self.fields["product"].queryset = (
#             products.distinct().order_by("code")
#         )
#         self.fields["product"].empty_label = "Select Material"
#         self.fields["product"].required = True

#         po_items = PurchaseOrderItem.objects.select_related(
#             "purchase_order", "product",
#         )
#         if purchase_order is not None:
#             po_items = po_items.filter(purchase_order=purchase_order)
#         if self.instance and self.instance.po_item_id:
#             po_items = po_items | PurchaseOrderItem.objects.filter(
#                 pk=self.instance.po_item_id
#             ).select_related("purchase_order", "product")
#         self.fields["po_item"].queryset = (
#             po_items.distinct().order_by("id")
#         )
#         self.fields["po_item"].required = False
#         self.fields["po_item"].empty_label = "— Optional —"
#         style_form(self)

#     def clean(self):
#         cleaned = super().clean()
#         received = cleaned.get("received_quantity")
#         if received is None:
#             return cleaned

#         accepted = cleaned.get("accepted_quantity") or ZERO
#         rejected = cleaned.get("rejected_quantity") or ZERO
#         deviation = cleaned.get("deviation_quantity") or ZERO
#         rate = cleaned.get("rate")

#         if rate is not None and rate < Decimal("0.00"):
#             self.add_error("rate", "Rate cannot be negative.")
#             return cleaned

#         if received <= ZERO:
#             self.add_error(
#                 "received_quantity",
#                 "Received quantity must be greater than zero.",
#             )
#             return cleaned
#         if any(v < ZERO for v in (accepted, rejected, deviation)):
#             for fn, v in (
#                 ("accepted_quantity", accepted),
#                 ("rejected_quantity", rejected),
#                 ("deviation_quantity", deviation),
#             ):
#                 if v < ZERO:
#                     self.add_error(fn, "Quantity cannot be negative.")
#             return cleaned

#         if accepted + rejected + deviation != received:
#             self.add_error(
#                 "received_quantity",
#                 "Accepted + rejected + deviation must equal received quantity.",
#             )
#             return cleaned

#         po_item = cleaned.get("po_item")
#         product = cleaned.get("product")
#         if po_item:
#             if product and po_item.product_id != product.pk:
#                 self.add_error(
#                     "product",
#                     "Selected material does not match the PO item.",
#                 )
#                 return cleaned
#             pending = po_item.pending_quantity
#             if (self.instance and self.instance.pk
#                     and self.instance.po_item_id == po_item.pk):
#                 pending += self.instance.received_quantity or ZERO
#             if received > pending:
#                 self.add_error(
#                     "received_quantity",
#                     f"Cannot receive more than pending PO quantity "
#                     f"({pending}).",
#                 )
#                 return cleaned

#         if accepted == received:
#             cleaned["material_status"] = "ACCEPTED"
#         elif rejected == received:
#             cleaned["material_status"] = "REJECTED"
#         elif deviation == received:
#             cleaned["material_status"] = "DEVIATION"
#         else:
#             cleaned["material_status"] = "PARTIAL"
#         return cleaned


# class BaseGoodsReceiptItemFormSet(BaseInlineFormSet):
#     def clean(self):
#         super().clean()
#         if any(self.errors):
#             return
#         valid_items = 0
#         seen_po_items = {}
#         for form in self.forms:
#             if not hasattr(form, "cleaned_data"):
#                 continue
#             data = form.cleaned_data
#             if not data or data.get("DELETE"):
#                 continue
#             product = data.get("product")
#             received = data.get("received_quantity")
#             po_item = data.get("po_item")
#             if not product and received is None:
#                 continue
#             if not product:
#                 raise ValidationError(
#                     "Select a material for every entered row."
#                 )
#             if received is None:
#                 raise ValidationError(
#                     "Enter received quantity for every material."
#                 )
#             if po_item:
#                 if po_item.pk in seen_po_items:
#                     raise ValidationError(
#                         f"PO item '{po_item}' selected more than once."
#                     )
#                 seen_po_items[po_item.pk] = form
#             valid_items += 1
#         if valid_items == 0:
#             raise ValidationError(
#                 "Add at least one valid material to the GRN."
#             )


# GoodsReceiptItemFormSet = inlineformset_factory(
#     parent_model=GoodsReceipt, model=GoodsReceiptItem,
#     form=GoodsReceiptItemForm, formset=BaseGoodsReceiptItemFormSet,
#     extra=1, can_delete=True,
# )


# # ============================================================
# # BILLING UPDATE FORM
# # ============================================================

# class BillingUpdateForm(forms.ModelForm):
#     class Meta:
#         model = GoodsReceiptItem
#         fields = [
#             "billing_option", "billed_quantity",
#             "invoice_number", "invoice_date",
#         ]
#         widgets = {
#             "billing_option": forms.Select(attrs={"class": "billing-option"}),
#             "billed_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#                 "placeholder": "Billed Qty",
#             }),
#             "invoice_number": forms.TextInput(
#                 attrs={"placeholder": "Invoice number"}
#             ),
#             "invoice_date": forms.DateInput(attrs={"type": "date"}),
#         }
#         labels = {
#             "billing_option": "Billing Option",
#             "billed_quantity": "Billed Quantity",
#             "invoice_number": "Invoice Number",
#             "invoice_date": "Invoice Date",
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields["billing_option"].required = True
#         style_form(self)

#     def clean_billed_quantity(self):
#         billed = self.cleaned_data.get("billed_quantity")
#         if billed is None:
#             return ZERO
#         if billed < ZERO:
#             raise ValidationError("Billed quantity cannot be negative.")
#         if (self.instance and self.instance.pk
#                 and billed > self.instance.received_quantity):
#             raise ValidationError(
#                 "Billed quantity cannot exceed received quantity "
#                 f"({self.instance.received_quantity})."
#             )
#         return billed

#     def clean(self):
#         cleaned = super().clean()
#         billing_option = cleaned.get("billing_option")
#         billed = cleaned.get("billed_quantity") or ZERO
#         invoice_number = (cleaned.get("invoice_number") or "").strip()
#         invoice_date = cleaned.get("invoice_date")

#         if billing_option == "UNBILLED":
#             if billed > ZERO:
#                 self.add_error(
#                     "billed_quantity",
#                     "Billed quantity must be zero when Unbilled is selected.",
#                 )
#             cleaned["invoice_number"] = ""
#             cleaned["invoice_date"] = None
#         elif billing_option == "BILL":
#             if billed <= ZERO:
#                 self.add_error(
#                     "billed_quantity",
#                     "Enter a billed quantity greater than zero.",
#                 )
#             if not invoice_number:
#                 self.add_error(
#                     "invoice_number", "Invoice number is required.",
#                 )
#             if not invoice_date:
#                 self.add_error(
#                     "invoice_date", "Invoice date is required.",
#                 )
#         return cleaned

#     def save(self, commit=True):
#         item = super().save(commit=False)
#         if not commit:
#             return item
#         if item.receipt.status != "COMPLETED":
#             raise ValidationError(
#                 "Billing updates through this form are allowed "
#                 "only for completed GRNs."
#             )
#         item.save(update_fields=[
#             "billing_option", "billed_quantity",
#             "invoice_number", "invoice_date",
#         ])
#         return item
















from decimal import Decimal
from uuid import uuid4

from django import forms
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Q, Sum
from django.forms import inlineformset_factory, BaseInlineFormSet

from products.models import Product

from .models import (
    Supplier, GoodsReceipt, GoodsReceiptItem,
    PurchaseOrder, PurchaseOrderItem,
)


ZERO = Decimal("0.000")


def style_form(form):
    for field in form.fields.values():
        widget = field.widget
        existing_class = widget.attrs.get("class", "")
        if isinstance(widget, (forms.CheckboxInput,
                               forms.CheckboxSelectMultiple)):
            widget.attrs["class"] = f"{existing_class} check-control".strip()
        else:
            widget.attrs["class"] = f"{existing_class} form-control".strip()
        if field.required:
            widget.attrs["required"] = "required"


# ============================================================
# SUPPLIER FORM
# ============================================================

class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Enter supplier name",
                "autocomplete": "off",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_form(self)

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if not name:
            raise ValidationError("Supplier name is required.")
        duplicate = Supplier.objects.filter(name__iexact=name)
        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise ValidationError(
                "A supplier with this name already exists."
            )
        return name

    def save(self, commit=True):
        supplier = super().save(commit=False)
        if not supplier.supplier_code:
            supplier.supplier_code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
        if commit:
            supplier.save()
            self.save_m2m()
        return supplier


# ============================================================
# PURCHASE ORDER FORMS  — PO number entered manually by user
# ============================================================

class PurchaseOrderForm(forms.ModelForm):
    supplier_name = forms.CharField(
        max_length=180, required=True, label="Supplier Name",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter supplier name",
            "autocomplete": "off",
        }),
    )

    class Meta:
        model = PurchaseOrder
        fields = [
            "po_number", "po_date", "warehouse",
            "expected_delivery_date", "remarks", "status",
        ]
        widgets = {
            "po_number": forms.TextInput(attrs={
                "placeholder": "Enter PO number (e.g. PO-2026-001)",
                "autocomplete": "off",
            }),
            "po_date": forms.DateInput(attrs={"type": "date"}),
            "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
            "remarks": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.supplier_id:
            self.fields["supplier_name"].initial = self.instance.supplier.name
        self.fields["po_number"].required = True
        style_form(self)

    def clean_po_number(self):
        po_number = (self.cleaned_data.get("po_number") or "").strip()
        if not po_number:
            raise ValidationError("PO number is required.")
        qs = PurchaseOrder.objects.filter(po_number__iexact=po_number)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            existing = qs.first()
            raise ValidationError(
                f"PO number '{po_number}' already exists "
                f"(used by {existing.po_number}). "
                "Please enter a different PO number."
            )
        return po_number

    def clean_supplier_name(self):
        name = (self.cleaned_data.get("supplier_name") or "").strip()
        if not name:
            raise ValidationError("Supplier name is required.")
        return name

    def save(self, commit=True):
        po = super().save(commit=False)
        supplier_name = self.cleaned_data.get("supplier_name", "").strip()
        supplier = Supplier.objects.filter(name__iexact=supplier_name).first()

        if supplier is None:
            for _ in range(5):
                code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
                try:
                    supplier = Supplier.objects.create(
                        supplier_code=code, name=supplier_name,
                        is_active=True,
                    )
                    break
                except IntegrityError:
                    continue
            else:
                raise ValidationError(
                    "Could not generate a unique supplier code."
                )
        elif not supplier.is_active:
            raise ValidationError(
                f"Supplier '{supplier_name}' is inactive."
            )

        po.supplier = supplier
        if commit:
            po.save()
            self.save_m2m()
        return po


class PurchaseOrderItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrderItem
        fields = [
            "product", "grade", "quantity", "uom", "price", "remarks",
        ]
        widgets = {
            "quantity": forms.NumberInput(
                attrs={"step": "0.001", "min": "0.001"}
            ),
            "price": forms.NumberInput(
                attrs={"step": "0.01", "min": "0"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.order_by("code")
        style_form(self)


PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder, PurchaseOrderItem, form=PurchaseOrderItemForm,
    extra=1, can_delete=True, min_num=1, validate_min=True,
)


# ============================================================
# GRN HEADER FORM (standalone — kept for compatibility)
# ============================================================

class GoodsReceiptForm(forms.ModelForm):
    BILLING_CHOICES = [("UNBILLED", "Unbilled"), ("BILL", "Bill")]

    supplier_name = forms.CharField(
        max_length=180, required=True, label="Supplier Name",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter supplier name",
            "autocomplete": "off",
        }),
    )
    billing_option = forms.ChoiceField(
        choices=BILLING_CHOICES, initial="UNBILLED", required=True,
        label="Billing Status",
        widget=forms.Select(attrs={"class": "billing-option"}),
    )
    invoice_number = forms.CharField(
        required=False, max_length=100, label="Invoice Number",
        widget=forms.TextInput(
            attrs={"placeholder": "Enter supplier invoice number"}
        ),
    )
    invoice_date = forms.DateField(
        required=False, label="Invoice Date",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    class Meta:
        model = GoodsReceipt
        fields = [
            "grn_date", "po_number", "po_date", "warehouse",
            "invoice_received", "eway_bill_received", "gr_received",
            "coa_received", "remarks", "received_by", "designation",
            "signature_name",
        ]
        widgets = {
            "grn_date": forms.DateInput(attrs={"type": "date"}),
            "po_date": forms.DateInput(attrs={"type": "date"}),
            "remarks": forms.Textarea(attrs={"rows": 3}),
            "received_by": forms.TextInput(
                attrs={"placeholder": "Your full name"}
            ),
            "designation": forms.TextInput(
                attrs={"placeholder": "Your designation"}
            ),
            "signature_name": forms.TextInput(
                attrs={"placeholder": "Name to sign with"}
            ),
        }
        labels = {
            "grn_date": "GRN Date",
            "po_number": "Purchase Order Number",
            "po_date": "Purchase Order Date",
            "warehouse": "Receiving Warehouse",
            "invoice_received": "Invoice Received",
            "eway_bill_received": "E-Way Bill Received",
            "gr_received": "GR Received",
            "coa_received": "COA Received",
            "received_by": "Received By",
            "designation": "Designation",
            "signature_name": "Signature Name",
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.instance.pk and self.instance.supplier_id:
            self.fields["supplier_name"].initial = self.instance.supplier.name

        if user and user.is_authenticated and not self.instance.pk:
            profile = getattr(user, "profile", None)
            full_name = (
                (user.get_full_name() or "").strip()
                or user.get_username()
            )
            designation = ""
            if profile is not None:
                designation = (
                    getattr(profile, "designation", "") or ""
                ).strip()
                if not designation:
                    role_display = getattr(profile, "get_role_display", None)
                    if callable(role_display):
                        designation = role_display() or ""

            if not self.initial.get("received_by"):
                self.initial["received_by"] = full_name
            if not self.initial.get("signature_name"):
                self.initial["signature_name"] = full_name
            if designation and not self.initial.get("designation"):
                self.initial["designation"] = designation

        style_form(self)

    def clean_supplier_name(self):
        name = (self.cleaned_data.get("supplier_name") or "").strip()
        if not name:
            raise ValidationError("Supplier name is required.")
        return name

    def clean_invoice_number(self):
        return (self.cleaned_data.get("invoice_number") or "").strip()

    def clean(self):
        cleaned = super().clean()
        billing_option = cleaned.get("billing_option")
        invoice_number = (cleaned.get("invoice_number") or "").strip()
        invoice_date = cleaned.get("invoice_date")
        if billing_option == "BILL":
            if not invoice_number:
                self.add_error(
                    "invoice_number",
                    "Invoice number is required when Bill is selected.",
                )
            if not invoice_date:
                self.add_error(
                    "invoice_date",
                    "Invoice date is required when Bill is selected.",
                )
        elif billing_option == "UNBILLED":
            cleaned["invoice_number"] = ""
            cleaned["invoice_date"] = None
        return cleaned

    def _create_supplier(self, supplier_name):
        for _ in range(5):
            code = f"AVG-SUP-{uuid4().hex[:8].upper()}"
            try:
                return Supplier.objects.create(
                    supplier_code=code, name=supplier_name, is_active=True,
                )
            except IntegrityError:
                continue
        raise ValidationError("Could not generate a unique supplier code.")

    def save(self, commit=True):
        grn = super().save(commit=False)
        supplier_name = self.cleaned_data.get("supplier_name", "").strip()
        supplier = Supplier.objects.filter(name__iexact=supplier_name).first()
        if supplier is None:
            supplier = self._create_supplier(supplier_name)
        elif not supplier.is_active:
            raise ValidationError(
                f"Supplier '{supplier_name}' is inactive."
            )
        grn.supplier = supplier
        if commit:
            grn.save()
            self.save_m2m()
        return grn


# ============================================================
# GRN TRANSPORT FORM (warehouse receiving header)
# Auto-fills: received_by / designation / signature_name
# ============================================================

class GoodsReceiptTransportForm(forms.ModelForm):
    class Meta:
        model = GoodsReceipt
        fields = [
            "grn_date", "invoice_received", "eway_bill_received",
            "gr_received", "coa_received", "remarks",
            "received_by", "designation", "signature_name",
            "collection_mode", "vehicle_number", "transporter_name",
            "transporter_mobile", "eway_bill_number",
            "supplier_invoice_number", "freight_cost", "labour_charge",
        ]
        widgets = {
            "grn_date": forms.DateInput(attrs={"type": "date"}),
            "remarks": forms.Textarea(attrs={"rows": 2}),
            "received_by": forms.TextInput(
                attrs={"placeholder": "Your full name"}
            ),
            "designation": forms.TextInput(
                attrs={"placeholder": "Your designation"}
            ),
            "signature_name": forms.TextInput(
                attrs={"placeholder": "Name to sign with"}
            ),
            "freight_cost": forms.NumberInput(
                attrs={"step": "0.01", "min": "0"}
            ),
            "labour_charge": forms.NumberInput(
                attrs={"step": "0.01", "min": "0"}
            ),
        }
        labels = {
            "grn_date": "GRN Date",
            "invoice_received": "Invoice Received",
            "eway_bill_received": "E-Way Bill Received",
            "gr_received": "GR Received",
            "coa_received": "COA Received",
            "remarks": "Remarks",
            "received_by": "Received By",
            "designation": "Designation",
            "signature_name": "Signature Name",
            "collection_mode": "Collection Mode",
            "vehicle_number": "Vehicle Number",
            "transporter_name": "Transporter Name",
            "transporter_mobile": "Transporter Mobile",
            "eway_bill_number": "E-Way Bill Number",
            "supplier_invoice_number": "Supplier Invoice Number",
            "freight_cost": "Freight Cost (₹)",
            "labour_charge": "Labour Charge (₹)",
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        is_new_or_draft = (
            not self.instance.pk
            or self.instance.status in {"PENDING", "RECEIVING"}
        )

        if user and user.is_authenticated and is_new_or_draft:
            profile = getattr(user, "profile", None)

            full_name = (
                (user.get_full_name() or "").strip()
                or user.get_username()
            )

            designation = ""
            if profile is not None:
                designation = (
                    getattr(profile, "designation", "") or ""
                ).strip()
                if not designation:
                    role_display = getattr(profile, "get_role_display", None)
                    if callable(role_display):
                        designation = role_display() or ""

            signature = full_name

            if not self.initial.get("received_by"):
                self.initial["received_by"] = full_name
            if not self.initial.get("signature_name"):
                self.initial["signature_name"] = signature
            if designation and not self.initial.get("designation"):
                self.initial["designation"] = designation

        style_form(self)


# ============================================================
# MULTI-BATCH RECEIVING — one formset per PO item
# WITH accepted / rejected / deviation per batch row
# ============================================================

class GoodsReceiptBatchForm(forms.ModelForm):
    """One batch/lot row inside a per-product formset."""

    class Meta:
        model = GoodsReceiptItem
        fields = [
            "batch_lot_number",
            "received_quantity",
            "accepted_quantity",
            "rejected_quantity",
            "deviation_quantity",
            "remarks",
        ]
        widgets = {
            "batch_lot_number": forms.TextInput(attrs={
                "placeholder": "Batch / lot number",
                "class": "form-control form-control-sm",
            }),
            "received_quantity": forms.NumberInput(attrs={
                "step": "0.001",
                "min": "0.001",
                "placeholder": "Received",
                "class": "form-control form-control-sm batch-qty",
            }),
            "accepted_quantity": forms.NumberInput(attrs={
                "step": "0.001",
                "min": "0",
                "placeholder": "Accepted",
                "class": "form-control form-control-sm batch-qty",
            }),
            "rejected_quantity": forms.NumberInput(attrs={
                "step": "0.001",
                "min": "0",
                "placeholder": "Rejected",
                "class": "form-control form-control-sm batch-qty",
            }),
            "deviation_quantity": forms.NumberInput(attrs={
                "step": "0.001",
                "min": "0",
                "placeholder": "Deviation",
                "class": "form-control form-control-sm batch-qty",
            }),
            "remarks": forms.TextInput(attrs={
                "placeholder": "Remarks",
                "class": "form-control form-control-sm",
            }),
        }
        labels = {
            "batch_lot_number": "Batch / Lot No.",
            "received_quantity": "Received",
            "accepted_quantity": "Accepted",
            "rejected_quantity": "Rejected",
            "deviation_quantity": "Deviation",
            "remarks": "Remarks",
        }

    def __init__(self, *args, **kwargs):
        self.po_item = kwargs.pop("po_item", None)
        super().__init__(*args, **kwargs)

        # Quantities are optional at field level — validated in clean()
        for field_name in (
            "accepted_quantity",
            "rejected_quantity",
            "deviation_quantity",
        ):
            if field_name in self.fields:
                self.fields[field_name].required = False

    def clean_received_quantity(self):
        qty = self.cleaned_data.get("received_quantity")
        if qty is None or qty <= ZERO:
            raise ValidationError("Quantity must be greater than zero.")
        return qty

    def clean_batch_lot_number(self):
        return (self.cleaned_data.get("batch_lot_number") or "").strip()

    def clean(self):
        cleaned = super().clean()

        batch = (cleaned.get("batch_lot_number") or "").strip()
        received = cleaned.get("received_quantity") or ZERO

        # Skip completely empty row (batch empty AND received empty)
        if not batch and received <= ZERO:
            return cleaned

        accepted = cleaned.get("accepted_quantity")
        rejected = cleaned.get("rejected_quantity")
        deviation = cleaned.get("deviation_quantity")

        # Treat None as 0
        accepted = accepted if accepted is not None else ZERO
        rejected = rejected if rejected is not None else ZERO
        deviation = deviation if deviation is not None else ZERO

        cleaned["accepted_quantity"] = accepted
        cleaned["rejected_quantity"] = rejected
        cleaned["deviation_quantity"] = deviation

        if received > ZERO:
            if accepted + rejected + deviation != received:
                self.add_error(
                    "received_quantity",
                    "Accepted + Rejected + Deviation must equal Received Quantity.",
                )

        return cleaned


class BaseBatchFormSet(BaseInlineFormSet):
    """
    Validates that:
      - Every non-deleted row has batch/lot + quantity > 0.
      - Accepted + Rejected + Deviation == Received per row.
      - Sum of received quantities <= PO item pending qty.
      - At least one valid batch row exists.
    """
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        po_item = getattr(self, "po_item", None)
        total = ZERO
        valid_rows = 0

        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue
            data = form.cleaned_data
            if not data or data.get("DELETE"):
                continue

            qty = data.get("received_quantity") or ZERO
            batch = (data.get("batch_lot_number") or "").strip()

            # Skip empty untouched row
            if qty <= ZERO and not batch:
                continue

            if qty <= ZERO:
                raise ValidationError(
                    "Enter a quantity for every batch row."
                )
            if not batch:
                raise ValidationError(
                    "Enter a batch / lot number for every batch row."
                )

            accepted = data.get("accepted_quantity") or ZERO
            rejected = data.get("rejected_quantity") or ZERO
            deviation = data.get("deviation_quantity") or ZERO

            if accepted + rejected + deviation != qty:
                raise ValidationError(
                    "Accepted + Rejected + Deviation must equal "
                    "Received Quantity for every batch row."
                )

            total += qty
            valid_rows += 1

        if valid_rows == 0:
            raise ValidationError(
                "Add at least one batch to receive this product."
            )

        if po_item is not None:
            max_allowed = po_item.pending_quantity
            if self.instance and self.instance.pk:
                already = (
                    GoodsReceiptItem.objects
                    .filter(receipt=self.instance, po_item=po_item)
                    .aggregate(t=Sum("received_quantity"))["t"]
                    or ZERO
                )
                max_allowed += already
            if total > max_allowed:
                raise ValidationError(
                    f"Total batch quantity ({total}) exceeds "
                    f"pending PO quantity ({max_allowed})."
                )


def make_batch_formset(grn, po_item, data=None, prefix=None):
    """Build one formset for the given GRN + PO item."""
    if prefix is None:
        prefix = f"batches_{po_item.pk}"

    existing_qs = (
        GoodsReceiptItem.objects
        .filter(receipt=grn, po_item=po_item)
        .order_by("id")
    )

    FormSet = inlineformset_factory(
        parent_model=GoodsReceipt,
        model=GoodsReceiptItem,
        form=GoodsReceiptBatchForm,
        formset=BaseBatchFormSet,
        extra=0,
        can_delete=True,
    )

    fs = FormSet(
        data,
        instance=grn,
        queryset=existing_qs,
        prefix=prefix,
    )

    fs.po_item = po_item

    # Attach product + po_item to every form
    for form in fs.forms:
        form.instance.product = po_item.product
        form.instance.po_item = po_item
        form.po_item = po_item

    fs.empty_form.instance.product = po_item.product
    fs.empty_form.instance.po_item = po_item

    return fs


# ============================================================
# GRN MATERIAL ITEM FORM (flat formset — kept for compatibility)
# ============================================================

class GoodsReceiptItemForm(forms.ModelForm):
    class Meta:
        model = GoodsReceiptItem
        fields = [
            "po_item", "product", "grade", "batch_lot_number", "rate",
            "received_quantity", "accepted_quantity",
            "rejected_quantity", "deviation_quantity",
            "material_status", "remarks",
        ]
        widgets = {
            "batch_lot_number": forms.TextInput(
                attrs={"placeholder": "Enter batch / lot number"}
            ),
            "rate": forms.NumberInput(attrs={
                "step": "0.01", "min": "0",
                "placeholder": "Rate", "class": "rate-input",
            }),
            "received_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0.001",
                "placeholder": "Received Qty", "class": "received-qty",
            }),
            "accepted_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
                "placeholder": "Accepted Qty", "class": "accepted-qty",
            }),
            "rejected_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
                "placeholder": "Rejected Qty", "class": "rejected-qty",
            }),
            "deviation_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
                "placeholder": "Deviation Qty", "class": "deviation-qty",
            }),
            "material_status": forms.HiddenInput(),
            "remarks": forms.Textarea(
                attrs={"rows": 2, "placeholder": "Material remarks"}
            ),
        }
        labels = {
            "po_item": "PO Item",
            "product": "Material",
            "grade": "Grade",
            "batch_lot_number": "Batch / Lot Number",
            "rate": "Rate (₹)",
            "received_quantity": "Received Qty",
            "accepted_quantity": "Accepted Qty",
            "rejected_quantity": "Rejected Qty",
            "deviation_quantity": "Deviation Qty",
            "material_status": "Material Status",
            "remarks": "Remarks",
        }

    def __init__(self, *args, **kwargs):
        product_q = kwargs.pop("product_q", "")
        purchase_order = kwargs.pop("purchase_order", None)
        super().__init__(*args, **kwargs)
        self._purchase_order = purchase_order

        products = Product.objects.all().order_by("code")
        if product_q:
            products = products.filter(
                Q(code__icontains=product_q) | Q(name__icontains=product_q)
            )
        if self.instance and self.instance.product_id:
            selected_product = Product.objects.filter(
                pk=self.instance.product_id
            )
            products = selected_product | products
        self.fields["product"].queryset = (
            products.distinct().order_by("code")
        )
        self.fields["product"].empty_label = "Select Material"
        self.fields["product"].required = True

        po_items = PurchaseOrderItem.objects.select_related(
            "purchase_order", "product",
        )
        if purchase_order is not None:
            po_items = po_items.filter(purchase_order=purchase_order)
        if self.instance and self.instance.po_item_id:
            po_items = po_items | PurchaseOrderItem.objects.filter(
                pk=self.instance.po_item_id
            ).select_related("purchase_order", "product")
        self.fields["po_item"].queryset = (
            po_items.distinct().order_by("id")
        )
        self.fields["po_item"].required = False
        self.fields["po_item"].empty_label = "— Optional —"
        style_form(self)

    def clean(self):
        cleaned = super().clean()
        received = cleaned.get("received_quantity")
        if received is None:
            return cleaned

        accepted = cleaned.get("accepted_quantity") or ZERO
        rejected = cleaned.get("rejected_quantity") or ZERO
        deviation = cleaned.get("deviation_quantity") or ZERO
        rate = cleaned.get("rate")

        if rate is not None and rate < Decimal("0.00"):
            self.add_error("rate", "Rate cannot be negative.")
            return cleaned

        if received <= ZERO:
            self.add_error(
                "received_quantity",
                "Received quantity must be greater than zero.",
            )
            return cleaned
        if any(v < ZERO for v in (accepted, rejected, deviation)):
            for fn, v in (
                ("accepted_quantity", accepted),
                ("rejected_quantity", rejected),
                ("deviation_quantity", deviation),
            ):
                if v < ZERO:
                    self.add_error(fn, "Quantity cannot be negative.")
            return cleaned

        if accepted + rejected + deviation != received:
            self.add_error(
                "received_quantity",
                "Accepted + rejected + deviation must equal received quantity.",
            )
            return cleaned

        po_item = cleaned.get("po_item")
        product = cleaned.get("product")
        if po_item:
            if product and po_item.product_id != product.pk:
                self.add_error(
                    "product",
                    "Selected material does not match the PO item.",
                )
                return cleaned
            pending = po_item.pending_quantity
            if (self.instance and self.instance.pk
                    and self.instance.po_item_id == po_item.pk):
                pending += self.instance.received_quantity or ZERO
            if received > pending:
                self.add_error(
                    "received_quantity",
                    f"Cannot receive more than pending PO quantity "
                    f"({pending}).",
                )
                return cleaned

        if accepted == received:
            cleaned["material_status"] = "ACCEPTED"
        elif rejected == received:
            cleaned["material_status"] = "REJECTED"
        elif deviation == received:
            cleaned["material_status"] = "DEVIATION"
        else:
            cleaned["material_status"] = "PARTIAL"
        return cleaned


class BaseGoodsReceiptItemFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        valid_items = 0
        seen_po_items = {}
        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue
            data = form.cleaned_data
            if not data or data.get("DELETE"):
                continue
            product = data.get("product")
            received = data.get("received_quantity")
            po_item = data.get("po_item")
            if not product and received is None:
                continue
            if not product:
                raise ValidationError(
                    "Select a material for every entered row."
                )
            if received is None:
                raise ValidationError(
                    "Enter received quantity for every material."
                )
            if po_item:
                if po_item.pk in seen_po_items:
                    raise ValidationError(
                        f"PO item '{po_item}' selected more than once."
                    )
                seen_po_items[po_item.pk] = form
            valid_items += 1
        if valid_items == 0:
            raise ValidationError(
                "Add at least one valid material to the GRN."
            )


GoodsReceiptItemFormSet = inlineformset_factory(
    parent_model=GoodsReceipt, model=GoodsReceiptItem,
    form=GoodsReceiptItemForm, formset=BaseGoodsReceiptItemFormSet,
    extra=1, can_delete=True,
)


# ============================================================
# BILLING UPDATE FORM
# ============================================================

class BillingUpdateForm(forms.ModelForm):
    class Meta:
        model = GoodsReceiptItem
        fields = [
            "billing_option", "billed_quantity",
            "invoice_number", "invoice_date",
        ]
        widgets = {
            "billing_option": forms.Select(attrs={"class": "billing-option"}),
            "billed_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
                "placeholder": "Billed Qty",
            }),
            "invoice_number": forms.TextInput(
                attrs={"placeholder": "Invoice number"}
            ),
            "invoice_date": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {
            "billing_option": "Billing Option",
            "billed_quantity": "Billed Quantity",
            "invoice_number": "Invoice Number",
            "invoice_date": "Invoice Date",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["billing_option"].required = True
        style_form(self)

    def clean_billed_quantity(self):
        billed = self.cleaned_data.get("billed_quantity")
        if billed is None:
            return ZERO
        if billed < ZERO:
            raise ValidationError("Billed quantity cannot be negative.")
        if (self.instance and self.instance.pk
                and billed > self.instance.received_quantity):
            raise ValidationError(
                "Billed quantity cannot exceed received quantity "
                f"({self.instance.received_quantity})."
            )
        return billed

    def clean(self):
        cleaned = super().clean()
        billing_option = cleaned.get("billing_option")
        billed = cleaned.get("billed_quantity") or ZERO
        invoice_number = (cleaned.get("invoice_number") or "").strip()
        invoice_date = cleaned.get("invoice_date")

        if billing_option == "UNBILLED":
            if billed > ZERO:
                self.add_error(
                    "billed_quantity",
                    "Billed quantity must be zero when Unbilled is selected.",
                )
            cleaned["invoice_number"] = ""
            cleaned["invoice_date"] = None
        elif billing_option == "BILL":
            if billed <= ZERO:
                self.add_error(
                    "billed_quantity",
                    "Enter a billed quantity greater than zero.",
                )
            if not invoice_number:
                self.add_error(
                    "invoice_number", "Invoice number is required.",
                )
            if not invoice_date:
                self.add_error(
                    "invoice_date", "Invoice date is required.",
                )
        return cleaned

    def save(self, commit=True):
        item = super().save(commit=False)
        if not commit:
            return item
        if item.receipt.status != "COMPLETED":
            raise ValidationError(
                "Billing updates through this form are allowed "
                "only for completed GRNs."
            )
        item.save(update_fields=[
            "billing_option", "billed_quantity",
            "invoice_number", "invoice_date",
        ])
        return item



        