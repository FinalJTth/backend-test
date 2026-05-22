from django.db import models


GENDER_CHOICES = [
    ('male', 'Male'),
    ('female', 'Female'),
]


class School(models.Model):
    name = models.CharField(max_length=255)
    short_name = models.CharField(max_length=20)
    address = models.TextField()

    def __str__(self):
        return self.name


class Classroom(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    grade = models.IntegerField()
    room = models.IntegerField()

    def __str__(self):
        return f"{self.grade}/{self.room}"


class Teacher(models.Model):
    classroom = models.ManyToManyField(Classroom)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Student(models.Model):
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"