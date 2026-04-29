from django.contrib import admin
from .models import Tenant


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'school_type', 'status', 'subscription_plan', 'is_active', 'created_at')
    list_filter = ('status', 'school_type', 'subscription_plan', 'created_at')
    search_fields = ('code', 'name', 'email', 'phone')
    readonly_fields = ('code', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'name', 'school_type', 'email', 'phone', 'address', 'region')
        }),
        ('Branding', {
            'fields': ('logo', 'motto', 'mission_statement', 'vision_statement', 'primary_color', 'secondary_color')
        }),
        ('Subscription', {
            'fields': ('status', 'subscription_plan', 'subscription_start', 'subscription_end', 
                      'max_students', 'max_teachers')
        }),
        ('Settings', {
            'fields': ('academic_year', 'current_term', 'grading_system', 
                      'allow_sms', 'allow_mobile_money')
        }),
        ('Grading Configuration', {
            'fields': (
                ('class_score_enabled', 'class_score_weight'),
                ('exam_score_enabled', 'exam_score_weight'),
                ('assignment_score_enabled', 'assignment_score_weight'),
                ('quiz_score_enabled', 'quiz_score_weight'),
                ('project_score_enabled', 'project_score_weight'),
                ('other_score_enabled', 'other_score_weight'),
                'pass_mark',
                ('grade_a1_min', 'grade_b2_min', 'grade_b3_min'),
                ('grade_c4_min', 'grade_c5_min', 'grade_c6_min'),
                ('grade_d7_min', 'grade_e8_min'),
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_schools', 'suspend_schools', 'extend_trial']
    
    def activate_schools(self, request, queryset):
        queryset.update(status='active')
        self.message_user(request, f"{queryset.count()} schools activated.")
    activate_schools.short_description = "Activate selected schools"
    
    def suspend_schools(self, request, queryset):
        queryset.update(status='suspended')
        self.message_user(request, f"{queryset.count()} schools suspended.")
    suspend_schools.short_description = "Suspend selected schools"
    
    def extend_trial(self, request, queryset):
        from django.utils import timezone
        from datetime import timedelta
        
        for school in queryset:
            school.subscription_end = timezone.now() + timedelta(days=14)
            school.save()
        
        self.message_user(request, f"Extended trial for {queryset.count()} schools.")
    extend_trial.short_description = "Extend trial by 14 days"
