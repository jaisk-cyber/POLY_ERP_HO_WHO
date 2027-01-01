



# # # # from decimal import Decimal

# # # # from django.db import models
# # # # from django.db.models import Sum, Q
# # # # from django.core.validators import MinValueValidator


# # # # class Product(models.Model):

# # # #     # -----------------------------
# # # #     # DROPDOWN CHOICES
# # # #     # -----------------------------

# # # #     CONDITION_CHOICES = [
# # # #         ("Virgin", "Virgin"),
# # # #         ("Reprocessed", "Reprocessed"),
# # # #         ("Recycled", "Recycled"),
# # # #         ("Compound", "Compound"),
# # # #     ]

# # # #     FORM_CHOICES = [
# # # #         ("Pellets / Granules", "Pellets / Granules"),
# # # #         ("Powder", "Powder"),
# # # #         ("Regrind", "Regrind"),
# # # #         ("Liquid", "Liquid"),
# # # #         ("Sheet", "Sheet"),
# # # #         ("Other", "Other"),
# # # #     ]

# # # #     STATUS_CHOICES = [
# # # #         ("Active", "Active"),
# # # #         ("Inactive", "Inactive"),
# # # #     ]

# # # #     WAREHOUSE_CHOICES = [
# # # #         (
# # # #             "Bhiwandi Office & Warehouse (Maharashtra)",
# # # #             "Bhiwandi Office & Warehouse (Maharashtra)",
# # # #         ),
# # # #         ("Delhi Warehouse", "Delhi Warehouse"),
# # # #         (
# # # #             "Ahmedabad Warehouse (Gujarat)",
# # # #             "Ahmedabad Warehouse (Gujarat)",
# # # #         ),
# # # #     ]

# # # #     # -----------------------------
# # # #     # 1. BASIC DETAILS
# # # #     # -----------------------------

# # # #     code = models.CharField(max_length=40, unique=True)
# # # #     name = models.CharField(max_length=180)

# # # #     condition = models.CharField(
# # # #         max_length=30,
# # # #         choices=CONDITION_CHOICES,
# # # #         default="Virgin",
# # # #     )

# # # #     form = models.CharField(
# # # #         max_length=40,
# # # #         choices=FORM_CHOICES,
# # # #         default="Pellets / Granules",
# # # #     )

# # # #     desc = models.TextField(blank=True, default="")
# # # #     brand = models.CharField(max_length=100, blank=True)
# # # #     manufacturer = models.CharField(max_length=120, blank=True)
# # # #     grade = models.CharField(max_length=80, blank=True)
# # # #     core_group = models.CharField(max_length=100, blank=True)

# # # #     status = models.CharField(
# # # #         max_length=20,
# # # #         choices=STATUS_CHOICES,
# # # #         default="Active",
# # # #     )

# # # #     colour = models.CharField(max_length=60, blank=True)

# # # #     # -----------------------------
# # # #     # 2. TECHNICAL SPECIFICATIONS
# # # #     # -----------------------------

# # # #     mfi = models.DecimalField(
# # # #         max_digits=10,
# # # #         decimal_places=3,
# # # #         null=True,
# # # #         blank=True,
# # # #     )

# # # #     mfi_condition = models.CharField(max_length=80, blank=True)

# # # #     density = models.DecimalField(
# # # #         max_digits=10,
# # # #         decimal_places=4,
# # # #         null=True,
# # # #         blank=True,
# # # #     )

# # # #     impact_strength = models.CharField(max_length=80, blank=True)
# # # #     tensile_strength = models.CharField(max_length=80, blank=True)
# # # #     flexural_modulus = models.CharField(max_length=80, blank=True)
# # # #     hdt = models.CharField(max_length=80, blank=True)
# # # #     flame_rating = models.CharField(max_length=80, blank=True)

# # # #     filler_percent = models.DecimalField(
# # # #         max_digits=6,
# # # #         decimal_places=2,
# # # #         null=True,
# # # #         blank=True,
# # # #     )

# # # #     moisture_percent = models.DecimalField(
# # # #         max_digits=6,
# # # #         decimal_places=2,
# # # #         null=True,
# # # #         blank=True,
# # # #     )

# # # #     technical_notes = models.TextField(blank=True)

# # # #     # -----------------------------
# # # #     # 3. TECHNICAL AVAILABILITY
# # # #     # -----------------------------

# # # #     has_mfi = models.BooleanField(default=False, verbose_name="MFI Checked")
# # # #     has_density = models.BooleanField(default=False, verbose_name="Density Checked")
# # # #     has_impact = models.BooleanField(default=False, verbose_name="Impact Strength Checked")
# # # #     has_tensile = models.BooleanField(default=False, verbose_name="Tensile Checked")
# # # #     has_flexural = models.BooleanField(default=False, verbose_name="Flexural Checked")
# # # #     has_hdt = models.BooleanField(default=False, verbose_name="HDT Checked")
# # # #     has_flame_rating = models.BooleanField(default=False, verbose_name="Flame Rating Checked")

# # # #     # -----------------------------
# # # #     # 4. DOCUMENT AVAILABILITY
# # # #     # -----------------------------

# # # #     has_tds = models.BooleanField(default=False, verbose_name="TDS")
# # # #     has_rohs = models.BooleanField(default=False, verbose_name="RoHS")
# # # #     has_ul = models.BooleanField(default=False, verbose_name="UL")
# # # #     has_reach = models.BooleanField(default=False, verbose_name="REACH")
# # # #     has_nfs = models.BooleanField(default=False, verbose_name="NFS")
# # # #     has_other_docs = models.BooleanField(default=False, verbose_name="Other Documents")

# # # #     # -----------------------------
# # # #     # 5. LEGACY / DEFAULT STOCK FIELDS
# # # #     # -----------------------------
# # # #     # WarehouseStock and StockMovement are the live stock ledger.
# # # #     # These Product fields are retained for compatibility with
# # # #     # existing templates and database migrations.

# # # #     base_uom = models.CharField(max_length=20, default="KG")

# # # #     warehouse = models.CharField(
# # # #         max_length=150,
# # # #         choices=WAREHOUSE_CHOICES,
# # # #         default="Bhiwandi Office & Warehouse (Maharashtra)",
# # # #     )

# # # #     opening_stock = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #     )

# # # #     minimum_stock = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         null=True,
# # # #         blank=True,
# # # #     )

# # # #     reorder_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         null=True,
# # # #         blank=True,
# # # #     )

# # # #     available_to_sell = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #     )

# # # #     batch_lot_number = models.CharField(max_length=100, blank=True)
# # # #     batch_tracking = models.BooleanField(default=True)
# # # #     qc_required = models.BooleanField(default=True)

# # # #     # -----------------------------
# # # #     # 6. SYSTEM DATES
# # # #     # -----------------------------

# # # #     created_at = models.DateTimeField(auto_now_add=True)
# # # #     updated_at = models.DateTimeField(auto_now=True)

# # # #     class Meta:
# # # #         ordering = ["code"]

# # # #     def __str__(self):
# # # #         return f"{self.code} - {self.name}"


# # # # class WarehouseStock(models.Model):
# # # #     """
# # # #     Product-wise stock maintained separately for each warehouse.
# # # #     The live stock balance is calculated from the stock movement ledger.
# # # #     """

# # # #     product = models.ForeignKey(
# # # #         Product,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="warehouse_stocks",
# # # #     )

# # # #     warehouse = models.CharField(
# # # #         max_length=150,
# # # #         choices=Product.WAREHOUSE_CHOICES,
# # # #     )

# # # #     opening_stock = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #         validators=[MinValueValidator(Decimal("0"))],
# # # #     )

