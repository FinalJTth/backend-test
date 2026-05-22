# Django REST Framework Walkthrough

This guide explains Django from the ground up, then connects each concept to the school API project in this folder.

The project implements a REST API for:

- Schools
- Classrooms
- Teachers
- Students

It uses Django, Django REST Framework, and django-filter.

## 1. What Django Is

Django is a Python web framework. A web framework gives you the common pieces needed to build a web app or API: routing, request handling, database access, validation, authentication, configuration, and often testing tools.

Django is often called a "batteries included" framework because many features are built in. You do not need to assemble the whole stack yourself.

If you have used Flask before, the difference is mostly philosophy:

| Concept | Flask | Django |
| --- | --- | --- |
| Main style | Minimal and flexible | Full framework with conventions |
| Database ORM | Usually SQLAlchemy | Built-in Django ORM |
| Routing | Often decorators like `@app.route()` | URL config files such as `urls.py` |
| Validation / JSON schema | Usually Marshmallow, Pydantic, or manual code | DRF serializers |
| Admin UI | Not included by default | Built-in `/admin/` site |
| Auth | Usually extension-based | Built-in users, sessions, permissions |
| Project structure | You design it | Django encourages projects and apps |

A comparison from other ecosystems:

- Django is closer to Ruby on Rails, Laravel, NestJS, or Spring Boot than it is to Flask or Express.
- Django REST Framework is similar in purpose to NestJS controllers plus DTOs, Rails API controllers plus serializers, or Spring Boot controllers plus request/response DTOs.

### Django vs NestJS

NestJS is a better comparison than Flask if you want to understand Django's structure, because both frameworks are opinionated and encourage a consistent project shape.

| Concept | NestJS | Django / DRF |
| --- | --- | --- |
| Application entry/config | `AppModule`, `main.ts`, config modules | `settings.py`, root `urls.py`, `manage.py` |
| Feature grouping | Modules, e.g. `SchoolModule` | Django apps, e.g. `apis` |
| Request handlers | Controllers | Views / ViewSets |
| Business/data layer | Services and providers | Often model managers, services, or direct ORM use in views |
| Request/response shape | DTOs and class-transformer/class-validator | Serializers |
| Database mapping | Usually TypeORM, Prisma, or Sequelize entities | Django models and Django ORM |
| Route registration | Controller decorators like `@Controller()` and `@Get()` | `urls.py` plus DRF routers |
| Dependency injection | Core design pattern | Less central; Django uses imports, settings, middleware, and app registry |
| Middleware/guards/pipes | Middleware, guards, pipes, interceptors | Middleware, permissions, authentication classes, filters, serializers |
| Admin UI | Not built in by default | Built-in Django admin |

The biggest difference is that NestJS separates controllers, services, DTOs, and entities very explicitly. Django can do that too, but small Django apps often put more behavior directly in models, serializers, filters, and ViewSets.

In NestJS, you might write:

```typescript
@Controller('schools')
export class SchoolsController {
  constructor(private readonly schoolsService: SchoolsService) {}

  @Get()
  findAll() {
    return this.schoolsService.findAll();
  }
}
```

In DRF, the equivalent CRUD behavior can often be described with:

```python
class SchoolViewSet(ModelViewSet):
    queryset = School.objects.all()
    filterset_class = SchoolFilter

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SchoolDetailSerializer
        return SchoolSerializer
```

DRF's `ModelViewSet` is doing a lot of standard controller work for you. It already knows how to list, create, retrieve, update, patch, and delete model records.

### Django vs Spring Boot

Spring Boot is another useful comparison because it is also mature, structured, and commonly used for backend APIs.

| Concept | Spring Boot | Django / DRF |
| --- | --- | --- |
| Entity | JPA entity | Django model |
| Repository | Spring Data repository | Django model manager / queryset |
| Controller | `@RestController` | DRF ViewSet |
| DTO | DTO class / record | Serializer |
| Validation | Bean Validation annotations | Serializer validation |
| Routing | Controller method annotations | `urls.py` and router registration |
| Security | Spring Security | Django auth + DRF permissions |
| Migration | Flyway / Liquibase | Django migrations |

