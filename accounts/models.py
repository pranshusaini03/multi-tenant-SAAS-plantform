from django.db import models
from django.core.exceptions import ValidationError
  
from companies.models import Companies
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager,PermissionsMixin



class Permission(models.Model):

    code = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255)

    def __str__(self):
        return self.code


class Role(models.Model):

    name = models.CharField(max_length=50)

    company = models.ForeignKey(
        Companies,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    permissions = models.ManyToManyField(    
        Permission,
        related_name="roles"
    )

    class Meta:
        unique_together = ('name', 'company')
    
    def __str__(self):
        return self.name
    
class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        company = extra_fields.get("company")

        # Assign default role automatically
        if company and not extra_fields.get("role"):
            default_role = Role.objects.filter(
                name="User",
                company=company
            ).first()
            if not default_role:
                raise ValueError("Default role not configured for this company")
            extra_fields["role"] = default_role

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        role = Role.objects.get(name="SuperAdmin", company=None)
        extra_fields.setdefault("role", role)
        return self.create_user(email, password, **extra_fields)

    
class User(AbstractBaseUser, PermissionsMixin):  

    email = models.EmailField(unique=True)

    company = models.ForeignKey(
        Companies,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = "email"

    objects = UserManager()

    def clean(self):
        if self.role and  self.role.company != self.company:
            raise ValidationError("Role must belong to user's company")
        
    def __str__(self):
        return self.email


# Create your models here.
