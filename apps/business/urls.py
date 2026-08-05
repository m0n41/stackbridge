from django.urls import path

from apps.business.views import (
    OrderDetail,
    OrderList,
    ProductDetail,
    ProductList,
    ShopDetail,
    ShopList,
)

urlpatterns = [
    path("products/", ProductList.as_view()),
    path("products/<int:pk>", ProductDetail.as_view()),
    path("orders/", OrderList.as_view()),
    path("orders/<int:pk>", OrderDetail.as_view()),
    path("shops/", ShopList.as_view()),
    path("shops/<int:pk>", ShopDetail.as_view()),
]
