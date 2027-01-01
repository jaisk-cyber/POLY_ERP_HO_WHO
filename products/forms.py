



# # # # # from decimal import Decimal

# # # # # from django import forms
# # # # # from django.core.exceptions import ValidationError

# # # # # from .models import Product


# # # # # class ProductForm(forms.ModelForm):

# # # # #     class Meta:
# # # # #         model = Product

# # # # #         fields = [
# # # # #             # Basic Details
# # # # #             "code",
# # # # #             "name",
# # # # #             "condition",
# # # # #             "form",
# # # # #             "desc",
# # # # #             "brand",
# # # # #             "manufacturer",
# # # # #             "grade",
# # # # #             "core_group",
# # # # #             "status",
# # # # #             "colour",

# # # # #             # Technical Details
# # # # #             "mfi",
# # # # #             "mfi_condition",
# # # # #             "density",
# # # # #             "impact_strength",
# # # # #             "tensile_strength",
# # # # #             "flexural_modulus",
# # # # #             "hdt",
# # # # #             "flame_rating",
# # # # #             "filler_percent",
# # # # #             "moisture_percent",
# # # # #             "technical_notes",

# # # # #             # Technical Availability
# # # # #             "has_mfi",
# # # # #             "has_density",
# # # # #             "has_impact",
# # # # #             "has_tensile",
# # # # #             "has_flexural",
# # # # #             "has_hdt",
# # # # #             "has_flame_rating",

# # # # #             # Document Availability
# # # # #             "has_tds",
# # # # #             "has_rohs",
# # # # #             "has_ul",
# # # # #             "has_reach",
# # # # #             "has_nfs",
# # # # #             "has_other_docs",

# # # # #             # Stock Details
# # # # #             "base_uom",
# # # # #             "warehouse",
# # # # #             "opening_stock",
# # # # #             "minimum_stock",
# # # # #             "reorder_quantity",
# # # # #             "available_to_sell",
# # # # #             "batch_lot_number",
# # # # #             "batch_tracking",
# # # # #             "qc_required",
# # # # #         ]

# # # # #         widgets = {
# # # # #             "code": forms.TextInput(attrs={
# # # # #                 "placeholder": "Example: ABS-0001",
# # # # #                 "autocomplete": "off",
# # # # #             }),

# # # # #             "name": forms.TextInput(attrs={
# # # # #                 "placeholder": "Enter product name",
# # # # #             }),

# # # # #             "desc": forms.Textarea(attrs={
# # # # #                 "rows": 3,
# # # # #                 "placeholder": "Enter product description",
# # # # #             }),

# # # # #             "technical_notes": forms.Textarea(attrs={
# # # # #                 "rows": 3,
# # # # #                 "placeholder": "Enter technical notes",
# # # # #             }),

# # # # #             "mfi": forms.NumberInput(attrs={
# # # # #                 "step": "0.001",
# # # # #                 "placeholder": "Enter MFI",
# # # # #             }),

# # # # #             "density": forms.NumberInput(attrs={
# # # # #                 "step": "0.0001",
# # # # #                 "placeholder": "Enter density",
# # # # #             }),

# # # # #             "filler_percent": forms.NumberInput(attrs={
# # # # #                 "step": "0.01",
# # # # #                 "placeholder": "Enter filler percentage",
# # # # #             }),

# # # # #             "moisture_percent": forms.NumberInput(attrs={
# # # # #                 "step": "0.01",
# # # # #                 "placeholder": "Enter moisture percentage",
# # # # #             }),

# # # # #             "opening_stock": forms.NumberInput(attrs={
# # # # #                 "step": "0.001",
# # # # #                 "min": "0",
# # # # #             }),

# # # # #             "minimum_stock": forms.NumberInput(attrs={
# # # # #                 "step": "0.001",
# # # # #                 "min": "0",
# # # # #             }),

# # # # #             "reorder_quantity": forms.NumberInput(attrs={
# # # # #                 "step": "0.001",
# # # # #                 "min": "0",
# # # # #             }),

# # # # #             "available_to_sell": forms.NumberInput(attrs={
# # # # #                 "step": "0.001",
# # # # #                 "readonly": "readonly",
# # # # #             }),

# # # # #             "batch_lot_number": forms.TextInput(attrs={
# # # # #                 "placeholder": "Enter batch / lot number",
# # # # #             }),
# # # # #         }

# # # # #     def __init__(self, *args, **kwargs):
# # # # #         allowed_warehouses = kwargs.pop("allowed_warehouses", None)

# # # # #         super().__init__(*args, **kwargs)

# # # # #         # Apply common CSS classes.
# # # # #         for name, field in self.fields.items():

# # # # #             if isinstance(field.widget, forms.CheckboxInput):
# # # # #                 field.widget.attrs["class"] = "check-control"
# # # # #             else:
# # # # #                 field.widget.attrs["class"] = "form-control"

# # # # #         # Product code instructions.
# # # # #         self.fields["code"].help_text = (
# # # # #             "Product code must be unique. Example: ABS-0001."
# # # # #         )

# # # # #         # Live stock is calculated from WarehouseStock movements.
# # # # #         self.fields["available_to_sell"].disabled = True
# # # # #         self.fields["available_to_sell"].required = False
# # # # #         self.fields["available_to_sell"].help_text = (
# # # # #             "Read-only. Live available stock is calculated from the "
# # # # #             "warehouse stock ledger."
# # # # #         )

# # # # #         # Do not display legacy document reference fields.
# # # # #         for field_name in (
# # # # #             "doc_tds",
# # # # #             "doc_rohs",
# # # # #             "doc_ul",
# # # # #             "doc_reach",
# # # # #             "doc_nfs",
# # # # #             "doc_others",
# # # # #         ):
# # # # #             self.fields.pop(field_name, None)

# # # # #         # Restrict warehouse selection for non-admin users.
# # # # #         if allowed_warehouses is not None:
# # # # #             warehouse_field = self.fields["warehouse"]

# # # # #             warehouse_field.choices = [
# # # # #                 ("", "---------")
# # # # #             ] + [
# # # # #                 (warehouse, warehouse)
# # # # #                 for warehouse in allowed_warehouses
# # # # #             ]

# # # # #             warehouse_field.required = True

# # # # #             # On edit, don't silently change an existing warehouse
# # # # #             # that the user is not allowed to access.
# # # # #             if (
# # # # #                 self.instance.pk
# # # # #                 and self.instance.warehouse not in allowed_warehouses
# # # # #             ):
# # # # #                 warehouse_field.disabled = True

# # # # #         # Add useful labels.
# # # # #         self.fields["desc"].label = "Description"
# # # # #         self.fields["core_group"].label = "Core Group"
# # # # #         self.fields["base_uom"].label = "Base Unit of Measure"
# # # # #         self.fields["opening_stock"].label = "Opening Stock"
# # # # #         self.fields["minimum_stock"].label = "Minimum Stock"
# # # # #         self.fields["reorder_quantity"].label = "Reorder Quantity"

