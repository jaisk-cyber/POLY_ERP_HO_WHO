# # # from django.urls import path
# # # from . import views

# # # urlpatterns = [
# # #     path("", views.product_list, name="product_list"),
# # #     path("products/new/", views.product_create, name="product_create"),
# # #     path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
# # #     path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
# # #     path('product/<int:pk>/', views.product_detail, name='product_detail'),

# # # ]









# # from django.urls import path

# # from . import views


# # urlpatterns = [
# #     path("", views.product_list, name="product_list"),
# #     path("products/new/", views.product_create, name="product_create"),
# #     path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
# #     path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
# #     path("product/<int:pk>/", views.product_detail, name="product_detail"),
# # ]












# # products/urls.py



# from django.urls import path

# from . import views


# urlpatterns = [
#     # Product List
#     path("",views.product_list, name="product_list",),

#     # Add Product
#     path("products/new/",views.product_create,name="product_create",),

#     # Edit Product
#     path("products/<int:pk>/edit/",views.product_edit,name="product_edit",),

#     # Delete Product
#     path("products/<int:pk>/delete/",views.product_delete,name="product_delete",),

#     # Product Details
#     path("product/<int:pk>/",views.product_detail,name="product_detail",),
# ]








#===================================DASHBOARD=======================================================================================







# products/urls.py

from django.urls import path
from . import views

app_name = "products"

urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("new/", views.product_create, name="product_create"),
    path("<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("<int:pk>/", views.product_detail, name="product_detail"),
]