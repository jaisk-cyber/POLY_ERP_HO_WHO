




# from django.urls import path
# from . import views

# app_name = "sales_management"

# urlpatterns = [

#     # =====================================================
#     # SALES DASHBOARD
#     # =====================================================
#     path(
#         "",
#         views.dashboard,
#         name="dashboard",
#     ),

#     # =====================================================
#     # CUSTOMERS
#     # =====================================================
#     path(
#         "customers/",
#         views.customer_list,
#         name="customer_list",
#     ),
#     path(
#         "customers/new/",
#         views.customer_create,
#         name="customer_create",
#     ),
#     path(
#         "customers/<int:pk>/",
#         views.customer_detail,
#         name="customer_detail",
#     ),
#     path(
#         "customers/<int:pk>/edit/",
#         views.customer_edit,
#         name="customer_edit",
#     ),

#     # =====================================================
#     # SALES ORDERS
#     # =====================================================
#     path(
#         "orders/",
#         views.sales_order_list,
#         name="sales_order_list",
#     ),
#     path(
#         "orders/new/",
#         views.sales_order_create,
#         name="sales_order_create",
#     ),
#     path(
#         "orders/<int:pk>/",
#         views.sales_order_detail,
#         name="sales_order_detail",
#     ),
#     path(
#         "orders/<int:pk>/edit/",
#         views.sales_order_edit,
#         name="sales_order_edit",
#     ),
#     path(
#         "orders/<int:pk>/approve/",
#         views.sales_order_approve,
#         name="sales_order_approve",
#     ),
#     path(
#         "orders/<int:pk>/cancel/",
#         views.sales_order_cancel,
#         name="sales_order_cancel",
#     ),

#     # =====================================================
#     # DELIVERY CHALLANS
#     # =====================================================
#     path(
#         "delivery-challans/",
#         views.delivery_challan_list,
#         name="delivery_challan_list",
#     ),
#     path(
#         "delivery-challans/new/",
#         views.delivery_challan_create,
#         name="delivery_challan_create",
#     ),
#     path(
#         "delivery-challans/<int:pk>/",
#         views.delivery_challan_detail,
#         name="delivery_challan_detail",
#     ),
#     path(
#         "delivery-challans/<int:pk>/dispatch/",
#         views.delivery_challan_dispatch,
#         name="delivery_challan_dispatch",
#     ),

#     # =====================================================
#     # DELIVERY ORDERS
#     # HEAD OFFICE -> WAREHOUSE -> DISPATCH
#     # =====================================================
#     path(
#         "delivery-orders/",
#         views.do_list,
#         name="delivery_order_list",
#     ),
#     path(
#         "delivery-orders/new/",
#         views.do_create,
#         name="delivery_order_create",
#     ),
#     path(
#         "delivery-orders/generate/",
#         views.do_create,
#         name="delivery_order_generate",
#     ),
#     path(
#         "delivery-orders/<int:pk>/",
#         views.do_detail,
#         name="delivery_order_detail",
#     ),
#     path(
#         "delivery-orders/<int:pk>/dispatch/",
#         views.do_dispatch,
#         name="delivery_order_dispatch",
#     ),
#     path(
#         "delivery-orders/<int:pk>/cancel/",
#         views.do_cancel,
#         name="delivery_order_cancel",
#     ),
#     path(
#         "delivery-orders/<int:pk>/billing-update/",
#         views.do_billing_update,
#         name="delivery_order_billing_update",
#     ),

#     # =====================================================
#     # SALES INVOICES
#     # =====================================================
#     path(
#         "invoices/",
#         views.sales_invoice_list,
#         name="sales_invoice_list",
#     ),
#     path(
#         "invoices/new/",
#         views.sales_invoice_create,
#         name="sales_invoice_create",
#     ),
#     path(
#         "invoices/<int:pk>/",
#         views.sales_invoice_detail,
#         name="sales_invoice_detail",
#     ),
#     path(
#         "invoices/<int:pk>/issue/",
#         views.sales_invoice_issue,
#         name="sales_invoice_issue",
#     ),
#     path(
#         "invoices/<int:pk>/payment/",
#         views.sales_invoice_payment,
#         name="sales_invoice_payment",
#     ),
#     path(
#         "invoices/<int:pk>/cancel/",
#         views.sales_invoice_cancel,
#         name="sales_invoice_cancel",
#     ),
# ]












#sales/urls.py


from django.urls import path
from . import views

app_name = "sales_management"

