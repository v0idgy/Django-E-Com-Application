from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.generic import DetailView, ListView, TemplateView

from .models import Category, Product
from .services import add_product_to_cart, create_order_from_cart, get_or_create_cart, remove_product_from_cart


class ProductListView(ListView):
    template_name = "store/product_list.html"
    context_object_name = "products"
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.select_related("category").filter(is_active=True)
        category_slug = self.kwargs.get("category_slug")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.filter(is_active=True)
        return context


class ProductDetailView(DetailView):
    template_name = "store/product_detail.html"
    context_object_name = "product"
    queryset = Product.objects.select_related("category").filter(is_active=True)


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully.")
            return redirect("store:product_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


class CartDetailView(TemplateView):
    template_name = "store/cart_detail.html"

    def get(self, request, *args, **kwargs):
        session_key = _get_session_key(request)
        cart = get_or_create_cart(user=request.user, session_key=session_key)
        return render(request, self.template_name, {"cart": cart})


def add_to_cart(request, product_id: int):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    session_key = _get_session_key(request)
    cart = get_or_create_cart(user=request.user, session_key=session_key)
    quantity = int(request.POST.get("quantity", 1))
    add_product_to_cart(cart, product, quantity=quantity)
    messages.success(request, f"Added {product.name} to cart")
    return redirect("store:cart")


def remove_from_cart(request, product_id: int):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    session_key = _get_session_key(request)
    cart = get_or_create_cart(user=request.user, session_key=session_key)
    remove_product_from_cart(cart, product)
    messages.info(request, f"Removed {product.name} from cart")
    return redirect("store:cart")


@method_decorator(login_required, name="dispatch")
class CheckoutView(TemplateView):
    template_name = "store/checkout.html"

    def get(self, request, *args, **kwargs):
        session_key = _get_session_key(request)
        cart = get_or_create_cart(user=request.user, session_key=session_key)
        return render(request, self.template_name, {"cart": cart})

    def post(self, request, *args, **kwargs):
        session_key = _get_session_key(request)
        cart = get_or_create_cart(user=request.user, session_key=session_key)
        if not cart.items.exists():
            messages.error(request, "Your cart is empty.")
            return redirect("store:cart")

        try:
            order = create_order_from_cart(cart, request.user)
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("store:cart")

        return redirect(reverse("store:checkout_success", kwargs={"order_id": order.id}))


@method_decorator(login_required, name="dispatch")
class CheckoutSuccessView(TemplateView):
    template_name = "store/checkout_success.html"

    def get(self, request, *args, **kwargs):
        return render(
            request,
            self.template_name,
            {"order_id": self.kwargs.get("order_id")},
        )


def _get_session_key(request) -> str:
    if request.session.session_key is None:
        request.session.save()
    return request.session.session_key
