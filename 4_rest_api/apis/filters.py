from django_filters import FilterSet, filters
from .models import School, Classroom, Teacher, Student


class SchoolFilter(FilterSet):
    class Meta:
        model = School
        fields = {
            'name': ['exact', 'icontains'],
        }

class ClassroomFilter(FilterSet):
    class Meta:
        model = Classroom
        fields = {
            'school': ['exact'],
        }

class TeacherFilter(FilterSet):
    # A teacher can be in multiple classrooms within the same school.
    # Filtering via the M2M JOIN produces duplicate rows without distinct().
    school = filters.NumberFilter(method='filter_school')

    class Meta:
        model = Teacher
        fields = {
            'classroom': ['exact'],
            'first_name': ['exact', 'icontains'],
            'last_name': ['exact', 'icontains'],
            'gender': ['exact'],
        }

    def filter_school(self, queryset, name, value):
        return queryset.filter(classroom__school=value).distinct()

class StudentFilter(FilterSet):
    school = filters.NumberFilter(field_name='classroom__school')
    class Meta:
        model = Student
        fields = {
            'classroom': ['exact'],
            'first_name': ['exact', 'icontains'],
            'last_name': ['exact', 'icontains'],
            'gender': ['exact'],
        }