# # # #     minimum_stock = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #         validators=[MinValueValidator(Decimal("0"))],
# # # #     )

# # # #     reorder_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #         validators=[MinValueValidator(Decimal("0"))],
# # # #     )

# # # #     reserved_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #         validators=[MinValueValidator(Decimal("0"))],
# # # #     )

# # # #     qc_hold_quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         default=Decimal("0"),
# # # #         validators=[MinValueValidator(Decimal("0"))],
# # # #     )

# # # #     updated_at = models.DateTimeField(auto_now=True)

# # # #     class Meta:
# # # #         ordering = ["product__code", "warehouse"]
# # # #         constraints = [
# # # #             models.UniqueConstraint(
# # # #                 fields=["product", "warehouse"],
# # # #                 name="unique_product_warehouse_stock",
# # # #             ),
# # # #         ]

# # # #     def __str__(self):
# # # #         return f"{self.product.code} - {self.warehouse}"

# # # #     def _movement_total(self, movement_types):
# # # #         result = self.movements.filter(
# # # #             movement_type__in=movement_types
# # # #         ).aggregate(total=Sum("quantity"))

# # # #         return result["total"] or Decimal("0")

# # # #     @property
# # # #     def total_received(self):
# # # #         return self._movement_total([
# # # #             "PURCHASE_RECEIPT",
# # # #             "ADJUSTMENT_IN",
# # # #             "TRANSFER_IN",
# # # #         ])

# # # #     @property
# # # #     def total_issued(self):
# # # #         return self._movement_total([
# # # #             "SALES_ISSUE",
# # # #             "ADJUSTMENT_OUT",
# # # #             "TRANSFER_OUT",
# # # #         ])

# # # #     @property
# # # #     def current_stock(self):
# # # #         return (
# # # #             self.opening_stock
# # # #             + self.total_received
# # # #             - self.total_issued
# # # #         )

# # # #     @property
# # # #     def available_to_sell(self):
# # # #         available = (
# # # #             self.current_stock
# # # #             - self.reserved_quantity
# # # #             - self.qc_hold_quantity
# # # #         )

# # # #         return max(available, Decimal("0"))

# # # #     @property
# # # #     def stock_status(self):
# # # #         if self.available_to_sell <= 0:
# # # #             return "OUT OF STOCK"

# # # #         if self.available_to_sell <= self.minimum_stock:
# # # #             return "LOW STOCK"

# # # #         return "IN STOCK"


# # # # class StockMovement(models.Model):
# # # #     """
# # # #     Permanent stock ledger.
# # # #     Every posted GRN creates a purchase receipt movement.
# # # #     """

# # # #     MOVEMENT_CHOICES = [
# # # #         ("PURCHASE_RECEIPT", "Purchase Receipt"),
# # # #         ("SALES_ISSUE", "Sales Issue"),
# # # #         ("ADJUSTMENT_IN", "Adjustment In"),
# # # #         ("ADJUSTMENT_OUT", "Adjustment Out"),
# # # #         ("TRANSFER_IN", "Transfer In"),
# # # #         ("TRANSFER_OUT", "Transfer Out"),
# # # #     ]

# # # #     warehouse_stock = models.ForeignKey(
# # # #         WarehouseStock,
# # # #         on_delete=models.PROTECT,
# # # #         related_name="movements",
# # # #     )

# # # #     movement_type = models.CharField(
# # # #         max_length=30,
# # # #         choices=MOVEMENT_CHOICES,
# # # #     )

# # # #     quantity = models.DecimalField(
# # # #         max_digits=14,
# # # #         decimal_places=3,
# # # #         validators=[MinValueValidator(Decimal("0.001"))],
# # # #     )

# # # #     reference = models.CharField(max_length=100, blank=True)
# # # #     notes = models.CharField(max_length=250, blank=True)
# # # #     created_at = models.DateTimeField(auto_now_add=True)

# # # #     class Meta:
# # # #         ordering = ["-created_at", "-id"]
# # # #         constraints = [
# # # #             models.CheckConstraint(
# # # #                 condition=Q(quantity__gt=0),
# # # #                 name="stock_movement_quantity_positive",
# # # #             ),
# # # #         ]

# # # #     def __str__(self):
# # # #         return (
# # # #             f"{self.warehouse_stock.product.code} | "
# # # #             f"{self.movement_type} | {self.quantity}"
# # # #         )














# # # from decimal import Decimal

# # # from django.db import models
# # # from django.db.models import Sum, Q
# # # from django.core.validators import MinValueValidator


# # # class Product(models.Model):

# # #     # --------------------------------------------------
# # #     # 1. DROPDOWN CHOICES
# # #     # --------------------------------------------------

# # #     MATERIAL_TYPE_CHOICES = [
# # #         # General Engineering Plastics
# # #         ("ABS", "ABS"),
# # #         ("PC", "PC - Polycarbonate"),
# # #         ("PMMA", "PMMA - Acrylic"),
# # #         ("HIPS", "HIPS"),
# # #         ("GPPS", "GPPS"),
# # #         ("EPS", "EPS"),
# # #         ("SAN", "SAN"),

# # #         # Polyamide / Nylon
# # #         ("NYLON_6", "Nylon 6"),
# # #         ("NYLON_66", "Nylon 66"),
# # #         ("NYLON_12", "Nylon 12"),

# # #         # Polyesters
# # #         ("PBT", "PBT"),
# # #         ("PET", "PET"),
# # #         ("PETG", "PETG"),
# # #         ("PCT", "PCT"),

# # #         # Polyolefins
# # #         ("PP", "PP - Polypropylene"),
# # #         ("HDPE", "HDPE"),
# # #         ("LDPE", "LDPE"),
# # #         ("LLDPE", "LLDPE"),
# # #         ("MDPE", "MDPE"),

# # #         # Other Engineering Plastics
# # #         ("POM", "POM - Acetal"),
# # #         ("PPO", "PPO"),
# # #         ("PPS", "PPS"),
# # #         ("PEEK", "PEEK"),
# # #         ("PTFE", "PTFE"),
# # #         ("PVC", "PVC"),
# # #         ("CPVC", "CPVC"),

# # #         # Elastomers
# # #         ("TPU", "TPU"),
# # #         ("TPE", "TPE"),
# # #         ("TPV", "TPV"),
# # #         ("TPR", "TPR"),

# # #         # Other Materials
# # #         ("EVA", "EVA"),
# # #         ("ASA", "ASA"),
# # #         ("PPA", "PPA"),
# # #         ("LCP", "LCP"),
# # #         ("Other", "Other"),
# # #     ]

# # #     CONDITION_CHOICES = [
# # #         ("Virgin", "Virgin"),
# # #         ("Reprocessed", "Reprocessed"),
# # #         ("Recycled", "Recycled"),
# # #         ("Compound", "Compound"),
# # #     ]

# # #     FORM_CHOICES = [
# # #         ("Pellets / Granules", "Pellets / Granules"),
# # #         ("Powder", "Powder"),
# # #         ("Regrind", "Regrind"),
# # #         ("Liquid", "Liquid"),
# # #         ("Sheet", "Sheet"),
# # #         ("Other", "Other"),
# # #     ]

# # #     STATUS_CHOICES = [
# # #         ("Active", "Active"),
# # #         ("Inactive", "Inactive"),
# # #     ]

# # #     WAREHOUSE_CHOICES = [
# # #         (
# # #             "Bhiwandi Office & Warehouse (Maharashtra)",
# # #             "Bhiwandi Office & Warehouse (Maharashtra)",
# # #         ),
# # #         ("Delhi Warehouse", "Delhi Warehouse"),
# # #         (
# # #             "Ahmedabad Warehouse (Gujarat)",
# # #             "Ahmedabad Warehouse (Gujarat)",
# # #         ),
# # #     ]