Spring Boot often encourages a layered architecture: controller -> service -> repository. Django does not force that structure. For small CRUD APIs, Django's ORM plus serializers plus ViewSets can be enough. For larger apps, adding a service layer in Django is common and perfectly valid.

### Django vs Rails / Laravel

Ruby on Rails and Laravel are also close relatives philosophically. They all value convention, built-in tools, migrations, ORM models, and fast CRUD development.

| Concept | Rails | Laravel | Django / DRF |
| --- | --- | --- | --- |
| Model | ActiveRecord model | Eloquent model | Django model |
| Migration | Rails migration | Laravel migration | Django migration |
| Controller | Controller | Controller | View / ViewSet |
| Serializer/resource | Serializer / Jbuilder | API Resource | DRF serializer |
| Routes | `routes.rb` | `routes/api.php` | `urls.py` / router |
| Admin | Usually gem-based | Usually package-based | Built in |

## 2. Project vs App

Django separates a codebase into a project and one or more apps.

In this repo:

```text
4_rest_api/
  manage.py
  exam_app/
    settings.py
    urls.py
  apis/
    models.py
    serializers.py
    filters.py
    urls.py
    views/
      v1/
        school.py
        classroom.py
        teacher.py
        student.py
```

`exam_app/` is the Django project. It contains global configuration.

`apis/` is a Django app. It contains the actual school API implementation.

Compared to Flask, `exam_app/` is like the main application setup, while `apis/` is like a Flask Blueprint package.

Compared to NestJS, `exam_app/` is similar to the root application setup, while `apis/` is closer to a feature module. The files inside `apis/` roughly map like this:

| Django file | NestJS-ish equivalent | Purpose |
| --- | --- | --- |
| `models.py` | Entity / Prisma model | Defines database shape |
| `serializers.py` | DTOs plus validation/transform logic | Defines request and response data shape |
| `filters.py` | Query DTO or filtering logic in service | Defines supported query params |
| `views/v1/*.py` | Controller methods, partly service logic | Handles API actions |
| `urls.py` | Controller route decorators / module route setup | Connects URLs to handlers |

Compared to Rails, `exam_app/` is closer to config/application setup, while `apis/` is closer to a domain module containing models, controllers, serializers, and routes.

## 3. `manage.py`

`manage.py` is Django's command-line entry point. You use it for common development tasks:

```bash
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py check
```

The closest Flask comparison is running `flask run`, `flask db migrate`, or custom CLI commands.

## 4. Settings

Global configuration lives in `exam_app/settings.py`.

Important parts in this project:

```python
INSTALLED_APPS = [
    ...
    'rest_framework',
    'django_filters',
    'apis.apps.ApisConfig'
]
```

This tells Django which features/apps are active.

`REST_FRAMEWORK` configures Django REST Framework:

```python
REST_FRAMEWORK = {
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.BrowsableAPIRenderer',
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.BasicAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend'
    ],
}
```

This means:

- Requests are parsed as JSON.
- Responses can be rendered as JSON or through DRF's browsable API UI.
- Authentication uses Basic Auth and session auth.
- API access requires an authenticated user.
- Filters use django-filter by default.

In Flask, these would usually be separate extensions or manual configuration.

## 5. Models: Database Tables

Models live in `apis/models.py`.

In Django, a model class maps to a database table. Fields on the class map to database columns.

### School

```python
class School(models.Model):
    name = models.CharField(max_length=255)
    short_name = models.CharField(max_length=255)
    address = models.TextField()
```

This creates a `School` table with `name`, `short_name`, and `address`.

Django automatically adds an `id` primary key unless you define one yourself.

Flask + SQLAlchemy comparison:

```python
class School(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255))
    short_name = db.Column(db.String(255))
    address = db.Column(db.Text)
```