urlpatterns = [

    # =====================================================
    # SALES DASHBOARD
    # =====================================================
    path(
        "",
        views.dashboard,
        name="dashboard",
    ),

    # =====================================================
    # CUSTOMERS
    # =====================================================
    path(
        "customers/",
        views.customer_list,
        name="customer_list",
    ),
    path(
        "customers/new/",
        views.customer_create,
        name="customer_create",
    ),
    path(
        "customers/<int:pk>/",
        views.customer_detail,
        name="customer_detail",
    ),
    path(
        "customers/<int:pk>/edit/",
        views.customer_edit,
        name="customer_edit",
    ),

    # =====================================================
    # SALES ORDERS
    # =====================================================
    path(
        "orders/",
        views.sales_order_list,
        name="sales_order_list",
    ),
    path(
        "orders/new/",
        views.sales_order_create,
        name="sales_order_create",
    ),
    path(
        "orders/<int:pk>/",
        views.sales_order_detail,
        name="sales_order_detail",
    ),
    path(
        "orders/<int:pk>/edit/",
        views.sales_order_edit,
        name="sales_order_edit",
    ),
    path(
        "orders/<int:pk>/approve/",
        views.sales_order_approve,
        name="sales_order_approve",
    ),
    path(
        "orders/<int:pk>/cancel/",
        views.sales_order_cancel,
        name="sales_order_cancel",
    ),

    # =====================================================
    # DELIVERY CHALLANS
    # =====================================================
    path(
        "delivery-challans/",
        views.delivery_challan_list,
        name="delivery_challan_list",
    ),
    path(
        "delivery-challans/new/",
        views.delivery_challan_create,
        name="delivery_challan_create",
    ),
    path(
        "delivery-challans/<int:pk>/",
        views.delivery_challan_detail,
        name="delivery_challan_detail",
    ),
    path(
        "delivery-challans/<int:pk>/dispatch/",
        views.delivery_challan_dispatch,
        name="delivery_challan_dispatch",
    ),

    # =====================================================
    # DELIVERY ORDERS
    # HEAD OFFICE -> WAREHOUSE -> DISPATCH
    # =====================================================
    path(
        "delivery-orders/",
        views.do_list,
        name="delivery_order_list",
    ),
    path(
        "delivery-orders/new/",
        views.do_create,
        name="delivery_order_create",
    ),
    path(
        "delivery-orders/generate/",
        views.do_create,
        name="delivery_order_generate",
    ),
    path(
        "delivery-orders/<int:pk>/",
        views.do_detail,
        name="delivery_order_detail",
    ),
    path(
        "delivery-orders/<int:pk>/dispatch/",
        views.do_dispatch,
        name="delivery_order_dispatch",
    ),
    path(
        "delivery-orders/<int:pk>/cancel/",
        views.do_cancel,
        name="delivery_order_cancel",
    ),
    path(
        "delivery-orders/<int:pk>/billing-update/",
        views.do_billing_update,
        name="delivery_order_billing_update",
    ),

    # -----------------------------------------------------
    # DELIVERY ORDER ALIASES (Fixes the NoReverseMatch error)
    # These point to the exact same views/URLs, but allow 
    # views.py to use the shorter names like 'do_detail'.
    # -----------------------------------------------------
    path(
        "delivery-orders/",
        views.do_list,
        name="do_list",
    ),
    path(
        "delivery-orders/new/",
        views.do_create,
        name="do_create",
    ),
    path(
        "delivery-orders/<int:pk>/",
        views.do_detail,
        name="do_detail",
    ),
    path(
        "delivery-orders/<int:pk>/dispatch/",
        views.do_dispatch,
        name="do_dispatch",
    ),
    path(
        "delivery-orders/<int:pk>/cancel/",
        views.do_cancel,
        name="do_cancel",
    ),
    path(
        "delivery-orders/<int:pk>/billing-update/",
        views.do_billing_update,
        name="do_billing_update",
    ),

    # =====================================================
    # SALES INVOICES
    # =====================================================
    path(
        "invoices/",
        views.sales_invoice_list,
        name="sales_invoice_list",
    ),
    path(
        "invoices/new/",
        views.sales_invoice_create,
        name="sales_invoice_create",
    ),
    path(
        "invoices/<int:pk>/",
        views.sales_invoice_detail,
        name="sales_invoice_detail",
    ),
    path(
        "invoices/<int:pk>/issue/",
        views.sales_invoice_issue,
        name="sales_invoice_issue",
    ),
    path(
        "invoices/<int:pk>/payment/",
        views.sales_invoice_payment,
        name="sales_invoice_payment",
    ),
    path(
        "invoices/<int:pk>/cancel/",
        views.sales_invoice_cancel,
        name="sales_invoice_cancel",
    ),



      path(
        "delivery-orders/<int:pk>/print/",
        views.delivery_order_print,
        name="do_print",
    ),



]