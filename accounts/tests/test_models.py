# accounts/tests/test_models.py
from django.test import TestCase
from django.core.management import call_command
from accounts.models import User, ServiceCategory, VerificationCode
from django.utils import timezone
from datetime import timedelta
from phonenumber_field.phonenumber import PhoneNumber

class UserModelTest(TestCase):
    def test_create_user(self):
        """Test creating a regular user"""
        phone = PhoneNumber.from_string("+989123456789")
        user = User.objects.create_user(
            phone=phone,
            first_name="John",
            last_name="Doe",
            province="Tehran",
            city="Tehran",
            user_type=User.UserType.INDIVIDUAL
        )
        
        self.assertEqual(user.phone, phone)
        self.assertEqual(user.first_name, "John")
        self.assertEqual(user.last_name, "Doe")
        self.assertEqual(user.province, "Tehran")
        self.assertEqual(user.city, "Tehran")
        self.assertEqual(user.user_type, User.UserType.INDIVIDUAL)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_superuser(self):
        """Test creating a superuser"""
        phone = PhoneNumber.from_string("+989123456780")
        admin_user = User.objects.create_superuser(
            phone=phone,
            first_name="Admin",
            last_name="User",
            province="Tehran",
            city="Tehran"
        )
        
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)
        self.assertTrue(admin_user.is_active)

    def test_user_str_representation(self):
        """Test user string representation"""
        phone = PhoneNumber.from_string("+989123456789")
        user = User.objects.create_user(
            phone=phone,
            first_name="John",
            last_name="Doe",
            province="Tehran",
            city="Tehran"
        )
        
        self.assertEqual(str(user), "John Doe (+989123456789)")

class ServiceCategoryModelTest(TestCase):
    def test_create_category(self):
        """Test creating a service category"""
        category = ServiceCategory.objects.create(name="Test Category")
        self.assertEqual(str(category), "Test Category")
        self.assertEqual(category.name, "Test Category")

class VerificationCodeModelTest(TestCase):
    def test_verification_code_validity(self):
        """Test verification code validity check"""
        phone = PhoneNumber.from_string("+989123456789")
        verification_code = VerificationCode.objects.create(
            phone=phone,
            code="123456",
            expires_at=timezone.now() + timedelta(minutes=5)
        )
        
        # Initially should be valid
        self.assertTrue(verification_code.is_valid())
        
        # Mark as used - should be invalid
        verification_code.used = True
        verification_code.save()
        self.assertFalse(verification_code.is_valid())