### Classroom

```python
class Classroom(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    grade = models.IntegerField()
    room = models.IntegerField()
```

`ForeignKey` means many classrooms can belong to one school.

`on_delete=models.CASCADE` means: if a school is deleted, its classrooms are also deleted.

Relationship:

```text
School 1 ---- many Classroom
```

### Teacher

```python
class Teacher(models.Model):
    classroom = models.ManyToManyField(Classroom)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    gender = models.CharField(max_length=255)
```

`ManyToManyField` matches the exam requirement: a teacher can be in many classrooms, and a classroom can have many teachers.

Django creates an extra join table behind the scenes.

Relationship:

```text
Teacher many ---- many Classroom
```

### Student

```python
class Student(models.Model):
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    gender = models.CharField(max_length=255)
```

Each student belongs to one classroom. A classroom can have many students.

Relationship:

```text
Classroom 1 ---- many Student
```

## 6. Reverse Relationships

Django automatically creates reverse relationships.

Because `Classroom` has:

```python
school = models.ForeignKey(School, on_delete=models.CASCADE)
```

You can access a school's classrooms with:

```python
school.classroom_set.all()
```

Because `Student` has:

```python
classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
```

You can access a classroom's students with:

```python
classroom.student_set.all()
```

Because `Teacher` has:

```python
classroom = models.ManyToManyField(Classroom)
```

You can access a classroom's teachers with:

```python
classroom.teacher_set.all()
```

This is why the serializers use `source='teacher_set'` and `source='student_set'`.

## 7. Migrations

Models are Python code. The database needs actual tables. Migrations are how Django turns model changes into database schema changes.

The normal flow:

```bash
python manage.py makemigrations
python manage.py migrate
```

`makemigrations` creates migration files. `migrate` applies them to the database.

Equivalent ideas:

- Flask + SQLAlchemy: Alembic / Flask-Migrate
- Rails: ActiveRecord migrations
- Laravel: migration files
- Prisma: `prisma migrate`

In this project, `apis/migrations/0001_initial.py` was generated from the models.

## 8. Django REST Framework

Django alone can serve HTML pages and basic responses. Django REST Framework, usually called DRF, adds tools for building APIs.

The main DRF pieces we use are:

- Serializers
- ViewSets
- Routers
- Permissions
- Browsable API

## 9. Serializers: Python Objects to JSON

Serializers live in `apis/serializers.py`.

A serializer converts model objects into JSON and validates incoming JSON before saving it.

This is similar to:

- Marshmallow schemas in Flask
- Pydantic models in FastAPI
- DTOs in NestJS or Spring Boot
- ActiveModelSerializers in Rails

### Basic serializer

```python
class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ['id', 'name', 'short_name', 'address']
```

`ModelSerializer` can infer validation rules from the model.

For example, because `name` is a `CharField(max_length=255)`, DRF knows it should be a string with max length 255.

### Why we have list and detail serializers

The exam wants different output for list vs detail endpoints.

For example:

- School list: show basic school fields.
- School detail: show basic fields plus counts.

So we use two serializers:

```python
SchoolSerializer
SchoolDetailSerializer
```

This keeps list responses small and makes detail responses richer.

## 10. Computed Fields

School detail needs:

- classroom count
- teacher count
- student count

Those values are not database columns. They are computed from relationships.

DRF provides `SerializerMethodField`:

```python
class SchoolDetailSerializer(serializers.ModelSerializer):
    classroom_count = serializers.SerializerMethodField()
    teacher_count = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()
```

Each field calls a method:

```python
def get_classroom_count(self, obj):
    return obj.classroom_set.count()
```

`obj` is the current `School` instance being serialized.

Teacher count goes through classrooms:

```python
def get_teacher_count(self, obj):
    return Teacher.objects.filter(classroom__school=obj).distinct().count()
```

The `classroom__school` syntax means "follow the classroom relationship, then filter by classroom.school".

