from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access.decorators import Unauthenticated
from apps.access.engine import check_access
from apps.business.mock_data import ORDERS, PRODUCTS, SHOPS


def _require_user(request):
    if request.auth_user is None:
        raise Unauthenticated()


class _ResourceList(APIView):
    element = None
    store = None

    def get(self, request):
        _require_user(request)
        user = request.auth_user

        if check_access(user.role_id, self.element, "read", is_owner=False):
            return Response(self.store)

        if check_access(user.role_id, self.element, "read", is_owner=None):
            own = [obj for obj in self.store if obj["owner_id"] == user.id]
            return Response(own)

        raise PermissionDenied()

    def post(self, request):
        _require_user(request)
        user = request.auth_user

        if not check_access(user.role_id, self.element, "create"):
            raise PermissionDenied()

        new_id = max((obj["id"] for obj in self.store), default=0) + 1
        obj = {"id": new_id, "owner_id": user.id, **request.data}
        self.store.append(obj)
        return Response(obj, status=201)


class _ResourceDetail(APIView):
    element = None
    store = None

    def _get_object(self, request, pk, action):
        _require_user(request)
        user = request.auth_user

        obj = next((o for o in self.store if o["id"] == pk), None)
        if obj is None:
            raise NotFound()

        is_owner = obj["owner_id"] == user.id
        if not check_access(user.role_id, self.element, action, is_owner=is_owner):
            raise PermissionDenied()

        return obj

    def get(self, request, pk):
        return Response(self._get_object(request, pk, "read"))

    def patch(self, request, pk):
        obj = self._get_object(request, pk, "update")
        for key, value in request.data.items():
            if key in ("id", "owner_id"):
                continue
            obj[key] = value
        return Response(obj)

    def delete(self, request, pk):
        obj = self._get_object(request, pk, "delete")
        self.store.remove(obj)
        return Response(status=204)


class ProductList(_ResourceList):
    element = "products"
    store = PRODUCTS


class ProductDetail(_ResourceDetail):
    element = "products"
    store = PRODUCTS


class OrderList(_ResourceList):
    element = "orders"
    store = ORDERS


class OrderDetail(_ResourceDetail):
    element = "orders"
    store = ORDERS


class ShopList(_ResourceList):
    element = "shops"
    store = SHOPS


class ShopDetail(_ResourceDetail):
    element = "shops"
    store = SHOPS