# # #     # --------------------------------------------------
# # #     # 2. BASIC DETAILS
# # #     # --------------------------------------------------

# # #     code = models.CharField(
# # #         max_length=40,
# # #         unique=True,
# # #     )

# # #     name = models.CharField(
# # #         max_length=180,
# # #     )

# # #     material_type = models.CharField(
# # #         max_length=30,
# # #         choices=MATERIAL_TYPE_CHOICES,
# # #         blank=True,
# # #         default="",
# # #         db_index=True,
# # #         verbose_name="Material Type",
# # #     )

# # #     condition = models.CharField(
# # #         max_length=30,
# # #         choices=CONDITION_CHOICES,
# # #         default="Virgin",
# # #     )

# # #     form = models.CharField(
# # #         max_length=40,
# # #         choices=FORM_CHOICES,
# # #         default="Pellets / Granules",
# # #     )

# # #     desc = models.TextField(
# # #         blank=True,
# # #         default="",
# # #     )

# # #     brand = models.CharField(
# # #         max_length=100,
# # #         blank=True,
# # #     )

# # #     manufacturer = models.CharField(
# # #         max_length=120,
# # #         blank=True,
# # #     )

# # #     grade = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     core_group = models.CharField(
# # #         max_length=100,
# # #         blank=True,
# # #     )

# # #     status = models.CharField(
# # #         max_length=20,
# # #         choices=STATUS_CHOICES,
# # #         default="Active",
# # #     )

# # #     colour = models.CharField(
# # #         max_length=60,
# # #         blank=True,
# # #     )

# # #     # --------------------------------------------------
# # #     # 3. TECHNICAL SPECIFICATIONS
# # #     # --------------------------------------------------

# # #     mfi = models.DecimalField(
# # #         max_digits=10,
# # #         decimal_places=3,
# # #         null=True,
# # #         blank=True,
# # #     )

# # #     mfi_condition = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     density = models.DecimalField(
# # #         max_digits=10,
# # #         decimal_places=4,
# # #         null=True,
# # #         blank=True,
# # #     )

# # #     impact_strength = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     tensile_strength = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     flexural_modulus = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     hdt = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     flame_rating = models.CharField(
# # #         max_length=80,
# # #         blank=True,
# # #     )

# # #     filler_percent = models.DecimalField(
# # #         max_digits=6,
# # #         decimal_places=2,
# # #         null=True,
# # #         blank=True,
# # #     )

# # #     moisture_percent = models.DecimalField(
# # #         max_digits=6,
# # #         decimal_places=2,
# # #         null=True,
# # #         blank=True,
# # #     )

# # #     technical_notes = models.TextField(
# # #         blank=True,
# # #     )

# # #     # --------------------------------------------------
# # #     # 4. TECHNICAL AVAILABILITY
# # #     # --------------------------------------------------

# # #     has_mfi = models.BooleanField(
# # #         default=False,
# # #         verbose_name="MFI Checked",
# # #     )

# # #     has_density = models.BooleanField(
# # #         default=False,
# # #         verbose_name="Density Checked",
# # #     )

# # #     has_impact = models.BooleanField(
# # #         default=False,
# # #         verbose_name="Impact Strength Checked",
# # #     )

# # #     has_tensile = models.BooleanField(
# # #         default=False,
# # #         verbose_name="Tensile Checked",
# # #     )

# # #     has_flexural = models.BooleanField(
# # #         default=False,
# # #         verbose_name="Flexural Checked",
# # #     )

# # #     has_hdt = models.BooleanField(
# # #         default=False,
# # #         verbose_name="HDT Checked",
# # #     )

# # #     has_flame_rating = models.BooleanField(
# # #         default=False,
# # #         verbose_name="Flame Rating Checked",
# # #     )

# # #     # --------------------------------------------------
# # #     # 5. DOCUMENT AVAILABILITY
# # #     # --------------------------------------------------

# # #     has_tds = models.BooleanField(
# # #         default=False,
# # #         verbose_name="TDS",
# # #     )

# # #     has_rohs = models.BooleanField(
# # #         default=False,
# # #         verbose_name="RoHS",
# # #     )

# # #     has_ul = models.BooleanField(
# # #         default=False,
# # #         verbose_name="UL",
# # #     )

# # #     has_reach = models.BooleanField(
# # #         default=False,
# # #         verbose_name="REACH",
# # #     )

# # #     has_nfs = models.BooleanField(
# # #         default=False,
# # #         verbose_name="NFS",
# # #     )

# # #     has_other_docs = models.BooleanField(
# # #         default=False,
# # #         verbose_name="Other Documents",
# # #     )

# # #     # --------------------------------------------------
# # #     # 6. LEGACY / DEFAULT STOCK FIELDS
# # #     # --------------------------------------------------
# # #     # Actual live stock is maintained through
# # #     # WarehouseStock and StockMovement.

# # #     base_uom = models.CharField(
# # #         max_length=20,
# # #         default="KG",
# # #     )

# # #     warehouse = models.CharField(
# # #         max_length=150,
# # #         choices=WAREHOUSE_CHOICES,
# # #         default="Bhiwandi Office & Warehouse (Maharashtra)",
# # #     )

# # #     opening_stock = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #     )

# # #     minimum_stock = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         null=True,
# # #         blank=True,
# # #     )

# # #     reorder_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         null=True,
# # #         blank=True,
# # #     )

# # #     available_to_sell = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #     )

# # #     batch_lot_number = models.CharField(
# # #         max_length=100,
# # #         blank=True,
# # #     )

# # #     batch_tracking = models.BooleanField(
# # #         default=True,
# # #     )

# # #     qc_required = models.BooleanField(
# # #         default=True,
# # #     )

# # #     # --------------------------------------------------
# # #     # 7. SYSTEM DATES
# # #     # --------------------------------------------------

# # #     created_at = models.DateTimeField(
# # #         auto_now_add=True,
# # #     )

# # #     updated_at = models.DateTimeField(
# # #         auto_now=True,
# # #     )

# # #     class Meta:
# # #         ordering = ["code"]

# # #     def __str__(self):
# # #         return f"{self.code} - {self.name}"


# # # # ======================================================
# # # # WAREHOUSE STOCK
# # # # ======================================================

# # # class WarehouseStock(models.Model):

# # #     """
# # #     Product-wise stock maintained separately for each
# # #     warehouse. Live balances are calculated from
# # #     StockMovement records.
# # #     """

# # #     product = models.ForeignKey(
# # #         Product,
# # #         on_delete=models.PROTECT,
# # #         related_name="warehouse_stocks",
# # #     )

# # #     warehouse = models.CharField(
# # #         max_length=150,
# # #         choices=Product.WAREHOUSE_CHOICES,
# # #     )

# # #     opening_stock = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #         validators=[
# # #             MinValueValidator(Decimal("0")),
# # #         ],
# # #     )

# # #     minimum_stock = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #         validators=[
# # #             MinValueValidator(Decimal("0")),
# # #         ],
# # #     )

# # #     reorder_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #         validators=[
# # #             MinValueValidator(Decimal("0")),
# # #         ],
# # #     )

# # #     reserved_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #         validators=[
# # #             MinValueValidator(Decimal("0")),
# # #         ],
# # #     )

# # #     qc_hold_quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         default=Decimal("0"),
# # #         validators=[
# # #             MinValueValidator(Decimal("0")),
# # #         ],
# # #     )

# # #     updated_at = models.DateTimeField(
# # #         auto_now=True,
# # #     )