# # # # #     def clean_code(self):
# # # # #         code = self.cleaned_data.get("code", "").strip().upper()

# # # # #         if not code:
# # # # #             raise ValidationError("Product code is required.")

# # # # #         existing = Product.objects.filter(code__iexact=code)

# # # # #         if self.instance.pk:
# # # # #             existing = existing.exclude(pk=self.instance.pk)

# # # # #         if existing.exists():
# # # # #             raise ValidationError(
# # # # #                 "This product code already exists."
# # # # #             )

# # # # #         return code

# # # # #     def clean_name(self):
# # # # #         name = self.cleaned_data.get("name", "").strip()

# # # # #         if not name:
# # # # #             raise ValidationError("Product name is required.")

# # # # #         return name

# # # # #     def clean(self):
# # # # #         cleaned_data = super().clean()

# # # # #         quantity_fields = [
# # # # #             "opening_stock",
# # # # #             "minimum_stock",
# # # # #             "reorder_quantity",
# # # # #         ]

# # # # #         for field_name in quantity_fields:
# # # # #             value = cleaned_data.get(field_name)

# # # # #             if value is not None and value < Decimal("0"):
# # # # #                 self.add_error(
# # # # #                     field_name,
# # # # #                     "Quantity cannot be negative."
# # # # #                 )

# # # # #         filler = cleaned_data.get("filler_percent")
# # # # #         moisture = cleaned_data.get("moisture_percent")

# # # # #         if filler is not None and not (0 <= filler <= 100):
# # # # #             self.add_error(
# # # # #                 "filler_percent",
# # # # #                 "Filler percentage must be between 0 and 100."
# # # # #             )

# # # # #         if moisture is not None and not (0 <= moisture <= 100):
# # # # #             self.add_error(
# # # # #                 "moisture_percent",
# # # # #                 "Moisture percentage must be between 0 and 100."
# # # # #             )

# # # # #         return cleaned_data
















# # # # from decimal import Decimal

# # # # from django import forms
# # # # from django.core.exceptions import ValidationError

# # # # from .models import Product


# # # # # ---------------------------------------------------------
# # # # # PRODUCT FORM FIELD GROUPS
# # # # # These must be outside ProductForm so Meta can use them.
# # # # # ---------------------------------------------------------

# # # # BASIC_FIELDS = [
# # # #     "name",
# # # #     "material_type",
# # # #     "condition",
# # # #     "form",
# # # #     "desc",
# # # #     "brand",
# # # #     "manufacturer",
# # # #     "grade",
# # # #     "core_group",
# # # #     "status",
# # # #     "colour",
# # # # ]

# # # # TECHNICAL_FIELDS = [
# # # #     "mfi",
# # # #     "mfi_condition",
# # # #     "density",
# # # #     "impact_strength",
# # # #     "tensile_strength",
# # # #     "flexural_modulus",
# # # #     "hdt",
# # # #     "flame_rating",
# # # #     "filler_percent",
# # # #     "moisture_percent",
# # # #     "technical_notes",
# # # #     "has_mfi",
# # # #     "has_density",
# # # #     "has_impact",
# # # #     "has_tensile",
# # # #     "has_flexural",
# # # #     "has_hdt",
# # # #     "has_flame_rating",
# # # # ]

# # # # DOCUMENT_FIELDS = [
# # # #     "has_tds",
# # # #     "has_rohs",
# # # #     "has_ul",
# # # #     "has_reach",
# # # #     "has_nfs",
# # # #     "has_other_docs",
# # # # ]

# # # # STOCK_FIELDS = [
# # # #     "base_uom",
# # # #     "warehouse",
# # # #     "opening_stock",
# # # #     "minimum_stock",
# # # #     "reorder_quantity",
# # # #     # "available_to_sell",
# # # #     "batch_lot_number",
# # # #     "batch_tracking",
# # # #     "qc_required",
# # # # ]


# # # # class ProductForm(forms.ModelForm):

# # # #     class Meta:
# # # #         model = Product

# # # #         # Product code is generated automatically in views.py.
# # # #         fields = (
# # # #             BASIC_FIELDS
# # # #             + TECHNICAL_FIELDS
# # # #             + DOCUMENT_FIELDS
# # # #             + STOCK_FIELDS
# # # #         )

# # # #         widgets = {
# # # #             "name": forms.TextInput(attrs={
# # # #                 "placeholder": "Enter product name",
# # # #             }),

# # # #             "material_type": forms.Select(),

# # # #             "desc": forms.Textarea(attrs={
# # # #                 "rows": 3,
# # # #                 "placeholder": "Enter product description",
# # # #             }),

# # # #             "technical_notes": forms.Textarea(attrs={
# # # #                 "rows": 3,
# # # #                 "placeholder": "Enter technical notes",
# # # #             }),

# # # #             "mfi": forms.NumberInput(attrs={
# # # #                 "step": "0.001",
# # # #                 "placeholder": "Enter MFI",
# # # #             }),

# # # #             "density": forms.NumberInput(attrs={
# # # #                 "step": "0.0001",
# # # #                 "placeholder": "Enter density",
# # # #             }),

# # # #             "filler_percent": forms.NumberInput(attrs={
# # # #                 "step": "0.01",
# # # #                 "min": "0",
# # # #                 "max": "100",
# # # #             }),

# # # #             "moisture_percent": forms.NumberInput(attrs={
# # # #                 "step": "0.01",
# # # #                 "min": "0",
# # # #                 "max": "100",
# # # #             }),

# # # #             "opening_stock": forms.NumberInput(attrs={
# # # #                 "step": "0.001",
# # # #                 "min": "0",
# # # #             }),

# # # #             "minimum_stock": forms.NumberInput(attrs={
# # # #                 "step": "0.001",
# # # #                 "min": "0",
# # # #             }),

# # # #             "reorder_quantity": forms.NumberInput(attrs={
# # # #                 "step": "0.001",
# # # #                 "min": "0",
# # # #             }),

# # # #             "available_to_sell": forms.NumberInput(attrs={
# # # #                 "step": "0.001",
# # # #                 "readonly": "readonly",
# # # #             }),

# # # #             "batch_lot_number": forms.TextInput(attrs={
# # # #                 "placeholder": "Enter batch / lot number",
# # # #             }),
# # # #         }

# # # #     def __init__(self, *args, allowed_warehouses=None, **kwargs):
# # # #         super().__init__(*args, **kwargs)

# # # #         # Make field groups available to product_form.html.
# # # #         self.basic_fields = [self[name] for name in BASIC_FIELDS]
# # # #         self.technical_fields = [self[name] for name in TECHNICAL_FIELDS]
# # # #         self.document_fields = [self[name] for name in DOCUMENT_FIELDS]
# # # #         self.stock_fields = [self[name] for name in STOCK_FIELDS]

