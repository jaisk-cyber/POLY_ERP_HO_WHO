



# # from django.urls import path

# # from . import views


# # app_name = "purchase_management"


# # urlpatterns = [

# #     # Purchase dashboard
# #     path("", views.dashboard, name="dashboard"),

# #     # Supplier management
# #     path("suppliers/", views.supplier_list, name="supplier_list"),
# #     path("suppliers/new/", views.supplier_create, name="supplier_create"),

# #     # Purchase Orders (Head Office)
# #     path("po/", views.po_list, name="po_list"),
# #     path("po/new/", views.po_create, name="po_create"),
# #     path("po/<int:pk>/", views.po_detail, name="po_detail"),
# #     path("po/<int:pk>/edit/", views.po_edit, name="po_edit"),

# #     # GRN register
# #     path("grn/", views.grn_list, name="grn_list"),
# #     path("grn/new/", views.grn_create, name="grn_create"),
# #     path("grn/<int:pk>/edit/", views.grn_edit, name="grn_edit"),
# #     path("grn/<int:pk>/post/", views.grn_post, name="grn_post"),
# #     path("grn/<int:pk>/print/", views.grn_print, name="grn_print"),
# #     path(
# #         "grn/<int:pk>/quality-update/",
# #         views.grn_quality_update,
# #         name="grn_quality_update",
# #     ),

# #     # GRN from PO (Warehouse Incharge)
# #     path(
# #         "po/<int:po_pk>/grn/new/",
# #         views.grn_create_from_po,
# #         name="grn_create_from_po",
# #     ),

# #     # Billed and unbilled material register
# #     path(
# #         "material-billing/",
# #         views.material_billing,
# #         name="material_billing",
# #     ),
# #     path(
# #         "material-billing/<int:pk>/update/",
# #         views.billing_update,
# #         name="billing_update",
# #     ),
# #     path(
# #         "grn/<int:pk>/billing-update/",
# #         views.grn_billing_update,
# #         name="grn_billing_update",
# #     ),

# #     # Department stock ledger
# #     path(
# #         "department-stock/",
# #         views.department_stock,
# #         name="department_stock",
# #     ),
# # ]


















# from django.urls import path
# from . import views

# app_name = "purchase_management"

# urlpatterns = [
#     # Dashboard (role-aware)
#     path("", views.dashboard, name="dashboard"),

#     # Suppliers
#     path("suppliers/", views.supplier_list, name="supplier_list"),
#     path("suppliers/new/", views.supplier_create, name="supplier_create"),

#     # Purchase Orders (HO)
#     path("po/", views.po_list, name="po_list"),
#     path("po/new/", views.po_create, name="po_create"),
#     path("po/<int:pk>/", views.po_detail, name="po_detail"),
#     path("po/<int:pk>/edit/", views.po_edit, name="po_edit"),

#     # GRN register + print + post
#     path("grn/", views.grn_list, name="grn_list"),
#     path("grn/<int:pk>/post/", views.grn_post, name="grn_post"),
#     path("grn/<int:pk>/print/", views.grn_print, name="grn_print"),
#     path("grn/<int:pk>/quality-update/", views.grn_quality_update,
#          name="grn_quality_update"),

#     # Warehouse receiving (the second form)
#     path("warehouse/grn/<int:grn_pk>/receive/", views.grn_receive, name="grn_receive"),

#     # Billing register
#     path("material-billing/", views.material_billing, name="material_billing"),
#     path("material-billing/<int:pk>/update/", views.billing_update,
#          name="billing_update"),
#     path("grn/<int:pk>/billing-update/", views.grn_billing_update,
#          name="grn_billing_update"),

#     # Department stock
#     path("department-stock/", views.department_stock, name="department_stock"),
# ]












# purchase_management/urls.py


from django.urls import path

from . import views

app_name = "purchase_management"

urlpatterns = [
    # Dashboard (role-aware)
    path("", views.dashboard, name="dashboard"),

    # Suppliers
    path("suppliers/abc/xyz/s", views.supplier_list, name="supplier_list"),
    path("suppliers/new/", views.supplier_create, name="supplier_create"),

    # Purchase Orders (Head Office)
    path("po/", views.po_list, name="po_list"),
    path("po/new/", views.po_create, name="po_create"),
    path("po/<int:pk>/", views.po_detail, name="po_detail"),
    path("po/<int:pk>/edit/", views.po_edit, name="po_edit"),

    # GRN register + print + quality
    path("grn/", views.grn_list, name="grn_list"),
    path("grn/<int:pk>/print/", views.grn_print, name="grn_print"),
    path(
        "grn/<int:pk>/quality-update/",
        views.grn_quality_update,
        name="grn_quality_update",
    ),

    # Warehouse receiving (multi-batch form)
    path(
        "warehouse/grn/<int:grn_pk>/receive/",
        views.grn_receive,
        name="grn_receive",
    ),

    # Billing register
    path("material-billing/", views.material_billing, name="material_billing"),
    path(
        "material-billing/<int:pk>/update/",
        views.billing_update,
        name="billing_update",
    ),
    path(
        "grn/<int:pk>/billing-update/",
        views.grn_billing_update,
        name="grn_billing_update",
    ),

    # Department stock ledger
    path("department-stock/", views.department_stock, name="department_stock"),
    path("stock/issue/", views.stock_issue, name="stock_issue"),

    
]