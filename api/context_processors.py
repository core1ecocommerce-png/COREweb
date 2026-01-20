from .models import Content, SEOSettings

def site_content(request):
    return {
        'recent_content': Content.objects.filter(status='published')[:5]
    }

def seo_settings(request):
    try:
        settings = SEOSettings.objects.first()
        return {'seo_settings': settings}
    except:
        return {'seo_settings': None}