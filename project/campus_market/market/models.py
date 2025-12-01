from django.db import models
from django.contrib.auth.models import User    
from django.db import models
from django.conf import settings
from django.utils import timezone

class Goods(models.Model):
    name = models.CharField(max_length=100, verbose_name="Product Name")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Product Price")
    desc = models.TextField(blank=True, null=True, verbose_name="Product Description")
    image = models.CharField(max_length=200, blank=True, null=True, verbose_name="Product Image")

    def __str__(self):
        return self.name  

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Product"

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  
    goods = models.ForeignKey(Goods, on_delete=models.CASCADE)  
    count = models.IntegerField(default=1)  
    add_time = models.DateTimeField(auto_now_add=True)  

class Order(models.Model):
    """Order Main Model: Stores basic order info and payment status"""
    ORDER_STATUS_CHOICES = (
        ('unpaid', 'Unpaid'), 
        ('paid', 'Paid'),    
        ('canceled', 'Canceled'),
    )
    
    order_id = models.CharField(
        max_length=32, 
        unique=True, 
        verbose_name="Order Number",
        help_text="Format example: ORDER_20251121001"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        verbose_name="User"
    )
    
    total_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Total Amount"
    )
    
    status = models.CharField(
        max_length=10, 
        choices=ORDER_STATUS_CHOICES, 
        default='unpaid', 
        verbose_name="Order Status"
    )
    
    create_time = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Creation Time"
    )
    
    pay_time = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Payment Time"
    )

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ['-create_time'] 

    def __str__(self):
        return f"Order {self.order_id} ({self.user.username})"


class OrderItem(models.Model):
    """Order Item Model: Stores product details corresponding to the order"""
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE, 
        related_name="items", 
        verbose_name="Order"
    )
    product_id = models.IntegerField(verbose_name="Product ID")
    product_name = models.CharField(max_length=100, verbose_name="Product Name")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Quantity")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Unit Price")

    class Meta:
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"

    def __str__(self):
        return f"{self.product_name} ({self.quantity} pcs)"
    


