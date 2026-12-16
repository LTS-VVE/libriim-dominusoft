from django.contrib import admin

from .models import Order, OrderItem
from .services import cancel_order, move_orders


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    fields = readonly_fields = ["book", "title", "price", "quantity"]

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["code", "first_name", "last_name", "phone", "city",
                    "total", "status", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["code", "email", "phone", "last_name"]
    # status is changed only with the actions below, so stock stays correct
    readonly_fields = ["code", "user", "status", "total", "cancel_reason", "created_at",
                       "confirmed_at", "shipped_at", "delivered_at", "cancelled_at"]
    inlines = [OrderItemInline]
    actions = ["confirm", "ship", "deliver", "cancel"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        # orders stay in the history, even cancelled ones
        return False

    def move(self, request, queryset, allowed, new_status):
        changed = move_orders(queryset, allowed, new_status)
        self.message_user(request, f"U ndryshuan {changed} porosi.")
    
    @admin.action(description="Konfirmo (nga Në pritje)", permissions=["change"])
    def confirm(self, request, queryset):
        self.move(request, queryset, [Order.Status.PENDING], Order.Status.CONFIRMED)

    @admin.action(description="Shëno si Dërguar", permissions=["change"])
    def ship(self, request, queryset):
        self.move(request, queryset, [Order.Status.CONFIRMED], Order.Status.SHIPPED)

    @admin.action(description="Shëno si Dorëzuar", permissions=["change"])
    def deliver(self, request, queryset):
        self.move(request, queryset, [Order.Status.SHIPPED], Order.Status.DELIVERED)

    @admin.action(description="Anulo dhe kthe stokun", permissions=["change"])
    def cancel(self, request, queryset):
        done = sum(cancel_order(order, "Anuluar nga admini") for order in queryset)
        self.message_user(request, f"U anuluan {done} porosi.")