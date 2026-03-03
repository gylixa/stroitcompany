# site_1/admin.py

from django.contrib import admin
from .models import Project, Building, Material
from .models import Feedback

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'supplier']
    list_filter = ['type']
    search_fields = ['name', 'supplier']


class BuildingInline(admin.TabularInline):
    model = Building
    extra = 0

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'created_at']
    search_fields = ['name', 'city']
    inlines = [BuildingInline]

@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'floors', 'apartments_count', 'status']
    list_filter = ['project', 'status', 'materials']
    filter_horizontal = ('materials',)  # ← удобный выбор материалов!

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'feedback_type_display', 'message_preview']
    list_filter = ['feedback_type']
    search_fields = ['name', 'email', 'message']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'email', 'feedback_type')
        }),
        ('Сообщение', {
            'fields': ('message',)
        }),
    )
    
    def feedback_type_display(self, obj):
        """Отображение типа сообщения с иконкой"""
        icons = {
            'general': '💬',
            'bug': '🐛',
            'feature': '✨',
        }
        return f"{icons.get(obj.feedback_type, '💬')} {obj.get_feedback_type_display()}"
    feedback_type_display.short_description = 'Тип сообщения'
    feedback_type_display.admin_order_field = 'feedback_type'
    
    def message_preview(self, obj):
        """Предпросмотр сообщения"""
        return obj.message[:100] + '...' if len(obj.message) > 100 else obj.message
    message_preview.short_description = 'Сообщение'