# # #     class Meta:
# # #         ordering = ["product__code", "warehouse"]

# # #         constraints = [
# # #             models.UniqueConstraint(
# # #                 fields=["product", "warehouse"],
# # #                 name="unique_product_warehouse_stock",
# # #             ),
# # #         ]

# # #     def __str__(self):
# # #         return f"{self.product.code} - {self.warehouse}"

# # #     def _movement_total(self, movement_types):

# # #         result = self.movements.filter(
# # #             movement_type__in=movement_types
# # #         ).aggregate(
# # #             total=Sum("quantity")
# # #         )

# # #         return result["total"] or Decimal("0")

# # #     @property
# # #     def total_received(self):

# # #         return self._movement_total([
# # #             "PURCHASE_RECEIPT",
# # #             "ADJUSTMENT_IN",
# # #             "TRANSFER_IN",
# # #         ])

# # #     @property
# # #     def total_issued(self):

# # #         return self._movement_total([
# # #             "SALES_ISSUE",
# # #             "ADJUSTMENT_OUT",
# # #             "TRANSFER_OUT",
# # #         ])

# # #     @property
# # #     def current_stock(self):

# # #         return (
# # #             self.opening_stock
# # #             + self.total_received
# # #             - self.total_issued
# # #         )

# # #     @property
# # #     def available_to_sell(self):

# # #         available = (
# # #             self.current_stock
# # #             - self.reserved_quantity
# # #             - self.qc_hold_quantity
# # #         )

# # #         return max(available, Decimal("0"))

# # #     @property
# # #     def stock_status(self):

# # #         if self.available_to_sell <= 0:
# # #             return "OUT OF STOCK"

# # #         if self.available_to_sell <= self.minimum_stock:
# # #             return "LOW STOCK"

# # #         return "IN STOCK"


# # # # ======================================================
# # # # STOCK MOVEMENT LEDGER
# # # # ======================================================

# # # class StockMovement(models.Model):

# # #     """
# # #     Permanent stock ledger.

# # #     Every posted GRN should create a purchase receipt
# # #     movement. Sales and adjustments create their
# # #     corresponding stock movements.
# # #     """

# # #     MOVEMENT_CHOICES = [
# # #         ("PURCHASE_RECEIPT", "Purchase Receipt"),
# # #         ("SALES_ISSUE", "Sales Issue"),
# # #         ("ADJUSTMENT_IN", "Adjustment In"),
# # #         ("ADJUSTMENT_OUT", "Adjustment Out"),
# # #         ("TRANSFER_IN", "Transfer In"),
# # #         ("TRANSFER_OUT", "Transfer Out"),
# # #     ]

# # #     warehouse_stock = models.ForeignKey(
# # #         WarehouseStock,
# # #         on_delete=models.PROTECT,
# # #         related_name="movements",
# # #     )

# # #     movement_type = models.CharField(
# # #         max_length=30,
# # #         choices=MOVEMENT_CHOICES,
# # #     )

# # #     quantity = models.DecimalField(
# # #         max_digits=14,
# # #         decimal_places=3,
# # #         validators=[
# # #             MinValueValidator(Decimal("0.001")),
# # #         ],
# # #     )

# # #     reference = models.CharField(
# # #         max_length=100,
# # #         blank=True,
# # #     )

# # #     notes = models.CharField(
# # #         max_length=250,
# # #         blank=True,
# # #     )

# # #     created_at = models.DateTimeField(
# # #         auto_now_add=True,
# # #     )

# # #     class Meta:
# # #         ordering = ["-created_at", "-id"]

# # #         constraints = [
# # #             models.CheckConstraint(
# # #                 condition=Q(quantity__gt=0),
# # #                 name="stock_movement_quantity_positive",
# # #             ),
# # #         ]

# # #     def __str__(self):

# # #         return (
# # #             f"{self.warehouse_stock.product.code} | "
# # #             f"{self.movement_type} | {self.quantity}"
# # #         )


















# # #Products/models.py


# # from decimal import Decimal

# # from django.core.validators import MinValueValidator, MaxValueValidator
# # from django.db import models
# # from django.db.models import Q, Sum


# # ZERO = Decimal("0.000")


# # class Product(models.Model):

# #     MATERIAL_TYPE_CHOICES = [
# #         ("ABS", "ABS"),
# #         ("PC", "PC - Polycarbonate"),
# #         ("PMMA", "PMMA - Acrylic"),
# #         ("HIPS", "HIPS"),
# #         ("GPPS", "GPPS"),
# #         ("EPS", "EPS"),
# #         ("SAN", "SAN"),
# #         ("NYLON_6", "Nylon 6"),
# #         ("NYLON_66", "Nylon 66"),
# #         ("NYLON_12", "Nylon 12"),
# #         ("PBT", "PBT"),
# #         ("PET", "PET"),
# #         ("PETG", "PETG"),
# #         ("PCT", "PCT"),
# #         ("PP", "PP - Polypropylene"),
# #         ("HDPE", "HDPE"),
# #         ("LDPE", "LDPE"),
# #         ("LLDPE", "LLDPE"),
# #         ("MDPE", "MDPE"),
# #         ("POM", "POM - Acetal"),
# #         ("PPO", "PPO"),
# #         ("PPS", "PPS"),
# #         ("PEEK", "PEEK"),
# #         ("PTFE", "PTFE"),
# #         ("PVC", "PVC"),
# #         ("CPVC", "CPVC"),
# #         ("TPU", "TPU"),
# #         ("TPE", "TPE"),
# #         ("TPV", "TPV"),
# #         ("TPR", "TPR"),
# #         ("EVA", "EVA"),
# #         ("ASA", "ASA"),
# #         ("PPA", "PPA"),
# #         ("LCP", "LCP"),
# #         ("Other", "Other"),
# #     ]

# #     CONDITION_CHOICES = [
# #         ("Virgin", "Virgin"),
# #         ("Reprocessed", "Reprocessed"),
# #         ("Recycled", "Recycled"),
# #         ("Compound", "Compound"),
# #     ]

# #     FORM_CHOICES = [
# #         ("Pellets / Granules", "Pellets / Granules"),
# #         ("Powder", "Powder"),
# #         ("Regrind", "Regrind"),
# #         ("Liquid", "Liquid"),
# #         ("Sheet", "Sheet"),
# #         ("Other", "Other"),
# #     ]

# #     STATUS_CHOICES = [
# #         ("Active", "Active"),
# #         ("Inactive", "Inactive"),
# #     ]

# #     WAREHOUSE_CHOICES = [
# #         (
# #             "Bhiwandi Office & Warehouse (Maharashtra)",
# #             "Bhiwandi Office & Warehouse (Maharashtra)",
# #         ),
# #         ("Delhi Warehouse", "Delhi Warehouse"),
# #         (
# #             "Ahmedabad Warehouse (Gujarat)",
# #             "Ahmedabad Warehouse (Gujarat)",
# #         ),
# #     ]

# #     # Basic details
# #     code = models.CharField(max_length=40, unique=True)
# #     name = models.CharField(max_length=180)

# #     material_type = models.CharField(
# #         max_length=30,
# #         choices=MATERIAL_TYPE_CHOICES,
# #         blank=True,
# #         default="",
# #         db_index=True,
# #         verbose_name="Material Type",
# #     )

# #     condition = models.CharField(
# #         max_length=30,
# #         choices=CONDITION_CHOICES,
# #         default="Virgin",
# #     )

# #     form = models.CharField(
# #         max_length=40,
# #         choices=FORM_CHOICES,
# #         default="Pellets / Granules",
# #     )

