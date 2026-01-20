# admin.py
from django.contrib import admin

# Try importing import_export, fallback to regular admin if not available
try:
    from import_export.admin import ImportExportModelAdmin

    HAS_IMPORT_EXPORT = True
except ImportError:
    HAS_IMPORT_EXPORT = False


    # Fallback to regular ModelAdmin
    class ImportExportModelAdmin(admin.ModelAdmin):
        pass

from .models import Product, Order, Category, Content, PageView, UserEvent, SEOSettings, SEOContent


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    list_display = ['name', 'price', 'category', 'stock', 'in_stock', 'created_at']
    list_filter = ['category', 'created_at', 'stock']
    search_fields = ['name', 'description', 'category']
    list_editable = ['price', 'stock']
    readonly_fields = ['created_at', 'updated_at', 'view_count']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'price', 'image', 'slug')
        }),
        ('Inventory', {
            'fields': ('category', 'stock')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Analytics', {
            'fields': ('view_count',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Order)
class OrderAdmin(ImportExportModelAdmin):
    list_display = ['id', 'user', 'total', 'status', 'payment_status', 'created_at']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    list_display = ['name', 'slug', 'content_count']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}

    def content_count(self, obj):
        return obj.content_set.count()

    content_count.short_description = 'Content Items'


@admin.register(Content)
class ContentAdmin(ImportExportModelAdmin):
    list_display = ['title', 'author', 'status', 'published_date', 'view_count']
    list_filter = ['status', 'categories', 'published_date']
    search_fields = ['title', 'content', 'author__username']
    filter_horizontal = ['categories']
    date_hierarchy = 'published_date'
    readonly_fields = ['view_count', 'created_at', 'updated_at']

    fieldsets = (
        ('Content', {
            'fields': ('title', 'slug', 'content', 'excerpt', 'author', 'featured_image')
        }),
        ('Categorization', {
            'fields': ('categories',)
        }),
        ('Publication', {
            'fields': ('status', 'published_date')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Analytics', {
            'fields': ('view_count',),
            'classes': ('collapse',)
        }),
    )


@admin.register(SEOSettings)
class SEOSettingsAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'meta_title']

    def has_add_permission(self, request):
        return not SEOSettings.objects.exists()


@admin.register(SEOContent)
class SEOContentAdmin(admin.ModelAdmin):
    list_display = ['content', 'focus_keyword', 'robots_index', 'robots_follow']
    list_filter = ['robots_index', 'robots_follow']
    search_fields = ['content__title', 'focus_keyword']


@admin.register(UserEvent)
class UserEventAdmin(admin.ModelAdmin):
    list_display = ['user', 'event_type', 'timestamp']
    list_filter = ['event_type', 'timestamp']
    search_fields = ['user__username', 'event_type']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ['url', 'user', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['url', 'user__username']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'


# Custom Admin Site
admin.site.site_header = "CocoPeaty Administration"
admin.site.site_title = "CocoPeaty Admin Portal"
admin.site.index_title = "Welcome to CocoPeaty Admin"