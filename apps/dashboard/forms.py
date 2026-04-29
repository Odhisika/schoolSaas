from django import forms

from apps.tenants.models import Tenant


class SchoolSettingsForm(forms.ModelForm):
    class Meta:
        model = Tenant
        fields = [
            'logo',
            'motto',
            'mission_statement',
            'vision_statement',
            'primary_color',
            'secondary_color',
            'class_score_enabled',
            'class_score_weight',
            'exam_score_enabled',
            'exam_score_weight',
            'assignment_score_enabled',
            'assignment_score_weight',
            'quiz_score_enabled',
            'quiz_score_weight',
            'project_score_enabled',
            'project_score_weight',
            'other_score_enabled',
            'other_score_weight',
            'pass_mark',
            'grade_a1_min',
            'grade_b2_min',
            'grade_b3_min',
            'grade_c4_min',
            'grade_c5_min',
            'grade_c6_min',
            'grade_d7_min',
            'grade_e8_min',
        ]
        widgets = {
            'motto': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'mission_statement': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 4}),
            'vision_statement': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 4}),
            'primary_color': forms.TextInput(attrs={'class': 'w-full h-11 px-2 py-1 border rounded-lg', 'type': 'color'}),
            'secondary_color': forms.TextInput(attrs={'class': 'w-full h-11 px-2 py-1 border rounded-lg', 'type': 'color'}),
            'logo': forms.FileInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'class_score_weight': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'exam_score_weight': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'assignment_score_weight': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'quiz_score_weight': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'project_score_weight': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'other_score_weight': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'pass_mark': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_a1_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_b2_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_b3_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_c4_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_c5_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_c6_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_d7_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
            'grade_e8_min': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0, 'max': 100}),
        }

    COMPONENT_FIELDS = [
        ('class_score_enabled', 'class_score_weight', 'Class Score'),
        ('exam_score_enabled', 'exam_score_weight', 'Exam Score'),
        ('assignment_score_enabled', 'assignment_score_weight', 'Assignments'),
        ('quiz_score_enabled', 'quiz_score_weight', 'Quizzes'),
        ('project_score_enabled', 'project_score_weight', 'Projects'),
        ('other_score_enabled', 'other_score_weight', 'Other'),
    ]

    def clean(self):
        cleaned_data = super().clean()

        enabled_total = 0
        enabled_count = 0
        for enabled_field, weight_field, label in self.COMPONENT_FIELDS:
            enabled = cleaned_data.get(enabled_field)
            weight = cleaned_data.get(weight_field) or 0
            if enabled:
                enabled_count += 1
                enabled_total += weight
                if weight <= 0:
                    self.add_error(weight_field, f'{label} weight must be greater than zero when enabled.')

        if enabled_count == 0:
            raise forms.ValidationError('Enable at least one grading component.')

        if enabled_total != 100:
            raise forms.ValidationError('Enabled grading component weights must add up to 100%.')

        thresholds = [
            ('grade_a1_min', 'A1'),
            ('grade_b2_min', 'B2'),
            ('grade_b3_min', 'B3'),
            ('grade_c4_min', 'C4'),
            ('grade_c5_min', 'C5'),
            ('grade_c6_min', 'C6'),
            ('grade_d7_min', 'D7'),
            ('grade_e8_min', 'E8'),
        ]
        previous_value = None
        for field_name, label in thresholds:
            value = cleaned_data.get(field_name)
            if value is None:
                continue
            if previous_value is not None and value >= previous_value:
                self.add_error(field_name, f'{label} must be lower than the grade above it.')
            previous_value = value

        pass_mark = cleaned_data.get('pass_mark')
        e8_min = cleaned_data.get('grade_e8_min')
        c6_min = cleaned_data.get('grade_c6_min')
        if pass_mark is not None and e8_min is not None and pass_mark < e8_min:
            self.add_error('pass_mark', 'Pass mark cannot be lower than the minimum score for E8.')
        if pass_mark is not None and c6_min is not None and pass_mark > c6_min:
            self.add_error('pass_mark', 'Pass mark should not be higher than the minimum score for C6.')

        return cleaned_data
