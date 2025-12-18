from django.db import models
from django.contrib.auth.models import Group, Permission, AbstractBaseUser, PermissionsMixin, BaseUserManager
import logging
from backend.idGenrator import GenerateIds


logging = logging.getLogger(__name__)


class CustomUserManager(BaseUserManager):
    """
        custom user manager to handle use and superuser creation
    """
    def __create_user(self, email, password, **extra_fields):
        """
            create and save a user with the given email and password
            return : user object
        """
        if not email:
            logging.error("user creation failed: email must be set")
            raise ValueError('then email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        logging.info("user with email %s created successfully",email)
        return user
    def create_superuser(self, email = None, password= None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.__create_user(email=email, password=password, **extra_fields)
    def create_user(self, email= None, password= None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_superuser', False)
        return self.__create_user(email=email, password=password, **extra_fields)
    
class User(AbstractBaseUser, PermissionsMixin):
    employee_id = models.CharField(max_length=120, unique = True, null= False, blank= False, editable = False)
    first_name = models.CharField(max_length = 120, null = False, blank = False)
    last_name = models.CharField(max_length = 120, null = False, blank = False)
    email= models.EmailField(max_length= 225, unique= True, null = False, blank= False)
    phone_number = models.CharField(max_length=15, unique=False, null=False, blank=False)
    is_superuser = models.BooleanField(default= False)
    is_staff = models.BooleanField(default= True)
    is_active = models.BooleanField(default= True)
    date_joined = models.DateTimeField(auto_now_add= True)
    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    def save(self, *args, **kwargs):
        """Generate employee id automatically"""
        if not self.employee_id:
            idObject = GenerateIds()
            existing_ids = set(User.objects.values_list("employee_id", flat=True))
            employeeId = idObject.employeeId()
            while employeeId in existing_ids:
                employeeId = idObject.employeeId()
            self.employee_id = employeeId

        super().save(*args, **kwargs)
    

    def __str__(self):
        return str(self.employee_id)
    

# Create your views here.

