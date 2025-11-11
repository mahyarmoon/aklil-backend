# accounts/tests/test_commands.py
from django.test import TestCase
from django.core.management import call_command
from accounts.models import ServiceCategory

class SeedServiceCategoriesTest(TestCase):
    def test_seed_command(self):
        """Test the seed_service_categories management command"""
        # Initially no categories
        self.assertEqual(ServiceCategory.objects.count(), 0)
        
        # Run the seed command
        call_command('seed_service_categories')
        
        # Should have created all categories
        self.assertEqual(ServiceCategory.objects.count(), 9)
        
        # Check if specific categories exist
        self.assertTrue(ServiceCategory.objects.filter(name='سالن ها و آرایشگاه').exists())
        self.assertTrue(ServiceCategory.objects.filter(name='لیزر پوست و مو').exists())
        
        # Run command again - should be idempotent
        call_command('seed_service_categories')
        self.assertEqual(ServiceCategory.objects.count(), 9)
