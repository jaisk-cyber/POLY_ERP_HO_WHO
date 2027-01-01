


# # from django.contrib import admin
# # from django.urls import path, include

# # admin.site.site_header = "AVG Polymers Master Admin Panel"
# # admin.site.site_title = "AVG Polymers Admin Panel"
# # admin.site.index_title = "Welcome to AVG Polymers Dashboard"

# # urlpatterns = [
# #     path("admin/", admin.site.urls),

# #     path("accounts/", include("django.contrib.auth.urls")),

# #     path("", include("products.urls")),

# #     path("purchase_management/", include("purchase_management.urls")),
# # ]














# from django.contrib import admin
# from django.urls import path, include

# admin.site.site_header = "AVG Polymers Master Admin Panel"
# admin.site.site_title = "AVG Polymers Admin Panel"
# admin.site.index_title = "Welcome to AVG Polymers Dashboard"

# urlpatterns = [
#     path("admin/master/admin", admin.site.urls),

#     # Login and logout
#     path("accounts/", include("django.contrib.auth.urls")),

#     # User and role management
#     path("accounts/manage/", include("accounts.urls")),

#     # Product Master
#     path("", include("products.urls")),

#     # Purchase Management
#     path(
#         "purchase_management/",
#         include("purchase_management.urls"),
#     ),

#     path(
#         "sales_management/",
#         include("sales_management.urls"),
#     ),
    
# ]













# config/urls.py

from django.contrib import admin
from django.urls import path, include
from products.views import root_dashboard

admin.site.site_header = "AVG Polymers Master Admin Panel"
admin.site.site_title = "AVG Polymers Admin Panel"
admin.site.index_title = "Welcome to AVG Polymers Dashboard"

urlpatterns = [
    path("admin/master/admin", admin.site.urls),

    # Home page — global name (no namespace)
    path("", root_dashboard, name="root_dashboard"),

    # Auth
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/manage/", include("accounts.urls")),

    # Products — namespaced as products:*
    path("products/", include(("products.urls", "products"), namespace="products")),

    # Purchase — namespaced as purchase_management:*
    path(
        "purchase_management/",
        include(("purchase_management.urls", "purchase_management"),
                namespace="purchase_management"),
    ),

    # Sales — namespaced as sales_management:*
    path(
        "sales_management/",
        include(("sales_management.urls", "sales_management"),
                namespace="sales_management"),
    ),
]