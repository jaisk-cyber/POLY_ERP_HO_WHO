# # from django.conf import settings
# # from django.db import models


# # class UserProfile(models.Model):

# #     ROLE_CHOICES = [
# #         ("SYSTEM_ADMIN", "System Administrator"),
# #         ("HEAD_OFFICE_ADMIN", "Head Office Admin"),
# #         ("PURCHASE_MANAGER", "Purchase Manager"),
# #         ("WAREHOUSE_INCHARGE", "Warehouse Incharge"),
# #         ("WAREHOUSE_OPERATOR", "Warehouse Operator"),
# #         ("VIEWER", "Viewer / Auditor"),
# #     ]

# #     LOCATION_CHOICES = [
# #         ("HEAD_OFFICE", "Head Office"),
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

# #     user = models.OneToOneField(
# #         settings.AUTH_USER_MODEL,
# #         on_delete=models.CASCADE,
# #         related_name="profile",
# #     )

# #     role = models.CharField(
# #         max_length=30,
# #         choices=ROLE_CHOICES,
# #         default="VIEWER",
# #     )

# #     location = models.CharField(
# #         max_length=150,
# #         choices=LOCATION_CHOICES,
# #         default="HEAD_OFFICE",
# #     )

# #     phone = models.CharField(
# #         max_length=30,
# #         blank=True,
# #     )

# #     is_active = models.BooleanField(default=True)

# #     created_at = models.DateTimeField(auto_now_add=True)
# #     updated_at = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ["user__username"]

# #     def __str__(self):
# #         return f"{self.user.username} - {self.role}"

# #     @property
# #     def is_head_office(self):
# #         return self.location == "HEAD_OFFICE"

# #     def can_access_warehouse(self, warehouse):
# #         if self.role in ["SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"]:
# #             return True

# #         return self.location == warehouse














# from django.conf import settings
# from django.db import models


# class UserProfile(models.Model):

#     ROLE_CHOICES = [
#         ("SYSTEM_ADMIN", "System Administrator"),
#         ("HEAD_OFFICE_ADMIN", "Head Office Admin"),
#         ("PURCHASE_MANAGER", "Purchase Manager"),
#         ("WAREHOUSE_INCHARGE", "Warehouse Incharge"),
#         ("WAREHOUSE_OPERATOR", "Warehouse Operator"),
#         ("VIEWER", "Viewer / Auditor"),
#     ]

#     LOCATION_CHOICES = [
#         ("HEAD_OFFICE", "Head Office"),
#         ("Bhiwandi Office & Warehouse (Maharashtra)", "Bhiwandi Office & Warehouse (Maharashtra)"),
#         ("Delhi Warehouse", "Delhi Warehouse"),
#         ("Ahmedabad Warehouse (Gujarat)", "Ahmedabad Warehouse (Gujarat)"),
#     ]

#     user = models.OneToOneField(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile",
#     )
#     role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="VIEWER")
#     location = models.CharField(max_length=150, choices=LOCATION_CHOICES, default="HEAD_OFFICE")
#     phone = models.CharField(max_length=30, blank=True)
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["user__username"]

#     def __str__(self):
#         return f"{self.user.username} - {self.role}"

#     # ---------- ROLE HELPERS (use these everywhere) ----------

#     @property
#     def is_head_office(self):
#         return self.location == "HEAD_OFFICE"

#     @property
#     def is_warehouse_role(self):
#         return self.role in {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}

#     @property
#     def is_ho_admin(self):
#         return self.role in {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}

#     @property
#     def can_manage_po(self):
#         return self.role in {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER"}

#     @property
#     def can_approve_grn(self):
#         return self.role in {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER"}

#     @property
#     def can_receive_grn(self):
#         return self.role in {
#             "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN",
#             "WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR",
#         }

#     @property
#     def can_view_all_warehouses(self):
#         return self.role in {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}

#     def can_access_warehouse(self, warehouse):
#         if self.can_view_all_warehouses:
#             return True
#         return self.location == warehouse














from django.conf import settings
from django.db import models


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ("SYSTEM_ADMIN", "System Administrator"),
        ("HEAD_OFFICE_ADMIN", "Head Office Admin"),
        ("PURCHASE_MANAGER", "Purchase Manager"),
        ("WAREHOUSE_INCHARGE", "Warehouse Incharge"),
        ("WAREHOUSE_OPERATOR", "Warehouse Operator"),
        ("VIEWER", "Viewer / Auditor"),
    ]

    LOCATION_CHOICES = [
        ("HEAD_OFFICE", "Head Office"),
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

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES,
        default="VIEWER",
    )
    location = models.CharField(
        max_length=150,
        choices=LOCATION_CHOICES,
        default="HEAD_OFFICE",
    )
    phone = models.CharField(max_length=30, blank=True)

    # NEW — job title used for GRN received-by / designation / signature
    designation = models.CharField(
        max_length=120,
        blank=True,
        help_text=(
            "Job title — e.g. Store Manager, Warehouse Incharge, "
            "Dispatch Officer"
        ),
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__username"]

    def __str__(self):
        return f"{self.user.username} - {self.role}"

    # ---------- ROLE HELPERS (use these everywhere) ----------

    @property
    def is_head_office(self):
        return self.location == "HEAD_OFFICE"

    @property
    def is_warehouse_role(self):
        return self.role in {"WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR"}

    @property
    def is_ho_admin(self):
        return self.role in {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}

    @property
    def can_manage_po(self):
        return self.role in {
            "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER",
        }

    @property
    def can_approve_grn(self):
        return self.role in {
            "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN", "PURCHASE_MANAGER",
        }

    @property
    def can_receive_grn(self):
        return self.role in {
            "SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN",
            "WAREHOUSE_INCHARGE", "WAREHOUSE_OPERATOR",
        }

    @property
    def can_view_all_warehouses(self):
        return self.role in {"SYSTEM_ADMIN", "HEAD_OFFICE_ADMIN"}

    def can_access_warehouse(self, warehouse):
        if self.can_view_all_warehouses:
            return True
        return self.location == warehouse

    # ---------- RECEIVING FORM AUTO-FILL HELPERS ----------

    @property
    def display_designation(self):
        """
        What to show in 'Designation' on the GRN receiving form.
        Priority: explicit designation → role display name → empty.
        """
        title = (self.designation or "").strip()
        if title:
            return title
        try:
            return self.get_role_display() or ""
        except Exception:
            return self.role or ""

    @property
    def display_full_name(self):
        """
        What to show in 'Received By' / 'Signature Name'.
        Priority: user full name → username.
        """
        full_name = (self.user.get_full_name() or "").strip()
        if full_name:
            return full_name
        return self.user.get_username()