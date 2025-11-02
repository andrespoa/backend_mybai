from django.contrib import admin
from .models import Product, CartItem, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'stock', 'activo', 'creado')
    search_fields = ('nombre', 'sku')
    prepopulated_fields = {'slug': ('nombre',)}

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('producto', 'cantidad', 'user', 'session_key', 'agregado')
    search_fields = ('producto__nombre', 'user__username')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('producto', 'cantidad', 'precio')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total', 'estado', 'created')
    list_filter = ('estado', 'created')
    inlines = [OrderItemInline]
    readonly_fields = ('created', 'updated')