# # # #         # Common CSS classes.
# # # #         for name, field in self.fields.items():
# # # #             if isinstance(field.widget, forms.CheckboxInput):
# # # #                 field.widget.attrs["class"] = "check-control"
# # # #             else:
# # # #                 field.widget.attrs["class"] = "form-control"

# # # #         # Labels.
# # # #         labels = {
# # # #             "name": "Product Name",
# # # #             "material_type": "Material Type",
# # # #             "condition": "Material Condition",
# # # #             "form": "Product Form",
# # # #             "desc": "Description",
# # # #             "core_group": "Core Parent Group",
# # # #             "mfi": "MFI",
# # # #             "mfi_condition": "MFI Test Condition",
# # # #             "density": "Density",
# # # #             "impact_strength": "Impact Strength",
# # # #             "tensile_strength": "Tensile Strength",
# # # #             "flexural_modulus": "Flexural Modulus",
# # # #             "hdt": "HDT",
# # # #             "flame_rating": "Flame Rating",
# # # #             "filler_percent": "Filler Percentage",
# # # #             "moisture_percent": "Moisture Percentage",
# # # #             "has_mfi": "MFI Details Available",
# # # #             "has_density": "Density Details Available",
# # # #             "has_impact": "Impact Details Available",
# # # #             "has_tensile": "Tensile Details Available",
# # # #             "has_flexural": "Flexural Details Available",
# # # #             "has_hdt": "HDT Details Available",
# # # #             "has_flame_rating": "Flame Rating Available",
# # # #             "has_tds": "TDS Available",
# # # #             "has_rohs": "RoHS Available",
# # # #             "has_ul": "UL Available",
# # # #             "has_reach": "REACH Available",
# # # #             "has_nfs": "NFS Available",
# # # #             "has_other_docs": "Other Documents Available",
# # # #             "base_uom": "Base Unit",
# # # #             "warehouse": "Default Warehouse",
# # # #             "opening_stock": "Opening Stock",
# # # #             "minimum_stock": "Minimum Stock",
# # # #             "reorder_quantity": "Reorder Quantity",
# # # #             "available_to_sell": "Available to Sell",
# # # #             "batch_lot_number": "Batch / Lot Number",
# # # #             "batch_tracking": "Batch Tracking Required",
# # # #             "qc_required": "Quality Check Required",
# # # #         }

# # # #         for field_name, label in labels.items():
# # # #             if field_name in self.fields:
# # # #                 self.fields[field_name].label = label

# # # #         # Material Type dropdown.
# # # #         self.fields["material_type"].required = False
# # # #         self.fields["material_type"].help_text = (
# # # #             "Select the polymer material type from the dropdown."
# # # #         )

# # # #         # Opening stock instructions.
# # # #         self.fields["opening_stock"].help_text = (
# # # #             "Opening quantity for the selected default warehouse."
# # # #         )

# # # #         # Live stock is calculated from WarehouseStock.
# # # #         self.fields["available_to_sell"].disabled = True
# # # #         self.fields["available_to_sell"].required = False
# # # #         self.fields["available_to_sell"].help_text = (
# # # #             "Read-only. Available stock is calculated from the "
# # # #             "warehouse stock ledger."
# # # #         )

# # # #         # Restrict warehouse options for permitted users.
# # # #         if allowed_warehouses is not None:
# # # #             allowed_values = set(allowed_warehouses)

# # # #             self.fields["warehouse"].choices = [
# # # #                 ("", "Select Warehouse")
# # # #             ] + [
# # # #                 (value, label)
# # # #                 for value, label in Product.WAREHOUSE_CHOICES
# # # #                 if value in allowed_values
# # # #             ]

# # # #             # Do not allow an unauthorized user to change
# # # #             # an existing product's warehouse.
# # # #             if (
# # # #                 self.instance.pk
# # # #                 and self.instance.warehouse not in allowed_values
# # # #             ):
# # # #                 self.fields["warehouse"].disabled = True

# # # #     def clean_name(self):
# # # #         name = (self.cleaned_data.get("name") or "").strip()

# # # #         if not name:
# # # #             raise ValidationError("Product name is required.")

# # # #         return name

# # # #     def clean_material_type(self):
# # # #         return (self.cleaned_data.get("material_type") or "").strip()

# # # #     def clean(self):
# # # #         cleaned_data = super().clean()

# # # #         # Quantities cannot be negative.
# # # #         non_negative_fields = [
# # # #             "opening_stock",
# # # #             "minimum_stock",
# # # #             "reorder_quantity",
# # # #         ]

# # # #         for field_name in non_negative_fields:
# # # #             value = cleaned_data.get(field_name)

# # # #             if value is not None and value < Decimal("0"):
# # # #                 self.add_error(
# # # #                     field_name,
# # # #                     "Quantity cannot be negative.",
# # # #                 )

# # # #         # Percentages must be between 0 and 100.
# # # #         percentage_fields = [
# # # #             "filler_percent",
# # # #             "moisture_percent",
# # # #         ]

# # # #         for field_name in percentage_fields:
# # # #             value = cleaned_data.get(field_name)

# # # #             if value is not None:
# # # #                 if value < Decimal("0") or value > Decimal("100"):
# # # #                     self.add_error(
# # # #                         field_name,
# # # #                         "Percentage must be between 0 and 100.",
# # # #                     )

# # # #         return cleaned_data

















# # # from decimal import Decimal

# # # from django import forms
# # # from django.core.exceptions import ValidationError
# # # from django.forms import inlineformset_factory

# # # from .models import Product, WarehouseStock


# # # # ---------------------------------------------------------
# # # # PRODUCT FORM FIELD GROUPS
# # # # These must be outside ProductForm so Meta can use them.
# # # # ---------------------------------------------------------

# # # BASIC_FIELDS = [
# # #     "name",
# # #     "material_type",
# # #     "condition",
# # #     "form",
# # #     "desc",
# # #     "brand",
# # #     "manufacturer",
# # #     "grade",
# # #     "core_group",
# # #     "status",
# # #     "colour",
# # # ]

# # # TECHNICAL_FIELDS = [
# # #     "mfi",
# # #     "mfi_condition",
# # #     "density",
# # #     "impact_strength",
# # #     "tensile_strength",
# # #     "flexural_modulus",
# # #     "hdt",
# # #     "flame_rating",
# # #     "filler_percent",
# # #     "moisture_percent",
# # #     "technical_notes",
# # #     "has_mfi",
# # #     "has_density",
# # #     "has_impact",
# # #     "has_tensile",
# # #     "has_flexural",
# # #     "has_hdt",
# # #     "has_flame_rating",
# # # ]

# # # DOCUMENT_FIELDS = [
# # #     "has_tds",
# # #     "has_rohs",
# # #     "has_ul",
# # #     "has_reach",
# # #     "has_nfs",
# # #     "has_other_docs",
# # # ]