# #     desc = models.TextField(blank=True, default="")
# #     brand = models.CharField(max_length=100, blank=True)
# #     manufacturer = models.CharField(max_length=120, blank=True)
# #     grade = models.CharField(max_length=80, blank=True)
# #     core_group = models.CharField(max_length=100, blank=True)

# #     status = models.CharField(
# #         max_length=20,
# #         choices=STATUS_CHOICES,
# #         default="Active",
# #         db_index=True,
# #     )

# #     colour = models.CharField(max_length=60, blank=True)

# #     # Technical specifications
# #     mfi = models.DecimalField(
# #         max_digits=10,
# #         decimal_places=3,
# #         null=True,
# #         blank=True,
# #     )

# #     mfi_condition = models.CharField(max_length=80, blank=True)

# #     density = models.DecimalField(
# #         max_digits=10,
# #         decimal_places=4,
# #         null=True,
# #         blank=True,
# #     )

# #     impact_strength = models.CharField(max_length=80, blank=True)
# #     tensile_strength = models.CharField(max_length=80, blank=True)
# #     flexural_modulus = models.CharField(max_length=80, blank=True)
# #     hdt = models.CharField(max_length=80, blank=True)
# #     flame_rating = models.CharField(max_length=80, blank=True)

# #     filler_percent = models.DecimalField(
# #         max_digits=6,
# #         decimal_places=2,
# #         null=True,
# #         blank=True,
# #         validators=[
# #             MinValueValidator(Decimal("0")),
# #             MaxValueValidator(Decimal("100")),
# #         ],
# #     )

# #     moisture_percent = models.DecimalField(
# #         max_digits=6,
# #         decimal_places=2,
# #         null=True,
# #         blank=True,
# #         validators=[
# #             MinValueValidator(Decimal("0")),
# #             MaxValueValidator(Decimal("100")),
# #         ],
# #     )

# #     technical_notes = models.TextField(blank=True)

# #     # Technical availability
# #     has_mfi = models.BooleanField(default=False, verbose_name="MFI Checked")
# #     has_density = models.BooleanField(default=False, verbose_name="Density Checked")
# #     has_impact = models.BooleanField(default=False, verbose_name="Impact Strength Checked")
# #     has_tensile = models.BooleanField(default=False, verbose_name="Tensile Checked")
# #     has_flexural = models.BooleanField(default=False, verbose_name="Flexural Checked")
# #     has_hdt = models.BooleanField(default=False, verbose_name="HDT Checked")
# #     has_flame_rating = models.BooleanField(default=False, verbose_name="Flame Rating Checked")

# #     # Document availability
# #     has_tds = models.BooleanField(default=False, verbose_name="TDS")
# #     has_rohs = models.BooleanField(default=False, verbose_name="RoHS")
# #     has_ul = models.BooleanField(default=False, verbose_name="UL")
# #     has_reach = models.BooleanField(default=False, verbose_name="REACH")
# #     has_nfs = models.BooleanField(default=False, verbose_name="NFS")
# #     has_other_docs = models.BooleanField(default=False, verbose_name="Other Documents")

# #     # Legacy/default stock fields.
# #     # Live warehouse stock is maintained by WarehouseStock and StockMovement.
# #     base_uom = models.CharField(max_length=20, default="KG")

# #     warehouse = models.CharField(
# #         max_length=150,
# #         choices=WAREHOUSE_CHOICES,
# #         default="Bhiwandi Office & Warehouse (Maharashtra)",
# #     )

# #     opening_stock = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     minimum_stock = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         null=True,
# #         blank=True,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     reorder_quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         null=True,
# #         blank=True,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     available_to_sell = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #     )

# #     batch_lot_number = models.CharField(max_length=100, blank=True)
# #     batch_tracking = models.BooleanField(default=True)
# #     qc_required = models.BooleanField(default=True)

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["code"]
# #         indexes = [
# #             models.Index(fields=["material_type", "status"]),
# #             models.Index(fields=["core_group"]),
# #             models.Index(fields=["brand"]),
# #             models.Index(fields=["grade"]),
# #         ]

# #     def __str__(self):
# #         return f"{self.code} - {self.name}"


# # class WarehouseStock(models.Model):
# #     """
# #     Product-wise stock balance for each warehouse.

# #     current_stock is calculated from opening_stock and stock movements.
# #     available_to_sell deducts reserved and QC-hold quantities.
# #     """

# #     product = models.ForeignKey(
# #         Product,
# #         on_delete=models.PROTECT,
# #         related_name="warehouse_stocks",
# #     )

# #     warehouse = models.CharField(
# #         max_length=150,
# #         choices=Product.WAREHOUSE_CHOICES,
# #     )

# #     opening_stock = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     minimum_stock = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     reorder_quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     reserved_quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     qc_hold_quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         default=ZERO,
# #         validators=[MinValueValidator(ZERO)],
# #     )

# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["product__code", "warehouse"]
# #         constraints = [
# #             models.UniqueConstraint(
# #                 fields=["product", "warehouse"],
# #                 name="unique_product_warehouse_stock",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(opening_stock__gte=0),
# #                 name="warehouse_opening_stock_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(reserved_quantity__gte=0),
# #                 name="warehouse_reserved_stock_nonnegative",
# #             ),
# #             models.CheckConstraint(
# #                 condition=Q(qc_hold_quantity__gte=0),
# #                 name="warehouse_qc_hold_nonnegative",
# #             ),
# #         ]

# #     def __str__(self):
# #         return f"{self.product.code} - {self.warehouse}"

# #     def _movement_total(self, movement_types):
# #         result = self.movements.filter(
# #             movement_type__in=movement_types
# #         ).aggregate(total=Sum("quantity"))

# #         return result["total"] or ZERO

# #     @property
# #     def total_received(self):
# #         return self._movement_total([
# #             "PURCHASE_RECEIPT",
# #             "ADJUSTMENT_IN",
# #             "TRANSFER_IN",
# #         ])

# #     @property
# #     def total_issued(self):
# #         return self._movement_total([
# #             "SALES_ISSUE",
# #             "ADJUSTMENT_OUT",
# #             "TRANSFER_OUT",
# #         ])

# #     @property
# #     def current_stock(self):
# #         return (
# #             self.opening_stock
# #             + self.total_received
# #             - self.total_issued
# #         )

# #     @property
# #     def available_to_sell(self):
# #         available = (
# #             self.current_stock
# #             - self.reserved_quantity
# #             - self.qc_hold_quantity
# #         )
# #         return max(available, ZERO)

# #     @property
# #     def stock_status(self):
# #         if self.available_to_sell <= ZERO:
# #             return "OUT OF STOCK"

# #         if self.available_to_sell <= self.minimum_stock:
# #             return "LOW STOCK"

# #         return "IN STOCK"


# # class StockMovement(models.Model):
# #     """
# #     Stock ledger.

# #     Store all quantities as positive numbers. The movement_type determines
# #     whether the movement increases or decreases stock.
# #     """

# #     MOVEMENT_CHOICES = [
# #         ("PURCHASE_RECEIPT", "Purchase Receipt"),
# #         ("SALES_ISSUE", "Sales Issue"),
# #         ("ADJUSTMENT_IN", "Adjustment In"),
# #         ("ADJUSTMENT_OUT", "Adjustment Out"),
# #         ("TRANSFER_IN", "Transfer In"),
# #         ("TRANSFER_OUT", "Transfer Out"),
# #     ]

# #     warehouse_stock = models.ForeignKey(
# #         WarehouseStock,
# #         on_delete=models.PROTECT,
# #         related_name="movements",
# #     )

# #     movement_type = models.CharField(
# #         max_length=30,
# #         choices=MOVEMENT_CHOICES,
# #         db_index=True,
# #     )

