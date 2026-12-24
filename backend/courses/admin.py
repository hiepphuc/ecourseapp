from django.contrib import admin
from courses.models import Category, Course, Lesson, Comment, Tag
from django.db.models import Count
from django.utils.safestring import mark_safe
from django.urls import path
from django.template.response import TemplateResponse

class LessonAdmin(admin.ModelAdmin):
    list_display = ['id', 'subject', 'active', 'created_date']
    search_fields = ['subject']
    list_filter = ['id', 'subject', 'created_date']
    readonly_fields = ['image_view']

    def image_view(self, lesson: Lesson):
        if lesson.image:
            return mark_safe(f'<img src="/static/{lesson.image}" width="200" />')

    class Media:
        css = {
            'all': ('/static/css/styles.css',)
        }

class MyAdminSite(admin.AdminSite):
    site_header = 'eCourseApp'

    def get_urls(self):
        return [
            path('stats/', self.stats_view)
        ] + super().get_urls()

    def stats_view(self, request):
        stats = Category.objects.annotate(count=Count('course__id')).values('id', 'name', 'count')

        return TemplateResponse(request, 'admin/stats.html', {
            'stats': stats
        })

admin_site = MyAdminSite()

admin_site.register(Category)
admin_site.register(Course)
admin_site.register(Lesson, LessonAdmin)
admin_site.register(Tag)
admin_site.register(Comment)