# # # STOCK_FIELDS = [
# # #     "base_uom",
# # #     "warehouse",
# # #     "opening_stock",
# # #     "minimum_stock",
# # #     "reorder_quantity",
# # #     "batch_lot_number",
# # #     "batch_tracking",
# # #     "qc_required",
# # # ]


# # # class ProductForm(forms.ModelForm):

# # #     class Meta:
# # #         model = Product

# # #         # Product code is generated automatically in views.py.
# # #         fields = (
# # #             BASIC_FIELDS
# # #             + TECHNICAL_FIELDS
# # #             + DOCUMENT_FIELDS
# # #             + STOCK_FIELDS
# # #         )

# # #         widgets = {
# # #             "name": forms.TextInput(attrs={
# # #                 "placeholder": "Enter product name",
# # #             }),

# # #             "material_type": forms.Select(),

# # #             "desc": forms.Textarea(attrs={
# # #                 "rows": 3,
# # #                 "placeholder": "Enter product description",
# # #             }),

# # #             "technical_notes": forms.Textarea(attrs={
# # #                 "rows": 3,
# # #                 "placeholder": "Enter technical notes",
# # #             }),

# # #             "mfi": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "placeholder": "Enter MFI",
# # #             }),

# # #             "density": forms.NumberInput(attrs={
# # #                 "step": "0.0001",
# # #                 "placeholder": "Enter density",
# # #             }),

# # #             "filler_percent": forms.NumberInput(attrs={
# # #                 "step": "0.01",
# # #                 "min": "0",
# # #                 "max": "100",
# # #             }),

# # #             "moisture_percent": forms.NumberInput(attrs={
# # #                 "step": "0.01",
# # #                 "min": "0",
# # #                 "max": "100",
# # #             }),

# # #             "opening_stock": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "min": "0",
# # #             }),

# # #             "minimum_stock": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "min": "0",
# # #             }),

# # #             "reorder_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "min": "0",
# # #             }),

# # #             "batch_lot_number": forms.TextInput(attrs={
# # #                 "placeholder": "Enter batch / lot number",
# # #             }),
# # #         }

# # #     def __init__(self, *args, allowed_warehouses=None, **kwargs):
# # #         super().__init__(*args, **kwargs)

# # #         # Make field groups available to product_form.html.
# # #         self.basic_fields = [self[name] for name in BASIC_FIELDS]
# # #         self.technical_fields = [self[name] for name in TECHNICAL_FIELDS]
# # #         self.document_fields = [self[name] for name in DOCUMENT_FIELDS]
# # #         self.stock_fields = [self[name] for name in STOCK_FIELDS]

# # #         # Common CSS classes.
# # #         for name, field in self.fields.items():
# # #             if isinstance(field.widget, forms.CheckboxInput):
# # #                 field.widget.attrs["class"] = "check-control"
# # #             else:
# # #                 field.widget.attrs["class"] = "form-control"

# # #         # Labels.
# # #         labels = {
# # #             "name": "Product Name",
# # #             "material_type": "Material Type",
# # #             "condition": "Material Condition",
# # #             "form": "Product Form",
# # #             "desc": "Description",
# # #             "core_group": "Core Parent Group",
# # #             "mfi": "MFI",
# # #             "mfi_condition": "MFI Test Condition",
# # #             "density": "Density",
# # #             "impact_strength": "Impact Strength",
# # #             "tensile_strength": "Tensile Strength",
# # #             "flexural_modulus": "Flexural Modulus",
# # #             "hdt": "HDT",
# # #             "flame_rating": "Flame Rating",
# # #             "filler_percent": "Filler Percentage",
# # #             "moisture_percent": "Moisture Percentage",
# # #             "has_mfi": "MFI Details Available",
# # #             "has_density": "Density Details Available",
# # #             "has_impact": "Impact Details Available",
# # #             "has_tensile": "Tensile Details Available",
# # #             "has_flexural": "Flexural Details Available",
# # #             "has_hdt": "HDT Details Available",
# # #             "has_flame_rating": "Flame Rating Available",
# # #             "has_tds": "TDS Available",
# # #             "has_rohs": "RoHS Available",
# # #             "has_ul": "UL Available",
# # #             "has_reach": "REACH Available",
# # #             "has_nfs": "NFS Available",
# # #             "has_other_docs": "Other Documents Available",
# # #             "base_uom": "Base Unit",
# # #             "warehouse": "Default Warehouse",
# # #             "opening_stock": "Opening Stock",
# # #             "minimum_stock": "Minimum Stock",
# # #             "reorder_quantity": "Reorder Quantity",
# # #             "batch_lot_number": "Batch / Lot Number",
# # #             "batch_tracking": "Batch Tracking Required",
# # #             "qc_required": "Quality Check Required",
# # #         }

# # #         for field_name, label in labels.items():
# # #             if field_name in self.fields:
# # #                 self.fields[field_name].label = label

# # #         # Material Type dropdown.
# # #         self.fields["material_type"].required = False
# # #         self.fields["material_type"].help_text = (
# # #             "Select the polymer material type from the dropdown."
# # #         )

# # #         # Opening stock instructions.
# # #         self.fields["opening_stock"].help_text = (
# # #             "Opening quantity for the selected default warehouse."
# # #         )

# # #         # Restrict warehouse options for permitted users.
# # #         if allowed_warehouses is not None:
# # #             allowed_values = set(allowed_warehouses)

# # #             self.fields["warehouse"].choices = [
# # #                 ("", "Select Warehouse")
# # #             ] + [
# # #                 (value, label)
# # #                 for value, label in Product.WAREHOUSE_CHOICES
# # #                 if value in allowed_values
# # #             ]

# # #             # Do not allow an unauthorized user to change
# # #             # an existing product's warehouse.
# # #             if (
# # #                 self.instance.pk
# # #                 and self.instance.warehouse not in allowed_values
# # #             ):
# # #                 self.fields["warehouse"].disabled = True

# # #     def clean_name(self):
# # #         name = (self.cleaned_data.get("name") or "").strip()

# # #         if not name:
# # #             raise ValidationError("Product name is required.")

# # #         return name

# # #     def clean_material_type(self):
# # #         return (self.cleaned_data.get("material_type") or "").strip()

# # #     def clean(self):
# # #         cleaned_data = super().clean()

# # #         # Quantities cannot be negative.
# # #         non_negative_fields = [
# # #             "opening_stock",
# # #             "minimum_stock",
# # #             "reorder_quantity",
# # #         ]

# # #         for field_name in non_negative_fields:
# # #             value = cleaned_data.get(field_name)

# # #             if value is not None and value < Decimal("0"):
# # #                 self.add_error(
# # #                     field_name,
# # #                     "Quantity cannot be negative.",
# # #                 )

# # #         # Percentages must be between 0 and 100.
# # #         percentage_fields = [
# # #             "filler_percent",
# # #             "moisture_percent",
# # #         ]

