from django.contrib import admin
from .models import Student, StudentEnrollment


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'get_full_name', 'gender', 'current_class', 'status', 'school', 'created_at')
    list_filter = ('school', 'gender', 'status', 'current_class', 'created_at')
    search_fields = ('student_id', 'first_name', 'last_name', 'email', 'parent_name')
    readonly_fields = ('student_id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('School', {
            'fields': ('school', 'student_id', 'user')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'middle_name', 'last_name', 'date_of_birth', 'gender', 'photo')
        }),
        ('Contact Information', {
            'fields': ('phone', 'email', 'address', 'region', 'ghana_card_number')
        }),
        ('Academic Information', {
            'fields': ('current_class', 'admission_date', 'admission_number', 'previous_school', 'status')
        }),
        ('Parent/Guardian Information', {
            'fields': ('parent_name', 'parent_phone', 'parent_email', 'parent_address', 'parent_occupation')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship')
        }),
        ('Medical Information', {
            'fields': ('blood_group', 'allergies', 'medical_conditions'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('school', 'current_class', 'current_class__division', 'current_class__grade_level', 'user')


@admin.register(StudentEnrollment)
class StudentEnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'academic_year', 'division', 'grade_level', 'class_stream', 'status')
    list_filter = ('school', 'academic_year', 'division', 'grade_level', 'status')
    search_fields = ('student__student_id', 'student__first_name', 'student__last_name')