`distinct()` is important because a teacher may teach multiple classrooms in the same school. Without `distinct()`, that teacher could be counted multiple times.

Student count uses the reverse relationship:

```python
def get_student_count(self, obj):
    return Student.objects.filter(classroom__school=obj).count()
```

Because `Student` points to `Classroom`, not directly to `School`, we count students by following the relationship path `student -> classroom -> school`.

## 11. Nested Serializers

Classroom detail needs lists of teachers and students.

```python
class ClassroomDetailSerializer(serializers.ModelSerializer):
    teachers = TeacherSerializer(source='teacher_set', many=True)
    students = StudentSerializer(source='student_set', many=True)
```

`many=True` means the value is a list, not a single object.

`source='teacher_set'` tells DRF which model attribute to read from.

This is like returning nested DTOs in Spring Boot or nested response schemas in FastAPI.

## 12. Filters

Filters live in `apis/filters.py`.

`django-filter` lets query parameters become database filters.

Example:

```http
GET /api/v1/schools/?name__icontains=central
```

This maps to a case-insensitive substring search on the `School.name` field.

The school filter:

```python
class SchoolFilter(FilterSet):
    class Meta:
        model = School
        fields = {
            'name': ['exact', 'icontains'],
        }
```

This allows:

```text
?name=Central School
?name__icontains=central
```

Teacher and Student can be filtered by school, but neither model has a direct `school` field. Their school comes from their classroom.

So we define:

```python
school = filters.NumberFilter(field_name='classroom__school')
```

That means:

```http
GET /api/v1/students/?school=1
```

becomes:

```python
Student.objects.filter(classroom__school=1)
```

The double underscore syntax is Django ORM traversal.

## 13. ViewSets

ViewSets live in `apis/views/v1/`.

A DRF `ModelViewSet` gives you the normal CRUD actions automatically:

| Action | HTTP | Example URL |
| --- | --- | --- |
| list | GET | `/api/v1/schools/` |
| create | POST | `/api/v1/schools/` |
| retrieve | GET | `/api/v1/schools/1/` |
| update | PUT | `/api/v1/schools/1/` |
| partial_update | PATCH | `/api/v1/schools/1/` |
| destroy | DELETE | `/api/v1/schools/1/` |

This is different from Flask, where you might write a route for each endpoint manually.

Flask style:

```python
@app.route('/schools', methods=['GET'])
def list_schools():
    ...

@app.route('/schools/<int:id>', methods=['GET'])
def get_school(id):
    ...
```

DRF style:

```python
class SchoolViewSet(ModelViewSet):
    queryset = School.objects.all()
    filterset_class = SchoolFilter
```

The ViewSet handles the standard actions for you.

## 14. Choosing Different Serializers Per Action

The project uses `get_serializer_class()`:

```python
def get_serializer_class(self):
    if self.action == 'retrieve':
        return SchoolDetailSerializer
    return SchoolSerializer
```

`self.action` is set by DRF. For example:

- `list` for `GET /schools/`
- `retrieve` for `GET /schools/1/`
- `create` for `POST /schools/`
- `update` for `PUT /schools/1/`
- `destroy` for `DELETE /schools/1/`

We only use detail serializers for `retrieve`, because only detail endpoints need extra nested or computed data.

## 15. Routers and URLs

There are two URL layers.

### Project URL config

`exam_app/urls.py`:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apis.urls'))
]
```

This means:

- `/admin/` goes to Django admin.
- `/api/` goes to `apis/urls.py`.

### App URL config

`apis/urls.py`:

```python
router = DefaultRouter()
router.register('schools', SchoolViewSet)
router.register('classrooms', ClassroomViewSet)
router.register('teachers', TeacherViewSet)
router.register('students', StudentViewSet)