# # #         for field_name in percentage_fields:
# # #             value = cleaned_data.get(field_name)

# # #             if value is not None:
# # #                 if value < Decimal("0") or value > Decimal("100"):
# # #                     self.add_error(
# # #                         field_name,
# # #                         "Percentage must be between 0 and 100.",
# # #                     )

# # #         return cleaned_data


# # # # ---------------------------------------------------------
# # # # PER-WAREHOUSE STOCK FORMSET
# # # # ---------------------------------------------------------

# # # class WarehouseStockForm(forms.ModelForm):
# # #     class Meta:
# # #         model = WarehouseStock
# # #         fields = [
# # #             "warehouse",
# # #             "opening_stock",
# # #             "minimum_stock",
# # #             "reorder_quantity",
# # #         ]
# # #         widgets = {
# # #             "opening_stock": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "min": "0",
# # #             }),
# # #             "minimum_stock": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "min": "0",
# # #             }),
# # #             "reorder_quantity": forms.NumberInput(attrs={
# # #                 "step": "0.001",
# # #                 "min": "0",
# # #             }),
# # #         }

# # #     def __init__(self, *args, **kwargs):
# # #         super().__init__(*args, **kwargs)
# # #         for field in self.fields.values():
# # #             field.widget.attrs["class"] = "form-control"
# # #         self.fields["warehouse"].widget.attrs["class"] = "form-control"

# # #     def clean_opening_stock(self):
# # #         value = self.cleaned_data.get("opening_stock")
# # #         if value is None:
# # #             return value
# # #         if value < 0:
# # #             raise ValidationError("Opening stock cannot be negative.")

# # #         # Do not allow editing an opening stock if movements
# # #         # already exist for this warehouse.
# # #         if self.instance and self.instance.pk:
# # #             if self.instance.movements.exists():
# # #                 original = (
# # #                     WarehouseStock.objects
# # #                     .filter(pk=self.instance.pk)
# # #                     .values_list("opening_stock", flat=True)
# # #                     .first()
# # #                 )
# # #                 if original is not None and value != original:
# # #                     raise ValidationError(
# # #                         "Opening stock cannot be changed after stock "
# # #                         "movements exist for this warehouse."
# # #                     )
# # #         return value


# # # WarehouseStockFormSet = inlineformset_factory(
# # #     Product,
# # #     WarehouseStock,
# # #     form=WarehouseStockForm,
# # #     extra=1,
# # #     can_delete=True,
# # #     min_num=0,
# # #     validate_min=False,
# # # )















# # from decimal import Decimal

# # from django import forms
# # from django.core.exceptions import ValidationError
# # from django.forms import inlineformset_factory

# # from .models import Product, WarehouseStock


# # # ---------------------------------------------------------
# # # PRODUCT FORM FIELD GROUPS
# # # ---------------------------------------------------------

# # BASIC_FIELDS = [
# #     "name",
# #     "material_type",
# #     "condition",
# #     "form",
# #     "desc",
# #     "brand",
# #     "manufacturer",
# #     "grade",
# #     "core_group",
# #     "status",
# #     "colour",
# # ]

# # TECHNICAL_FIELDS = [
# #     "mfi",
# #     "mfi_condition",
# #     "density",
# #     "impact_strength",
# #     "tensile_strength",
# #     "flexural_modulus",
# #     "hdt",
# #     "flame_rating",
# #     "filler_percent",
# #     "moisture_percent",
# #     "technical_notes",
# #     "has_mfi",
# #     "has_density",
# #     "has_impact",
# #     "has_tensile",
# #     "has_flexural",
# #     "has_hdt",
# #     "has_flame_rating",
# # ]

# # DOCUMENT_FIELDS = [
# #     "has_tds",
# #     "has_rohs",
# #     "has_ul",
# #     "has_reach",
# #     "has_nfs",
# #     "has_other_docs",
# # ]

# # STOCK_FIELDS = [
# #     "base_uom",
# #     "warehouse",
# #     "opening_stock",
# #     "minimum_stock",
# #     "reorder_quantity",
# #     "batch_lot_number",
# #     "batch_tracking",
# #     "qc_required",
# # ]


# # class ProductForm(forms.ModelForm):

# #     class Meta:
# #         model = Product
# #         fields = (
# #             BASIC_FIELDS
# #             + TECHNICAL_FIELDS
# #             + DOCUMENT_FIELDS
# #             + STOCK_FIELDS
# #         )
# #         widgets = {
# #             "name": forms.TextInput(attrs={
# #                 "placeholder": "Enter product name",
# #             }),
# #             "material_type": forms.Select(),
# #             "desc": forms.Textarea(attrs={
# #                 "rows": 3,
# #                 "placeholder": "Enter product description",
# #             }),
# #             "technical_notes": forms.Textarea(attrs={
# #                 "rows": 3,
# #                 "placeholder": "Enter technical notes",
# #             }),
# #             "mfi": forms.NumberInput(attrs={
# #                 "step": "0.001",
# #                 "placeholder": "Enter MFI",
# #             }),
# #             "density": forms.NumberInput(attrs={
# #                 "step": "0.0001",
# #                 "placeholder": "Enter density",
# #             }),
# #             "filler_percent": forms.NumberInput(attrs={
# #                 "step": "0.01", "min": "0", "max": "100",
# #             }),
# #             "moisture_percent": forms.NumberInput(attrs={
# #                 "step": "0.01", "min": "0", "max": "100",
# #             }),
# #             "opening_stock": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #             }),
# #             "minimum_stock": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #             }),
# #             "reorder_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #             }),
# #             "batch_lot_number": forms.TextInput(attrs={
# #                 "placeholder": "Enter batch / lot number",
# #             }),
# #         }

# #     def __init__(self, *args, allowed_warehouses=None, **kwargs):
# #         super().__init__(*args, **kwargs)

# #         self.basic_fields = [self[name] for name in BASIC_FIELDS]
# #         self.technical_fields = [self[name] for name in TECHNICAL_FIELDS]
# #         self.document_fields = [self[name] for name in DOCUMENT_FIELDS]
# #         self.stock_fields = [self[name] for name in STOCK_FIELDS]

# #         for name, field in self.fields.items():
# #             if isinstance(field.widget, forms.CheckboxInput):
# #                 field.widget.attrs["class"] = "check-control"
# #             else:
# #                 field.widget.attrs["class"] = "form-control"

