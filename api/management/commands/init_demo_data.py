"""
Django management command to initialize the system with demo data
Usage: python manage.py init_demo_data
"""
from django.core.management.base import BaseCommand
from api.db_utils import setup_demo_data, show_database_stats


class Command(BaseCommand):
    help = 'Initialize the system with demo data for testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before creating demo data',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n🚀 Initializing Ecovision AI Demo Data\n'))
        
        if options['clear']:
            self.stdout.write(self.style.WARNING('⚠️  Clearing existing data...'))
            from api.db_utils import clear_all_data
            # Simplified clear without prompt for management command
            from api.models import MLModel, TrainingDataset, Analysis, Project
            from django.contrib.auth.models import User
            
            MLModel.objects.all().delete()
            TrainingDataset.objects.all().delete()
            Analysis.objects.all().delete()
            Project.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS('✅ Data cleared\n'))
        
        # Setup demo data
        setup_demo_data()
        
        # Show stats
        show_database_stats()
        
        self.stdout.write(self.style.SUCCESS('\n✅ Demo data initialization complete!\n'))
        self.stdout.write('You can now login with:')
        self.stdout.write(self.style.WARNING('  Email: demo@example.com'))
        self.stdout.write(self.style.WARNING('  Password: password123\n'))
