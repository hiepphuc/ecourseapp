from django.contrib import admin
from courses.models import Category, Course, Lesson, Tag
from django.utils.safestring import mark_safe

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

admin.site.register(Category)
admin.site.register(Course)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(Tag)