# #     quantity = models.DecimalField(
# #         max_digits=14,
# #         decimal_places=3,
# #         validators=[MinValueValidator(Decimal("0.001"))],
# #     )

# #     reference = models.CharField(max_length=100, blank=True)
# #     notes = models.CharField(max_length=250, blank=True)

# #     created_at = models.DateTimeField(auto_now_add=True)

# #     class Meta:
# #         ordering = ["-created_at", "-id"]
# #         constraints = [
# #             models.CheckConstraint(
# #                 condition=Q(quantity__gt=0),
# #                 name="stock_movement_quantity_positive",
# #             ),
# #         ]
# #         indexes = [
# #             models.Index(fields=["movement_type", "created_at"]),
# #             models.Index(fields=["reference"]),
# #         ]

# #     def __str__(self):
# #         return (
# #             f"{self.warehouse_stock.product.code} | "
# #             f"{self.movement_type} | {self.quantity}"
# #         )















# from decimal import Decimal

# from django.core.validators import MinValueValidator, MaxValueValidator
# from django.db import models
# from django.db.models import Q, Sum


# ZERO = Decimal("0.000")


# class Product(models.Model):

#     MATERIAL_TYPE_CHOICES = [
#         ("ABS", "ABS"),
#         ("PC", "PC - Polycarbonate"),
#         ("PMMA", "PMMA - Acrylic"),
#         ("HIPS", "HIPS"),
#         ("GPPS", "GPPS"),
#         ("EPS", "EPS"),
#         ("SAN", "SAN"),
#         ("NYLON_6", "Nylon 6"),
#         ("NYLON_66", "Nylon 66"),
#         ("NYLON_12", "Nylon 12"),
#         ("PBT", "PBT"),
#         ("PET", "PET"),
#         ("PETG", "PETG"),
#         ("PCT", "PCT"),
#         ("PP", "PP - Polypropylene"),
#         ("HDPE", "HDPE"),
#         ("LDPE", "LDPE"),
#         ("LLDPE", "LLDPE"),
#         ("MDPE", "MDPE"),
#         ("POM", "POM - Acetal"),
#         ("PPO", "PPO"),
#         ("PPS", "PPS"),
#         ("PEEK", "PEEK"),
#         ("PTFE", "PTFE"),
#         ("PVC", "PVC"),
#         ("CPVC", "CPVC"),
#         ("TPU", "TPU"),
#         ("TPE", "TPE"),
#         ("TPV", "TPV"),
#         ("TPR", "TPR"),
#         ("EVA", "EVA"),
#         ("ASA", "ASA"),
#         ("PPA", "PPA"),
#         ("LCP", "LCP"),
#         ("Other", "Other"),
#     ]

#     CONDITION_CHOICES = [
#         ("Virgin", "Virgin"),
#         ("Reprocessed", "Reprocessed"),
#         ("Recycled", "Recycled"),
#         ("Compound", "Compound"),
#     ]

#     FORM_CHOICES = [
#         ("Pellets / Granules", "Pellets / Granules"),
#         ("Powder", "Powder"),
#         ("Regrind", "Regrind"),
#         ("Liquid", "Liquid"),
#         ("Sheet", "Sheet"),
#         ("Other", "Other"),
#     ]

#     STATUS_CHOICES = [
#         ("Active", "Active"),
#         ("Inactive", "Inactive"),
#     ]

#     WAREHOUSE_CHOICES = [
#         (
#             "Bhiwandi Office & Warehouse (Maharashtra)",
#             "Bhiwandi Office & Warehouse (Maharashtra)",
#         ),
#         ("Delhi Warehouse", "Delhi Warehouse"),
#         (
#             "Ahmedabad Warehouse (Gujarat)",
#             "Ahmedabad Warehouse (Gujarat)",
#         ),
#     ]

#     code = models.CharField(max_length=40, unique=True)
#     name = models.CharField(max_length=180)

#     material_type = models.CharField(
#         max_length=30,
#         choices=MATERIAL_TYPE_CHOICES,
#         blank=True,
#         default="",
#         db_index=True,
#         verbose_name="Material Type",
#     )
#     condition = models.CharField(
#         max_length=30,
#         choices=CONDITION_CHOICES,
#         default="Virgin",
#     )
#     form = models.CharField(
#         max_length=40,
#         choices=FORM_CHOICES,
#         default="Pellets / Granules",
#     )
    

#     desc = models.TextField(blank=True, default="")
#     brand = models.CharField(max_length=100, blank=True)
#     manufacturer = models.CharField(max_length=120, blank=True)
#     grade = models.CharField(max_length=80, blank=True)
#     core_group = models.CharField(max_length=100, blank=True)

#     status = models.CharField(
#         max_length=20,
#         choices=STATUS_CHOICES,
#         default="Active",
#         db_index=True,
#     )

#     colour = models.CharField(max_length=60, blank=True)

#     # Technical specs
#     mfi = models.DecimalField(
#         max_digits=10, decimal_places=3, null=True, blank=True,
#     )
#     mfi_condition = models.CharField(max_length=80, blank=True)
#     density = models.DecimalField(
#         max_digits=10, decimal_places=4, null=True, blank=True,
#     )
#     impact_strength = models.CharField(max_length=80, blank=True)
#     tensile_strength = models.CharField(max_length=80, blank=True)
#     flexural_modulus = models.CharField(max_length=80, blank=True)
#     hdt = models.CharField(max_length=80, blank=True)
#     flame_rating = models.CharField(max_length=80, blank=True)
#     filler_percent = models.DecimalField(
#         max_digits=6, decimal_places=2, null=True, blank=True,
#         validators=[
#             MinValueValidator(Decimal("0")),
#             MaxValueValidator(Decimal("100")),
#         ],
#     )
#     moisture_percent = models.DecimalField(
#         max_digits=6, decimal_places=2, null=True, blank=True,
#         validators=[
#             MinValueValidator(Decimal("0")),
#             MaxValueValidator(Decimal("100")),
#         ],
#     )
#     technical_notes = models.TextField(blank=True)

#     has_mfi = models.BooleanField(default=False, verbose_name="MFI Checked")
#     has_density = models.BooleanField(default=False, verbose_name="Density Checked")
#     has_impact = models.BooleanField(default=False, verbose_name="Impact Strength Checked")
#     has_tensile = models.BooleanField(default=False, verbose_name="Tensile Checked")
#     has_flexural = models.BooleanField(default=False, verbose_name="Flexural Checked")
#     has_hdt = models.BooleanField(default=False, verbose_name="HDT Checked")
#     has_flame_rating = models.BooleanField(default=False, verbose_name="Flame Rating Checked")

#     has_tds = models.BooleanField(default=False, verbose_name="TDS")
#     has_rohs = models.BooleanField(default=False, verbose_name="RoHS")
#     has_ul = models.BooleanField(default=False, verbose_name="UL")
#     has_reach = models.BooleanField(default=False, verbose_name="REACH")
#     has_nfs = models.BooleanField(default=False, verbose_name="NFS")
#     has_other_docs = models.BooleanField(default=False, verbose_name="Other Documents")

#     # Default stock fields
#     base_uom = models.CharField(max_length=20, default="KG")

#     warehouse = models.CharField(
#         max_length=150,
#         choices=WAREHOUSE_CHOICES,
#         default="Bhiwandi Office & Warehouse (Maharashtra)",
#     )

#     opening_stock = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     minimum_stock = models.DecimalField(
#         max_digits=14, decimal_places=3, null=True, blank=True,
#         validators=[MinValueValidator(ZERO)],
#     )
#     reorder_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, null=True, blank=True,
#         validators=[MinValueValidator(ZERO)],
#     )

