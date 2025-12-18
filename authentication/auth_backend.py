from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.authentication import JWTAuthentication
import logging



class UserAuthentication(ModelBackend):
    """
        this authenication class is to authenicate users using different user credentials according to the user type.
        ie email and password for superuser and employee_id and password for employee

        therefor it replaces the django defualt authentication backend logic which only supports 
        authentication using the defualt username and password fields:
        therefore:
        1. email authentication
        2. employee_id authentication
        3. session recovery  for both email and employee_id authenticated users
    """
    def authenticate(self, request, username =None,  password = None, **kwargs):
        """
            override the defualt authenication methode so that we add custome authenication logic to support authentifiaction based on user type
        """
        logging.info("user Authenication: attemptong to authenticate user %s", username)
        user_object =  get_user_model() #this returns  user model ie either custom user model (as configured in the settings) or default django user model
        try:
            """
                temptting to authenicate superuser: for superuser they authenticate using username= email and the password
                return: on successful authenication, user object is returned
            """
            user = user_object.objects.get(email= username)
            if user.is_superuser and user.check_password(password):
                logging.info("superuser %s is authenticated successfully",username)
                return user
            logging.info("superuser %s failed to authenticate",username)
        except user_object.DoesNotExist:
            logging.warning("no superuser found with email %s or wrong password", username)
            return None
        try:
            """
                temptting to authenticate employee: for employee, username = employee_id and the password
                return: on successful authentication, employee object is returned
            """
            user = user_object.objects.get(employee_id = username)
            if not user.is_superuser and user.check_password(password) and user.is_active:
                logging.info("%s is authenticated successfully",username)
                return user
            logging.info("check the employee_id %s or wrong password",username)
        except user_object.DoesNotExist:
            logging.warning("no employee found with employee id %s or wrong password", username)
            return None
        
    def get_user(self, user_id):
        """ 
            why override this methode?: django use get_user() to load a user from the session and to restore authenticated user 
            ie it uses the stored user_id in the session to retrieve the user object therefore we need to overide this to support our custome logic. ie
            override the defult get_user methode to retrieve user by using defualt django id or custome id (ie employee_id for employee)
            return :user object if found else return none  
        """
        logging.info("user authentication: attempting to retrieve user with id %s", user_id)
        user_object = get_user_model()
        try:
            """getting user by using defualt django id """
            user = user_object.objects.get(pk=int(user_id))
            logging.info("user with pk %s retrieved successfully", user_id)
            if user.is_active:
                return user
        except user_object.DoesNotExist:
            logging.warning("no user found with pk %s", user_id)
            return None
        try:
            """ getting user by using custome id ie employee_id"""
            employee = user_object.objects.get(employee_id = user_id)
            logging.info("user with employee_id %s retrieved successfully", user_id)
            if employee.is_active:
                return employee
            logging.warning("user with employee_id %s is not active", user_id)
            return None
        except user_object.DoesNotExist:
            logging.warning("no user found with employee_id %s", user_id)
            return None
        


class CustomJWTAuthenication(JWTAuthentication):
    """
        cutome  JWT authentication class to handle JWT token based authentication for different user types 
    """

    def get_user(self, validated_token):
        """
            override the defualt get_user methode to retrieve user based on the user id stored in the token
        """
        usermodel = get_user_model()
        user_id = validated_token['user_id']
        logging.info(" JWT Authentication: attempting to retrieve user id from the token %s ", user_id)
        try:
            """ authenticate user by using defualt django id"""
            user = usermodel.objects.get(pk = user_id)
            if user.is_active:
                logging.info("user with id %s retrieved successfully from the token",user_id)
                return user

            logging.warning("user with id %s is either inactive ",user_id)
        except usermodel.DoesNotExist:
            logging.warning("no user found with id %s ",user_id)
            return None
        try:
            """ authenticate user by using custome id based on the user  model"""
            employee = usermodel.objects.get(employee_id = user_id)  # 
            if employee.is_active:
                logging.info("employee with employee_is %s retrieved successfully from the token ",user_id)
                return employee
            logging.warning("employee with employee_id %s is inactive",user_id)
            return None
        except usermodel.DoesNotExist:
            logging.warning("no employee found with employee_id %s ",user_id) 

    

logging = logging.getLogger(__name__) # it configures logging for this module ie acceing the logger instance


        