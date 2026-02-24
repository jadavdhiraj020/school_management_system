from django.contrib import admin
from .models import FeeStructure, FeePayment


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("fee_type", "class_ref", "school", "amount", "due_date")
    search_fields = ("class_ref__name",)
    list_filter = ("fee_type", "school", "class_ref")


@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):
    list_display = ("student", "fee_structure", "amount_paid", "payment_date", "payment_method", "status")
    search_fields = ("student__user__username", "transaction_id")
    list_filter = ("status", "payment_method", "payment_date")
    ordering = ("-payment_date",)
