from django.shortcuts import render,redirect,get_object_or_404
from .forms import loginform,registrationform,orderform
from django.contrib.auth import login,logout,authenticate
from .models import Product,Cart,CartItem,OrderForm
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
# Create your views here.
def main(request):
    products = Product.objects.all()
    data = {
        "products": products
    }
    return render(request,"glavnaya.html",data)
def login_view(request):
    if request.method == "POST":
        form = loginform(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password = password)
            if user is not None:
                login(request,user)
                return redirect ("/")
    else:
        form = loginform()
        data = {
            "form": form,
        }
        return render(request,"login.html",data)
@login_required
def cart(request):
    cart = Cart.objects.filter(user=request.user).first()
    if cart is None:
        cart = Cart.objects.create(user=request.user)
    items = cart.items.all()
    total_quantity = sum(item.quantity for item in items)
    total_price = sum(item.product.price * item.quantity for item in items)
    data = {
        "cart": cart,
        "items": items,
        "total_quantity": total_quantity,
        "total_price": total_price,
    }
    return render(request,"korzina.html",data)
@login_required
def add_to_cart(request,product_id):
    product = get_object_or_404(Product, id = product_id)
    cart,_= Cart.objects.get_or_create(user=request.user)
    cartitem,is_created= CartItem.objects.get_or_create(cart=cart,product=product)
    if not is_created:
        cartitem.quantity+=1
        cartitem.save()
    return redirect ("/")
def register_view(request):
    if request.method == "POST":
        form = registrationform(request.POST)
        if form.is_valid():
            User = form.save()
            login(request,User)
            return redirect ("/")
    else:
        form = registrationform()
        data = {
            "form": form,
        }
        return render(request,"register.html",data)
def logout_view(request):
    logout(request)
    return redirect ("/")
@login_required
def success(request):
    return render (request,"success.html")
def order(request):
    if request.method=="POST":
        form=orderform(request.POST)
        if form.is_valid():
            new_order=OrderForm.objects.create(user=request.user)
            header=f"Ваш заказ под номером {new_order.id} принят"
            message=f"""
Спасибо за ваше доверие к нам, детали вашего заказа:
Имя:{form.cleaned_data["name"]}
Почта:{form.cleaned_data["email"]}
Адрес:{form.cleaned_data["address"]}"""
            user_email=form.cleaned_data["email"]
            send_mail(header,message,settings.DEFAULT_FROM_EMAIL,[user_email])
            cart=Cart.objects.get(user=request.user)
            CartItem.objects.filter(cart=cart).delete()
            return redirect ("/success")
    else:form=orderform()
    return render (request,"order.html",{"form":form})

            
            