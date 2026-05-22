from rest_framework import serializers
from .models import School, Classroom, Teacher, Student


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ['id', 'name', 'short_name', 'address']


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = ['id', 'school', 'grade', 'room']


class TeacherSerializer(serializers.ModelSerializer):
    classrooms = serializers.PrimaryKeyRelatedField(
        many=True,
        source='classroom',
        queryset=Classroom.objects.all(),
    )

    class Meta:
        model = Teacher
        fields = ['id', 'classrooms', 'first_name', 'last_name', 'gender']


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'classroom', 'first_name', 'last_name', 'gender']


class SchoolDetailSerializer(serializers.ModelSerializer):
    classroom_count = serializers.SerializerMethodField()
    teacher_count = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = School
        fields = ['id', 'name', 'short_name', 'address',
                  'classroom_count', 'teacher_count', 'student_count']

    def get_classroom_count(self, obj):
        return obj.classroom_set.count()

    def get_teacher_count(self, obj):
        return Teacher.objects.filter(classroom__school=obj).distinct().count()

    def get_student_count(self, obj):
        return Student.objects.filter(classroom__school=obj).count()


class ClassroomDetailSerializer(serializers.ModelSerializer):
    teachers = TeacherSerializer(source='teacher_set', many=True)
    students = StudentSerializer(source='student_set', many=True)

    class Meta:
        model = Classroom
        fields = ['id', 'school', 'grade', 'room', 'teachers', 'students']


class TeacherDetailSerializer(serializers.ModelSerializer):
    classrooms = ClassroomSerializer(source='classroom', many=True)

    class Meta:
        model = Teacher
        fields = ['id', 'first_name', 'last_name', 'gender', 'classrooms']


class StudentDetailSerializer(serializers.ModelSerializer):
    classroom = ClassroomSerializer()

    class Meta:
        model = Student
        fields = ['id', 'first_name', 'last_name', 'gender', 'classroom']