#     # NOTE: available_to_sell is now a COMPUTED PROPERTY (below),
#     # not a stored column. See property 'available_to_sell'.

#     batch_lot_number = models.CharField(max_length=100, blank=True)
#     batch_tracking = models.BooleanField(default=True)
#     qc_required = models.BooleanField(default=True)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["code"]
#         indexes = [
#             models.Index(fields=["material_type", "status"]),
#             models.Index(fields=["core_group"]),
#             models.Index(fields=["brand"]),
#             models.Index(fields=["grade"]),
#         ]

#     def __str__(self):
#         return f"{self.code} - {self.name}"

#     # ----------------------------------------------------
#     # LIVE STOCK PROPERTIES — read from WarehouseStock
#     # ----------------------------------------------------

#     @property
#     def available_to_sell(self):
#         """
#         Sum of live available_to_sell across all warehouse stocks.
#         This is the source of truth — never stale.
#         """
#         total = ZERO
#         for ws in self.warehouse_stocks.all():
#             total += ws.available_to_sell
#         return total

#     @property
#     def current_stock(self):
#         total = ZERO
#         for ws in self.warehouse_stocks.all():
#             total += ws.current_stock
#         return total


# class WarehouseStock(models.Model):
#     """
#     Product-wise stock balance for each warehouse.
#     current_stock and available_to_sell are COMPUTED from
#     opening_stock and StockMovement rows.
#     """

#     product = models.ForeignKey(
#         Product, on_delete=models.PROTECT,
#         related_name="warehouse_stocks",
#     )
#     warehouse = models.CharField(
#         max_length=150, choices=Product.WAREHOUSE_CHOICES,
#     )

#     opening_stock = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     minimum_stock = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     reorder_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     reserved_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )
#     qc_hold_quantity = models.DecimalField(
#         max_digits=14, decimal_places=3, default=ZERO,
#         validators=[MinValueValidator(ZERO)],
#     )

#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["product__code", "warehouse"]
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["product", "warehouse"],
#                 name="unique_product_warehouse_stock",
#             ),
#             models.CheckConstraint(
#                 condition=Q(opening_stock__gte=0),
#                 name="warehouse_opening_stock_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(reserved_quantity__gte=0),
#                 name="warehouse_reserved_stock_nonnegative",
#             ),
#             models.CheckConstraint(
#                 condition=Q(qc_hold_quantity__gte=0),
#                 name="warehouse_qc_hold_nonnegative",
#             ),
#         ]

#     def __str__(self):
#         return f"{self.product.code} - {self.warehouse}"

#     def _movement_total(self, movement_types):
#         result = self.movements.filter(
#             movement_type__in=movement_types
#         ).aggregate(total=Sum("quantity"))
#         return result["total"] or ZERO

#     @property
#     def total_received(self):
#         return self._movement_total([
#             "PURCHASE_RECEIPT",
#             "ADJUSTMENT_IN",
#             "TRANSFER_IN",
#         ])

#     @property
#     def total_issued(self):
#         return self._movement_total([
#             "SALES_ISSUE",
#             "ADJUSTMENT_OUT",
#             "TRANSFER_OUT",
#         ])

#     @property
#     def current_stock(self):
#         return (
#             self.opening_stock
#             + self.total_received
#             - self.total_issued
#         )

#     @property
#     def available_to_sell(self):
#         available = (
#             self.current_stock
#             - self.reserved_quantity
#             - self.qc_hold_quantity
#         )
#         return max(available, ZERO)

#     @property
#     def stock_status(self):
#         if self.available_to_sell <= ZERO:
#             return "OUT OF STOCK"
#         if self.available_to_sell <= self.minimum_stock:
#             return "LOW STOCK"
#         return "IN STOCK"


# class StockMovement(models.Model):
#     MOVEMENT_CHOICES = [
#         ("PURCHASE_RECEIPT", "Purchase Receipt"),
#         ("SALES_ISSUE", "Sales Issue"),
#         ("ADJUSTMENT_IN", "Adjustment In"),
#         ("ADJUSTMENT_OUT", "Adjustment Out"),
#         ("TRANSFER_IN", "Transfer In"),
#         ("TRANSFER_OUT", "Transfer Out"),
#     ]

#     warehouse_stock = models.ForeignKey(
#         WarehouseStock, on_delete=models.PROTECT,
#         related_name="movements",
#     )
#     movement_type = models.CharField(
#         max_length=30, choices=MOVEMENT_CHOICES, db_index=True,
#     )
#     quantity = models.DecimalField(
#         max_digits=14, decimal_places=3,
#         validators=[MinValueValidator(Decimal("0.001"))],
#     )
#     reference = models.CharField(max_length=100, blank=True)
#     notes = models.CharField(max_length=250, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-created_at", "-id"]
#         constraints = [
#             models.CheckConstraint(
#                 condition=Q(quantity__gt=0),
#                 name="stock_movement_quantity_positive",
#             ),
#         ]
#         indexes = [
#             models.Index(fields=["movement_type", "created_at"]),
#             models.Index(fields=["reference"]),
#         ]

#     def __str__(self):
#         return (
#             f"{self.warehouse_stock.product.code} | "
#             f"{self.movement_type} | {self.quantity}"
#         )



















from decimal import Decimal

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q, Sum


ZERO = Decimal("0.000")