# #         labels = {
# #             "name": "Product Name",
# #             "material_type": "Material Type",
# #             "condition": "Material Condition",
# #             "form": "Product Form",
# #             "desc": "Description",
# #             "core_group": "Core Parent Group",
# #             "mfi": "MFI",
# #             "mfi_condition": "MFI Test Condition",
# #             "density": "Density",
# #             "impact_strength": "Impact Strength",
# #             "tensile_strength": "Tensile Strength",
# #             "flexural_modulus": "Flexural Modulus",
# #             "hdt": "HDT",
# #             "flame_rating": "Flame Rating",
# #             "filler_percent": "Filler Percentage",
# #             "moisture_percent": "Moisture Percentage",
# #             "has_mfi": "MFI Details Available",
# #             "has_density": "Density Details Available",
# #             "has_impact": "Impact Details Available",
# #             "has_tensile": "Tensile Details Available",
# #             "has_flexural": "Flexural Details Available",
# #             "has_hdt": "HDT Details Available",
# #             "has_flame_rating": "Flame Rating Available",
# #             "has_tds": "TDS Available",
# #             "has_rohs": "RoHS Available",
# #             "has_ul": "UL Available",
# #             "has_reach": "REACH Available",
# #             "has_nfs": "NFS Available",
# #             "has_other_docs": "Other Documents Available",
# #             "base_uom": "Base Unit",
# #             "warehouse": "Default Warehouse",
# #             "opening_stock": "Opening Stock",
# #             "minimum_stock": "Minimum Stock",
# #             "reorder_quantity": "Reorder Quantity",
# #             "batch_lot_number": "Batch / Lot Number",
# #             "batch_tracking": "Batch Tracking Required",
# #             "qc_required": "Quality Check Required",
# #         }

# #         for field_name, label in labels.items():
# #             if field_name in self.fields:
# #                 self.fields[field_name].label = label

# #         self.fields["material_type"].required = False
# #         self.fields["material_type"].help_text = (
# #             "Select the polymer material type from the dropdown."
# #         )
# #         self.fields["opening_stock"].help_text = (
# #             "Opening quantity for the selected default warehouse."
# #         )

# #         if allowed_warehouses is not None:
# #             allowed_values = set(allowed_warehouses)
# #             self.fields["warehouse"].choices = [
# #                 ("", "Select Warehouse")
# #             ] + [
# #                 (value, label)
# #                 for value, label in Product.WAREHOUSE_CHOICES
# #                 if value in allowed_values
# #             ]
# #             if (
# #                 self.instance.pk
# #                 and self.instance.warehouse not in allowed_values
# #             ):
# #                 self.fields["warehouse"].disabled = True

# #     def clean_name(self):
# #         name = (self.cleaned_data.get("name") or "").strip()
# #         if not name:
# #             raise ValidationError("Product name is required.")
# #         return name

# #     def clean_material_type(self):
# #         return (self.cleaned_data.get("material_type") or "").strip()

# #     def clean(self):
# #         cleaned_data = super().clean()

# #         for field_name in (
# #             "opening_stock", "minimum_stock", "reorder_quantity",
# #         ):
# #             value = cleaned_data.get(field_name)
# #             if value is not None and value < Decimal("0"):
# #                 self.add_error(field_name, "Quantity cannot be negative.")

# #         for field_name in ("filler_percent", "moisture_percent"):
# #             value = cleaned_data.get(field_name)
# #             if value is not None and (
# #                 value < Decimal("0") or value > Decimal("100")
# #             ):
# #                 self.add_error(
# #                     field_name,
# #                     "Percentage must be between 0 and 100.",
# #                 )

# #         return cleaned_data


# # # ---------------------------------------------------------
# # # PER-WAREHOUSE STOCK FORMSET
# # # ---------------------------------------------------------

# # class WarehouseStockForm(forms.ModelForm):
# #     class Meta:
# #         model = WarehouseStock
# #         fields = [
# #             "warehouse",
# #             "opening_stock",
# #             "minimum_stock",
# #             "reorder_quantity",
# #         ]
# #         widgets = {
# #             "opening_stock": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #             }),
# #             "minimum_stock": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #             }),
# #             "reorder_quantity": forms.NumberInput(attrs={
# #                 "step": "0.001", "min": "0",
# #             }),
# #         }

# #     def __init__(self, *args, **kwargs):
# #         super().__init__(*args, **kwargs)

# #         for field in self.fields.values():
# #             field.widget.attrs["class"] = "form-control"

# #         # Lock opening_stock + warehouse for ANY existing row.
# #         if self.instance and self.instance.pk:
# #             self.fields["opening_stock"].disabled = True
# #             self.fields["warehouse"].disabled = True
# #             self.fields["opening_stock"].widget.attrs["readonly"] = "readonly"
# #             self.fields["opening_stock"].help_text = (
# #                 "Locked — opening stock is only editable when the "
# #                 "warehouse row is first created."
# #             )

# #     def clean_opening_stock(self):
# #         value = self.cleaned_data.get("opening_stock")
# #         if value is None:
# #             return value
# #         if value < 0:
# #             raise ValidationError("Opening stock cannot be negative.")
# #         return value


# # WarehouseStockFormSet = inlineformset_factory(
# #     Product,
# #     WarehouseStock,
# #     form=WarehouseStockForm,
# #     extra=1,
# #     can_delete=True,
# #     min_num=0,
# #     validate_min=False,
# # )
















# from decimal import Decimal

# from django import forms
# from django.core.exceptions import ValidationError
# from django.forms import inlineformset_factory

# from .models import Product, WarehouseStock


# # ---------------------------------------------------------
# # PRODUCT FORM FIELD GROUPS
# # ---------------------------------------------------------

# BASIC_FIELDS = [
#     "name",
#     "material_type",
#     "condition",
#     "form",
#     "desc",
#     "brand",
#     "manufacturer",
#     "grade",
#     "core_group",
#     "status",
#     "colour",
# ]

# TECHNICAL_FIELDS = [
#     "mfi",
#     "mfi_condition",
#     "density",
#     "impact_strength",
#     "tensile_strength",
#     "flexural_modulus",
#     "hdt",
#     "flame_rating",
#     "filler_percent",
#     "moisture_percent",
#     "technical_notes",
#     "has_mfi",
#     "has_density",
#     "has_impact",
#     "has_tensile",
#     "has_flexural",
#     "has_hdt",
#     "has_flame_rating",
# ]

# DOCUMENT_FIELDS = [
#     "has_tds",
#     "has_rohs",
#     "has_ul",
#     "has_reach",
#     "has_nfs",
#     "has_other_docs",
# ]

# STOCK_FIELDS = [
#     "base_uom",
#     "warehouse",
#     "opening_stock",
#     "minimum_stock",
#     "reorder_quantity",
#     "batch_lot_number",
#     "batch_tracking",
#     "qc_required",
# ]


# class ProductForm(forms.ModelForm):