urlpatterns = [
    path('v1/', include(api_v1_urls))
]
```

The final URLs become:

```text
/api/v1/schools/
/api/v1/classrooms/
/api/v1/teachers/
/api/v1/students/
```

The router creates detail URLs too:

```text
/api/v1/schools/1/
/api/v1/classrooms/1/
/api/v1/teachers/1/
/api/v1/students/1/
```

Compared to Express or Flask, the router is doing a lot of repetitive route registration for you.

## 16. Request Flow

Example request:

```http
GET /api/v1/schools/1/
```

Flow:

```text
Browser / API client
  -> exam_app/urls.py sees /api/
  -> apis/urls.py sees /v1/schools/1/
  -> DRF router maps it to SchoolViewSet.retrieve
  -> SchoolViewSet chooses SchoolDetailSerializer
  -> Serializer builds JSON response
  -> DRF returns HTTP response
```

For a filtered list:

```http
GET /api/v1/students/?school=1&gender=male
```

Flow:

```text
Request
  -> StudentViewSet.list
  -> StudentFilter applies school and gender filters
  -> StudentSerializer converts results to JSON
  -> Response
```

## 17. Authentication

The current settings require authentication:

```python
'DEFAULT_PERMISSION_CLASSES': [
    'rest_framework.permissions.IsAuthenticated',
]
```

That means anonymous users cannot call the API.

For local testing, create a user:

```bash
python manage.py createsuperuser
```

Then run:

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/api/v1/
```

You can log in through the browsable API or use Basic Auth from an API client.

## 18. Admin

Django has a built-in admin site at:

```text
http://127.0.0.1:8000/admin/
```

The admin is useful for quickly creating and editing test data.

To make models appear in the admin, register them in `apis/admin.py`:

```python
from django.contrib import admin
from .models import School, Classroom, Teacher, Student

admin.site.register(School)
admin.site.register(Classroom)
admin.site.register(Teacher)
admin.site.register(Student)
```

This is one of Django's biggest advantages over Flask: you get a working CRUD admin interface almost for free.

## 19. How This Project Meets The Exam

### School API

Supported through `SchoolViewSet`.

Endpoints:

```text
GET    /api/v1/schools/
POST   /api/v1/schools/
GET    /api/v1/schools/{id}/
PUT    /api/v1/schools/{id}/
PATCH  /api/v1/schools/{id}/
DELETE /api/v1/schools/{id}/
```

Filtering:

```text
?name=...
?name__icontains=...
```

Detail includes classroom, teacher, and student counts.

### Classroom API

Supported through `ClassroomViewSet`.

Filtering:

```text
?school=1
```

Detail includes teachers and students.

### Teacher API

Supported through `TeacherViewSet`.

Filtering:

```text
?school=1
?classroom=1
?first_name=...
?first_name__icontains=...
?last_name=...
?last_name__icontains=...
?gender=...
```

Detail includes classrooms.

### Student API

Supported through `StudentViewSet`.

Filtering:

```text
?school=1
?classroom=1
?first_name=...
?first_name__icontains=...
?last_name=...
?last_name__icontains=...
?gender=...
```

Detail includes classroom.

## 20. Useful Commands

Run checks:

```bash
python manage.py check
```

Create migrations:

```bash
python manage.py makemigrations
```

Apply migrations:

```bash
python manage.py migrate
```

Create admin user:

```bash
python manage.py createsuperuser
```

Run dev server:

```bash
python manage.py runserver
```

## 21. Mental Model Summary

Think of the project like this:

```text
models.py
  Defines database shape and relationships.

serializers.py
  Defines how database objects become JSON and how JSON becomes validated data.

filters.py
  Defines which query parameters can filter list endpoints.

views/v1/*.py
  Defines API behavior by connecting models, serializers, and filters.

apis/urls.py
  Registers ViewSets with DRF's router.

exam_app/urls.py
  Mounts the whole API under /api/.

settings.py
  Turns on apps, authentication, filters, database, and DRF behavior.
```

If Flask is "write each route and choose each library yourself", Django + DRF is "describe your data model, serializer, filter, and ViewSet, then let the framework wire up the common API behavior."