class Product(models.Model):

    MATERIAL_TYPE_CHOICES = [
        ("ABS", "ABS"),
        ("PC", "PC - Polycarbonate"),
        ("PMMA", "PMMA - Acrylic"),
        ("HIPS", "HIPS"),
        ("GPPS", "GPPS"),
        ("EPS", "EPS"),
        ("SAN", "SAN"),
        ("NYLON_6", "Nylon 6"),
        ("NYLON_66", "Nylon 66"),
        ("NYLON_12", "Nylon 12"),
        ("PBT", "PBT"),
        ("PET", "PET"),
        ("PETG", "PETG"),
        ("PCT", "PCT"),
        ("PP", "PP - Polypropylene"),
        ("HDPE", "HDPE"),
        ("LDPE", "LDPE"),
        ("LLDPE", "LLDPE"),
        ("MDPE", "MDPE"),
        ("POM", "POM - Acetal"),
        ("PPO", "PPO"),
        ("PPS", "PPS"),
        ("PEEK", "PEEK"),
        ("PTFE", "PTFE"),
        ("PVC", "PVC"),
        ("CPVC", "CPVC"),
        ("TPU", "TPU"),
        ("TPE", "TPE"),
        ("TPV", "TPV"),
        ("TPR", "TPR"),
        ("EVA", "EVA"),
        ("ASA", "ASA"),
        ("PPA", "PPA"),
        ("LCP", "LCP"),
        ("Other", "Other"),
    ]

    CONDITION_CHOICES = [
        ("Virgin", "Virgin"),
        ("Reprocessed", "Reprocessed"),
        ("Recycled", "Recycled"),
        ("Compound", "Compound"),
    ]

    FORM_CHOICES = [
        ("Pellets / Granules", "Pellets / Granules"),
        ("Powder", "Powder"),
        ("Regrind", "Regrind"),
        ("Liquid", "Liquid"),
        ("Sheet", "Sheet"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [
        ("Active", "Active"),
        ("Inactive", "Inactive"),
    ]

    WAREHOUSE_CHOICES = [
        (
            "Bhiwandi Office & Warehouse (Maharashtra)",
            "Bhiwandi Office & Warehouse (Maharashtra)",
        ),
        ("Delhi Warehouse", "Delhi Warehouse"),
        (
            "Ahmedabad Warehouse (Gujarat)",
            "Ahmedabad Warehouse (Gujarat)",
        ),
    ]

    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=180)

    material_type = models.CharField(
        max_length=30,
        choices=MATERIAL_TYPE_CHOICES,
        blank=True,
        default="",
        db_index=True,
        verbose_name="Material Type",
    )
    condition = models.CharField(
        max_length=30,
        choices=CONDITION_CHOICES,
        default="Virgin",
    )
    form = models.CharField(
        max_length=40,
        choices=FORM_CHOICES,
        default="Pellets / Granules",
    )

    desc = models.TextField(blank=True, default="")
    brand = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=120, blank=True)
    grade = models.CharField(max_length=80, blank=True)
    core_group = models.CharField(max_length=100, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Active",
        db_index=True,
    )

    colour = models.CharField(max_length=60, blank=True)

    # Technical specs
    mfi = models.DecimalField(
        max_digits=10, decimal_places=3, null=True, blank=True,
    )
    mfi_condition = models.CharField(max_length=80, blank=True)
    density = models.DecimalField(
        max_digits=10, decimal_places=4, null=True, blank=True,
    )
    impact_strength = models.CharField(max_length=80, blank=True)
    tensile_strength = models.CharField(max_length=80, blank=True)
    flexural_modulus = models.CharField(max_length=80, blank=True)
    hdt = models.CharField(max_length=80, blank=True)
    flame_rating = models.CharField(max_length=80, blank=True)
    filler_percent = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("100")),
        ],
    )
    moisture_percent = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("100")),
        ],
    )
    technical_notes = models.TextField(blank=True)

    has_mfi = models.BooleanField(default=False, verbose_name="MFI Checked")
    has_density = models.BooleanField(default=False, verbose_name="Density Checked")
    has_impact = models.BooleanField(default=False, verbose_name="Impact Strength Checked")
    has_tensile = models.BooleanField(default=False, verbose_name="Tensile Checked")
    has_flexural = models.BooleanField(default=False, verbose_name="Flexural Checked")
    has_hdt = models.BooleanField(default=False, verbose_name="HDT Checked")
    has_flame_rating = models.BooleanField(default=False, verbose_name="Flame Rating Checked")

    has_tds = models.BooleanField(default=False, verbose_name="TDS")
    has_rohs = models.BooleanField(default=False, verbose_name="RoHS")
    has_ul = models.BooleanField(default=False, verbose_name="UL")
    has_reach = models.BooleanField(default=False, verbose_name="REACH")
    has_nfs = models.BooleanField(default=False, verbose_name="NFS")
    has_other_docs = models.BooleanField(default=False, verbose_name="Other Documents")

    # Default stock fields
    base_uom = models.CharField(max_length=20, default="KG")

    warehouse = models.CharField(
        max_length=150,
        choices=WAREHOUSE_CHOICES,
        default="Bhiwandi Office & Warehouse (Maharashtra)",
    )

    opening_stock = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    minimum_stock = models.DecimalField(
        max_digits=14, decimal_places=3, null=True, blank=True,
        validators=[MinValueValidator(ZERO)],
    )
    reorder_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, null=True, blank=True,
        validators=[MinValueValidator(ZERO)],
    )

    # NOTE: available_to_sell is a COMPUTED PROPERTY (below),
    # not a stored column.

    batch_lot_number = models.CharField(max_length=100, blank=True)
    batch_tracking = models.BooleanField(default=True)
    qc_required = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        indexes = [
            models.Index(fields=["material_type", "status"]),
            models.Index(fields=["core_group"]),
            models.Index(fields=["brand"]),
            models.Index(fields=["grade"]),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"

    # ----------------------------------------------------
    # LIVE STOCK PROPERTIES — read from WarehouseStock
    # ----------------------------------------------------

    @property
    def available_to_sell(self):
        total = ZERO
        for ws in self.warehouse_stocks.all():
            total += ws.available_to_sell
        return total

    @property
    def current_stock(self):
        total = ZERO
        for ws in self.warehouse_stocks.all():
            total += ws.current_stock
        return total


class WarehouseStock(models.Model):
    """
    Product-wise stock balance for each warehouse.
    current_stock and available_to_sell are COMPUTED from
    opening_stock and StockMovement rows.
    """

    product = models.ForeignKey(
        Product, on_delete=models.PROTECT,
        related_name="warehouse_stocks",
    )
    warehouse = models.CharField(
        max_length=150, choices=Product.WAREHOUSE_CHOICES,
    )

    opening_stock = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    minimum_stock = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    maximum_stock = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
        help_text="Maximum stock level for this warehouse (0 = no limit).",
    )
    reorder_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=ZERO,
        validators=[MinValueValidator(ZERO)],
    )
    reserved_quantity = models.DecimalField(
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
        help_text="Stock rejected during QC / inspection.",
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["product__code", "warehouse"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "warehouse"],
                name="unique_product_warehouse_stock",
            ),
            models.CheckConstraint(
                condition=Q(opening_stock__gte=0),
                name="warehouse_opening_stock_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(reserved_quantity__gte=0),
                name="warehouse_reserved_stock_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(qc_hold_quantity__gte=0),
                name="warehouse_qc_hold_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(rejected_quantity__gte=0),
                name="warehouse_rejected_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(maximum_stock__gte=0),
                name="warehouse_maximum_stock_nonnegative",
            ),
        ]

    def __str__(self):
        return f"{self.product.code} - {self.warehouse}"

    def _movement_total(self, movement_types):
        result = self.movements.filter(
            movement_type__in=movement_types
        ).aggregate(total=Sum("quantity"))
        return result["total"] or ZERO

    @property
    def total_received(self):
        return self._movement_total([
            "PURCHASE_RECEIPT",
            "ADJUSTMENT_IN",
            "TRANSFER_IN",
        ])

    @property
    def total_issued(self):
        return self._movement_total([
            "SALES_ISSUE",
            "ADJUSTMENT_OUT",
            "TRANSFER_OUT",
        ])

    @property
    def current_stock(self):
        return (
            self.opening_stock
            + self.total_received
            - self.total_issued
        )

    @property
    def available_to_sell(self):
        available = (
            self.current_stock
            - self.reserved_quantity
            - self.qc_hold_quantity
            - self.rejected_quantity
        )
        return max(available, ZERO)

    @property
    def stock_status(self):
        if self.available_to_sell <= ZERO:
            return "OUT OF STOCK"
        if self.available_to_sell <= self.minimum_stock:
            return "LOW STOCK"
        if self.maximum_stock and self.current_stock >= self.maximum_stock:
            return "OVERSTOCK"
        return "IN STOCK"


class StockMovement(models.Model):
    MOVEMENT_CHOICES = [
        ("PURCHASE_RECEIPT", "Purchase Receipt"),
        ("SALES_ISSUE", "Sales Issue"),
        ("ADJUSTMENT_IN", "Adjustment In"),
        ("ADJUSTMENT_OUT", "Adjustment Out"),
        ("TRANSFER_IN", "Transfer In"),
        ("TRANSFER_OUT", "Transfer Out"),
    ]

    warehouse_stock = models.ForeignKey(
        WarehouseStock, on_delete=models.PROTECT,
        related_name="movements",
    )
    movement_type = models.CharField(
        max_length=30, choices=MOVEMENT_CHOICES, db_index=True,
    )
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    reference = models.CharField(max_length=100, blank=True)
    notes = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name="stock_movement_quantity_positive",
            ),
        ]
        indexes = [
            models.Index(fields=["movement_type", "created_at"]),
            models.Index(fields=["reference"]),
        ]

    def __str__(self):
        return (
            f"{self.warehouse_stock.product.code} | "
            f"{self.movement_type} | {self.quantity}"
        )