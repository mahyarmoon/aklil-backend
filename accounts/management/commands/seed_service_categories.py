# accounts/management/commands/seed_service_categories.py
from django.core.management.base import BaseCommand
from accounts.models import ServiceCategory

class Command(BaseCommand):
    help = 'Seed the ServiceCategory model with initial data'

    def handle(self, *args, **options):
        categories = [
            'سالن ها و آرایشگاه',
            'لیزر پوست و مو',
            'تتو',
            'کلینیک تخصصی پوست',
            'ماساژ درمانی',
            'فروشگاه محصولات لوازم آرایشی',
            'کلینیک جراحی زیبایی کاشت مو',
            'آموزشگاه ها',
            'استخدام درمانی زیبایی',
        ]

        created_count = 0
        for category_name in categories:
            category, created = ServiceCategory.objects.get_or_create(name=category_name)
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created category: {category_name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Category already exists: {category_name}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {created_count} service categories')
        )
