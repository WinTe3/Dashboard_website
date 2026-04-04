from django.contrib import admin
from .models import City, Indicator, Complaint


class IndicatorInline(admin.TabularInline):
    model = Indicator
    extra = 0


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'population')
    search_fields = ('name',)
    inlines = [IndicatorInline]


@admin.register(Indicator)
class IndicatorAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'city', 'category', 'value', 'unit', 'status', 'priority', 'timestamp',
    )
    list_filter = ('category', 'status', 'priority', 'city')
    search_fields = ('name', 'city__name')

    actions = ['mark_good', 'mark_warn', 'mark_danger']

    @admin.action(description='Пометить как Норма')
    def mark_good(self, request, queryset):
        queryset.update(status='good')

    @admin.action(description='Пометить как Внимание')
    def mark_warn(self, request, queryset):
        queryset.update(status='warn')

    @admin.action(description='Пометить как Критично')
    def mark_danger(self, request, queryset):
        queryset.update(status='danger')


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'district', 'status', 'created_at')
    list_filter = ('category', 'status', 'district')
    search_fields = ('title', 'description', 'district', 'address')

    actions = ['take_to_work', 'mark_done']

    @admin.action(description='Взять в работу')
    def take_to_work(self, request, queryset):
        queryset.update(status='work')

    @admin.action(description='Отметить как решённые')
    def mark_done(self, request, queryset):
        queryset.update(status='done')
