from django.db import models
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

# -------------------
# User Tablosu
# -------------------
class UserManager(BaseUserManager):
    def create_user(self, email, password, full_name, **extra_fields):
        if not email:
            raise ValueError('E-posta alanı zorunludur')
        email = self.normalize_email(email)
        user = self.model(email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, full_name, **extra_fields):
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('status', 'active')
        extra_fields.setdefault('isVerified', True)
        return self.create_user(email, password, full_name, **extra_fields)

class User(AbstractBaseUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('normal', 'Normal User'),
        ('admin', 'Admin'),
    )
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('banned', 'Banned'),
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    university = models.CharField(max_length=150, blank=True, null=True)
    campus = models.CharField(max_length=150, blank=True, null=True)
    department = models.CharField(max_length=150, blank=True, null=True)
    classYear = models.CharField(max_length=20, blank=True, null=True)
    isVerified = models.BooleanField(default=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    createdAt = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.email

# -------------------
# Club Tablosu
# -------------------
class Club(models.Model):
    name = models.CharField(max_length=150)
    university = models.CharField(max_length=150)
    campus = models.CharField(max_length=150, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    contactEmail = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    leader = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='led_clubs')
    isVerified = models.BooleanField(default=False)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


# -------------------
# Event Tablosu
# -------------------
class Event(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('completed', 'Completed'),
    )

    event_name = models.CharField(max_length=200)
    event_desc = models.TextField(blank=True, null=True)

    # Generic Foreign Key ile organizer hem User hem Club olabilir
    organizer_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    organizer_id = models.PositiveIntegerField()
    organizer = GenericForeignKey('organizer_type', 'organizer_id')

    event_adress = models.CharField(max_length=255)
    eventDate = models.DateTimeField()
    view = models.IntegerField(default=0)
    like = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.event_name


# -------------------
# JoinRequest Tablosu
# -------------------
class JoinRequest(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='join_requests')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='join_requests')
    note = models.TextField(blank=True, null=True)
    createdAt = models.DateTimeField(default=timezone.now)
    actedAt = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.email} - {self.event.event_name}"


# -------------------
# Notification Token (Expo Push için)
# -------------------
class NotificationToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=255)
    createdAt = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.email} - Token"
