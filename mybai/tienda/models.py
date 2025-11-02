from django.db import models
from django.contrib.auth.models import User



# 🛍️ PRODUCTO
class Product(models.Model):
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)  # para URLs amigables
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=12, decimal_places=2)
    sku = models.CharField(max_length=100, blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    imagen = models.ImageField(upload_to='products/', blank=True, null=True)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-creado']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['nombre']),
        ]

    def __str__(self):
        return self.nombre

    def is_available(self):
        return self.activo and self.stock > 0


# 🛒 ITEM DEL CARRITO
class CartItem(models.Model):
    # Soporta usuarios logueados y sesiones anónimas
    session_key = models.CharField(max_length=40, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    producto = models.ForeignKey(Product, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-agregado']
        indexes = [
            models.Index(fields=['session_key']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre}"

    @property
    def subtotal(self):
        return self.producto.precio * self.cantidad


# 📦 PEDIDO
class Order(models.Model):
    ESTADOS = (
        ('pendiente', 'Pendiente'),
        ('procesando', 'En proceso'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    direccion = models.TextField()
    telefono = models.CharField(max_length=30, blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    referencia = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f"Pedido #{self.id} - {self.estado}"


# 🧾 ITEM DENTRO DEL PEDIDO
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    cantidad = models.PositiveIntegerField(default=1)
    precio = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre if self.producto else 'producto eliminado'}"

    @property
    def subtotal(self):
        return self.precio * self.cantidad