#     class Meta:
#         model = Product
#         fields = (
#             BASIC_FIELDS
#             + TECHNICAL_FIELDS
#             + DOCUMENT_FIELDS
#             + STOCK_FIELDS
#         )
#         widgets = {
#             "name": forms.TextInput(attrs={
#                 "placeholder": "Enter product name",
#             }),
#             "material_type": forms.Select(),
#             "desc": forms.Textarea(attrs={
#                 "rows": 3,
#                 "placeholder": "Enter product description",
#             }),
#             "technical_notes": forms.Textarea(attrs={
#                 "rows": 3,
#                 "placeholder": "Enter technical notes",
#             }),
#             "mfi": forms.NumberInput(attrs={
#                 "step": "0.001",
#                 "placeholder": "Enter MFI",
#             }),
#             "density": forms.NumberInput(attrs={
#                 "step": "0.0001",
#                 "placeholder": "Enter density",
#             }),
#             "filler_percent": forms.NumberInput(attrs={
#                 "step": "0.01", "min": "0", "max": "100",
#             }),
#             "moisture_percent": forms.NumberInput(attrs={
#                 "step": "0.01", "min": "0", "max": "100",
#             }),
#             "opening_stock": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "minimum_stock": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "reorder_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "batch_lot_number": forms.TextInput(attrs={
#                 "placeholder": "Enter batch / lot number",
#             }),
#         }

#     def __init__(self, *args, allowed_warehouses=None, **kwargs):
#         super().__init__(*args, **kwargs)

#         self.basic_fields = [self[name] for name in BASIC_FIELDS]
#         self.technical_fields = [self[name] for name in TECHNICAL_FIELDS]
#         self.document_fields = [self[name] for name in DOCUMENT_FIELDS]
#         self.stock_fields = [self[name] for name in STOCK_FIELDS]

#         for name, field in self.fields.items():
#             if isinstance(field.widget, forms.CheckboxInput):
#                 field.widget.attrs["class"] = "check-control"
#             else:
#                 field.widget.attrs["class"] = "form-control"

#         labels = {
#             "name": "Product Name",
#             "material_type": "Material Type",
#             "condition": "Material Condition",
#             "form": "Product Form",
#             "desc": "Description",
#             "core_group": "Core Parent Group",
#             "mfi": "MFI",
#             "mfi_condition": "MFI Test Condition",
#             "density": "Density",
#             "impact_strength": "Impact Strength",
#             "tensile_strength": "Tensile Strength",
#             "flexural_modulus": "Flexural Modulus",
#             "hdt": "HDT",
#             "flame_rating": "Flame Rating",
#             "filler_percent": "Filler Percentage",
#             "moisture_percent": "Moisture Percentage",
#             "has_mfi": "MFI Details Available",
#             "has_density": "Density Details Available",
#             "has_impact": "Impact Details Available",
#             "has_tensile": "Tensile Details Available",
#             "has_flexural": "Flexural Details Available",
#             "has_hdt": "HDT Details Available",
#             "has_flame_rating": "Flame Rating Available",
#             "has_tds": "TDS Available",
#             "has_rohs": "RoHS Available",
#             "has_ul": "UL Available",
#             "has_reach": "REACH Available",
#             "has_nfs": "NFS Available",
#             "has_other_docs": "Other Documents Available",
#             "base_uom": "Base Unit",
#             "warehouse": "Default Warehouse",
#             "opening_stock": "Opening Stock",
#             "minimum_stock": "Minimum Stock",
#             "reorder_quantity": "Reorder Quantity",
#             "batch_lot_number": "Batch / Lot Number",
#             "batch_tracking": "Batch Tracking Required",
#             "qc_required": "Quality Check Required",
#         }

#         for field_name, label in labels.items():
#             if field_name in self.fields:
#                 self.fields[field_name].label = label

#         self.fields["material_type"].required = False
#         self.fields["material_type"].help_text = (
#             "Select the polymer material type from the dropdown."
#         )
#         self.fields["opening_stock"].help_text = (
#             "Opening quantity for the selected default warehouse."
#         )

#         if allowed_warehouses is not None:
#             allowed_values = set(allowed_warehouses)
#             self.fields["warehouse"].choices = [
#                 ("", "Select Warehouse")
#             ] + [
#                 (value, label)
#                 for value, label in Product.WAREHOUSE_CHOICES
#                 if value in allowed_values
#             ]
#             if (
#                 self.instance.pk
#                 and self.instance.warehouse not in allowed_values
#             ):
#                 self.fields["warehouse"].disabled = True

#     def clean_name(self):
#         name = (self.cleaned_data.get("name") or "").strip()
#         if not name:
#             raise ValidationError("Product name is required.")
#         return name

#     def clean_material_type(self):
#         return (self.cleaned_data.get("material_type") or "").strip()

#     def clean(self):
#         cleaned_data = super().clean()

#         for field_name in (
#             "opening_stock", "minimum_stock", "reorder_quantity",
#         ):
#             value = cleaned_data.get(field_name)
#             if value is not None and value < Decimal("0"):
#                 self.add_error(field_name, "Quantity cannot be negative.")

#         for field_name in ("filler_percent", "moisture_percent"):
#             value = cleaned_data.get(field_name)
#             if value is not None and (
#                 value < Decimal("0") or value > Decimal("100")
#             ):
#                 self.add_error(
#                     field_name,
#                     "Percentage must be between 0 and 100.",
#                 )

#         return cleaned_data


# # ---------------------------------------------------------
# # PER-WAREHOUSE STOCK FORMSET
# # ---------------------------------------------------------

# class WarehouseStockForm(forms.ModelForm):
#     class Meta:
#         model = WarehouseStock
#         fields = [
#             "warehouse",
#             "opening_stock",
#             "minimum_stock",
#             "maximum_stock",
#             "reorder_quantity",
#             "reserved_quantity",
#             "qc_hold_quantity",
#             "rejected_quantity",
#         ]
#         widgets = {
#             "opening_stock": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "minimum_stock": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "maximum_stock": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "reorder_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "reserved_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "qc_hold_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#             "rejected_quantity": forms.NumberInput(attrs={
#                 "step": "0.001", "min": "0",
#             }),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)

#         for field in self.fields.values():
#             field.widget.attrs["class"] = "form-control"

#         # Lock opening_stock + warehouse for ANY existing row.
#         if self.instance and self.instance.pk:
#             self.fields["opening_stock"].disabled = True
#             self.fields["warehouse"].disabled = True
#             self.fields["opening_stock"].widget.attrs["readonly"] = "readonly"
#             self.fields["opening_stock"].help_text = (
#                 "Locked — opening stock is only editable when the "
#                 "warehouse row is first created."
#             )

#     def clean_opening_stock(self):
#         value = self.cleaned_data.get("opening_stock")
#         if value is None:
#             return value
#         if value < 0:
#             raise ValidationError("Opening stock cannot be negative.")
#         return value


# WarehouseStockFormSet = inlineformset_factory(
#     Product,
#     WarehouseStock,
#     form=WarehouseStockForm,
#     extra=1,
#     can_delete=True,
#     min_num=0,
#     validate_min=False,
# )























from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.forms import inlineformset_factory

from .models import Product, WarehouseStock


# ---------------------------------------------------------
# PRODUCT FORM FIELD GROUPS
# ---------------------------------------------------------

