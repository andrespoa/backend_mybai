from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Product, CartItem
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from .models import Order, OrderItem 

# Ver carrito
def ver_carrito(request):
    if request.user.is_authenticated:
        items = CartItem.objects.filter(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
        items = CartItem.objects.filter(session_key=request.session.session_key)

    datos = []
    total = 0
    for item in items:
        subtotal = item.producto.precio * item.cantidad
        total += subtotal
        datos.append({
            'id': item.id,
            'producto': item.producto.nombre,
            'precio': float(item.producto.precio),
            'cantidad': item.cantidad,
            'subtotal': float(subtotal)
        })

    return JsonResponse({'items': datos, 'total': total})


# Agregar producto al carrito
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Product, id=producto_id)

    if request.user.is_authenticated:
        item, creado = CartItem.objects.get_or_create(user=request.user, producto=producto)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
        item, creado = CartItem.objects.get_or_create(session_key=request.session.session_key, producto=producto)

    item.cantidad += 1
    item.save()
    return JsonResponse({'mensaje': f'{producto.nombre} agregado al carrito', 'cantidad': item.cantidad})


#  Actualizar cantidad
def actualizar_cantidad(request, item_id, nueva_cantidad):
    item = get_object_or_404(CartItem, id=item_id)
    item.cantidad = nueva_cantidad
    item.save()
    return JsonResponse({'mensaje': 'Cantidad actualizada', 'nueva_cantidad': item.cantidad})


# Eliminar producto del carrito
def eliminar_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    return JsonResponse({'mensaje': 'Producto eliminado del carrito'})


#  Vaciar carrito (opcional)
def vaciar_carrito(request):
    if request.user.is_authenticated:
        CartItem.objects.filter(user=request.user).delete()
    else:
        session_key = request.session.session_key
        if session_key:
            CartItem.objects.filter(session_key=session_key).delete()

    return JsonResponse({'mensaje': 'Carrito vaciado'})
def finalizar_pedido(request):
    """
    Crea un pedido a partir del carrito actual.
    """
    if request.user.is_authenticated:
        carrito_items = CartItem.objects.filter(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
        carrito_items = CartItem.objects.filter(session_key=request.session.session_key)

    if not carrito_items.exists():
        messages.warning(request, "Tu carrito está vacío.")
        return redirect('ver_carrito')

    if request.method == "POST":
        direccion = request.POST.get('direccion')
        telefono = request.POST.get('telefono')

        total = sum(item.subtotal for item in carrito_items)

        try:
            with transaction.atomic():
                pedido = Order.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    total=total,
                    direccion=direccion,
                    telefono=telefono
                )

                for item in carrito_items:
                    OrderItem.objects.create(
                        order=pedido,
                        producto=item.producto,
                        cantidad=item.cantidad,
                        precio=item.producto.precio
                    )

                carrito_items.delete()

            messages.success(request, f"✅ Pedido #{pedido.id} realizado con éxito.")
            return redirect('inicio')

        except Exception as e:
            messages.error(request, f"⚠️ Error al procesar el pedido: {e}")
            return redirect('ver_carrito')

    total = sum(item.subtotal for item in carrito_items)
    context = {'carrito_items': carrito_items, 'total': total}
    return render(request, 'finalizar_pedido.html', context)