BASIC_FIELDS = [
    "name",
    "material_type",
    "condition",
    "form",
    "desc",
    "brand",
    "manufacturer",
    "grade",
    "core_group",
    "status",
    "colour",
]

TECHNICAL_FIELDS = [
    "mfi",
    "mfi_condition",
    "density",
    "impact_strength",
    "tensile_strength",
    "flexural_modulus",
    "hdt",
    "flame_rating",
    "filler_percent",
    "moisture_percent",
    "technical_notes",
    "has_mfi",
    "has_density",
    "has_impact",
    "has_tensile",
    "has_flexural",
    "has_hdt",
    "has_flame_rating",
]

DOCUMENT_FIELDS = [
    "has_tds",
    "has_rohs",
    "has_ul",
    "has_reach",
    "has_nfs",
    "has_other_docs",
]

# Only Base UOM is kept at the product level.
# Warehouse stock lives in the WarehouseStock formset.
STOCK_FIELDS = [
    "base_uom",
]


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = (
            BASIC_FIELDS
            + TECHNICAL_FIELDS
            + DOCUMENT_FIELDS
            + STOCK_FIELDS
        )
        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Enter product name",
            }),
            "material_type": forms.Select(),
            "desc": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Enter product description",
            }),
            "technical_notes": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Enter technical notes",
            }),
            "mfi": forms.NumberInput(attrs={
                "step": "0.001",
                "placeholder": "Enter MFI",
            }),
            "density": forms.NumberInput(attrs={
                "step": "0.0001",
                "placeholder": "Enter density",
            }),
            "filler_percent": forms.NumberInput(attrs={
                "step": "0.01", "min": "0", "max": "100",
            }),
            "moisture_percent": forms.NumberInput(attrs={
                "step": "0.01", "min": "0", "max": "100",
            }),
        }

    def __init__(self, *args, allowed_warehouses=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.basic_fields = [self[name] for name in BASIC_FIELDS]
        self.technical_fields = [self[name] for name in TECHNICAL_FIELDS]
        self.document_fields = [self[name] for name in DOCUMENT_FIELDS]
        self.stock_fields = [self[name] for name in STOCK_FIELDS]

        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "check-control"
            else:
                field.widget.attrs["class"] = "form-control"

        labels = {
            "name": "Product Name",
            "material_type": "Material Type",
            "condition": "Material Condition",
            "form": "Product Form",
            "desc": "Description",
            "core_group": "Core Parent Group",
            "mfi": "MFI",
            "mfi_condition": "MFI Test Condition",
            "density": "Density",
            "impact_strength": "Impact Strength",
            "tensile_strength": "Tensile Strength",
            "flexural_modulus": "Flexural Modulus",
            "hdt": "HDT",
            "flame_rating": "Flame Rating",
            "filler_percent": "Filler Percentage",
            "moisture_percent": "Moisture Percentage",
            "has_mfi": "MFI Details Available",
            "has_density": "Density Details Available",
            "has_impact": "Impact Details Available",
            "has_tensile": "Tensile Details Available",
            "has_flexural": "Flexural Details Available",
            "has_hdt": "HDT Details Available",
            "has_flame_rating": "Flame Rating Available",
            "has_tds": "TDS Available",
            "has_rohs": "RoHS Available",
            "has_ul": "UL Available",
            "has_reach": "REACH Available",
            "has_nfs": "NFS Available",
            "has_other_docs": "Other Documents Available",
            "base_uom": "Base Unit (UOM)",
        }

        for field_name, label in labels.items():
            if field_name in self.fields:
                self.fields[field_name].label = label

        # Base UOM is optional and defaults to KG.
        self.fields["base_uom"].required = False
        self.fields["base_uom"].initial = "KG"
        self.fields["base_uom"].help_text = (
            "Unit of measurement used across all warehouses (default: KG)."
        )

        self.fields["material_type"].required = False
        self.fields["material_type"].help_text = (
            "Select the polymer material type from the dropdown."
        )

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if not name:
            raise ValidationError("Product name is required.")
        return name

    def clean_material_type(self):
        return (self.cleaned_data.get("material_type") or "").strip()

    def clean_base_uom(self):
        return (self.cleaned_data.get("base_uom") or "KG").strip() or "KG"

    def clean(self):
        cleaned_data = super().clean()

        for field_name in ("filler_percent", "moisture_percent"):
            value = cleaned_data.get(field_name)
            if value is not None and (
                value < Decimal("0") or value > Decimal("100")
            ):
                self.add_error(
                    field_name,
                    "Percentage must be between 0 and 100.",
                )

        return cleaned_data


# ---------------------------------------------------------
# PER-WAREHOUSE STOCK FORMSET
# ---------------------------------------------------------

class WarehouseStockForm(forms.ModelForm):
    class Meta:
        model = WarehouseStock
        fields = [
            "warehouse",
            "opening_stock",
            "minimum_stock",
            "maximum_stock",
            "reorder_quantity",
            "reserved_quantity",
            "qc_hold_quantity",
            "rejected_quantity",
        ]
        widgets = {
            "opening_stock": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
            "minimum_stock": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
            "maximum_stock": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
            "reorder_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
            "reserved_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
            "qc_hold_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
            "rejected_quantity": forms.NumberInput(attrs={
                "step": "0.001", "min": "0",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

        # Numeric fields are optional with default 0 so blank rows don't fail.
        for fname in (
            "opening_stock", "minimum_stock", "maximum_stock",
            "reorder_quantity", "reserved_quantity",
            "qc_hold_quantity", "rejected_quantity",
        ):
            self.fields[fname].required = False
            if self.fields[fname].initial is None:
                self.fields[fname].initial = Decimal("0.000")

        # Lock opening_stock + warehouse for ANY existing row.
        if self.instance and self.instance.pk:
            self.fields["opening_stock"].disabled = True
            self.fields["warehouse"].disabled = True
            self.fields["opening_stock"].widget.attrs["readonly"] = "readonly"
            self.fields["opening_stock"].help_text = (
                "Locked — opening stock is only editable when the "
                "warehouse row is first created."
            )

    def clean_opening_stock(self):
        value = self.cleaned_data.get("opening_stock")
        if value is None:
            return Decimal("0.000")
        if value < 0:
            raise ValidationError("Opening stock cannot be negative.")
        return value

    def clean(self):
        cleaned_data = super().clean()

        for fname in (
            "opening_stock", "minimum_stock", "maximum_stock",
            "reorder_quantity", "reserved_quantity",
            "qc_hold_quantity", "rejected_quantity",
        ):
            value = cleaned_data.get(fname)
            if value is None:
                cleaned_data[fname] = Decimal("0.000")
            elif value < 0:
                self.add_error(fname, "Quantity cannot be negative.")

        return cleaned_data


WarehouseStockFormSet = inlineformset_factory(
    Product,
    WarehouseStock,
    form=WarehouseStockForm,
    extra=1,
    can_delete=True,
    min_num=0,
    validate_min=False,
)