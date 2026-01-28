"""
Database utility functions and helpers
"""
from django.contrib.auth.models import User
from api.models import Project, Analysis, TrainingDataset, MLModel
import random


def create_demo_user():
    """Create a demo user for testing"""
    user, created = User.objects.get_or_create(
        username='demo@example.com',
        email='demo@example.com',
        defaults={
            'first_name': 'Demo User',
        }
    )
    if created:
        user.set_password('password123')
        user.save()
        print(f"✅ Created demo user: {user.email}")
    else:
        print(f"ℹ️  Demo user already exists: {user.email}")
    return user


def create_demo_projects(user, count=3):
    """Create demo projects for a user"""
    locations = ['Amazon Rainforest', 'Congo Basin', 'Borneo', 'Madagascar', 'Atlantic Forest']
    projects = []
    
    for i in range(count):
        project_id = f'demo_project_{i+1}'
        project, created = Project.objects.get_or_create(
            id=project_id,
            user=user,
            defaults={
                'name': f'Forest Monitoring Project {i+1}',
                'location': locations[i % len(locations)],
                'status': random.choice(['processing', 'active', 'completed'])
            }
        )
        projects.append(project)
        if created:
            print(f"✅ Created project: {project.name}")
        else:
            print(f"ℹ️  Project already exists: {project.name}")
    
    return projects


def create_demo_analyses(project, count=5):
    """Create demo analyses for a project"""
    analyses = []
    
    for i in range(count):
        analysis = Analysis.objects.create(
            project=project,
            ndvi=round(0.6 + random.random() * 0.3, 2),
            evi=round(0.5 + random.random() * 0.3, 2),
            savi=round(0.55 + random.random() * 0.3, 2),
            ndmi=round(0.45 + random.random() * 0.3, 2),
            health_score=round(70 + random.random() * 25, 2),
            trees_survival_rate=round(80 + random.random() * 15, 2),
            metadata={
                'source': 'demo_data',
                'processing_time': f'{random.randint(10, 60)}s'
            }
        )
        analyses.append(analysis)
    
    print(f"✅ Created {count} analyses for {project.name}")
    return analyses


def setup_demo_data():
    """Set up complete demo data"""
    print("\n" + "="*50)
    print("Setting up demo data...")
    print("="*50 + "\n")
    
    # Create demo user
    user = create_demo_user()
    
    # Create demo projects
    projects = create_demo_projects(user, count=3)
    
    # Create analyses for each project
    for project in projects:
        create_demo_analyses(project, count=5)
    
    print("\n" + "="*50)
    print("Demo data setup complete!")
    print("="*50)
    print(f"\n📧 Email: demo@example.com")
    print(f"🔑 Password: password123")
    print(f"📊 Projects: {len(projects)}")
    print(f"📈 Total Analyses: {Analysis.objects.count()}")
    print("\n")


def clear_all_data():
    """Clear all data from database (use with caution!)"""
    print("\n⚠️  WARNING: This will delete all data!")
    response = input("Are you sure? Type 'yes' to confirm: ")
    
    if response.lower() == 'yes':
        MLModel.objects.all().delete()
        TrainingDataset.objects.all().delete()
        Analysis.objects.all().delete()
        Project.objects.all().delete()
        User.objects.all().delete()
        print("✅ All data cleared!")
    else:
        print("❌ Operation cancelled")


def show_database_stats():
    """Show database statistics"""
    print("\n" + "="*50)
    print("Database Statistics")
    print("="*50 + "\n")
    
    print(f"👥 Users: {User.objects.count()}")
    print(f"📊 Projects: {Project.objects.count()}")
    print(f"📈 Analyses: {Analysis.objects.count()}")
    print(f"📦 Training Datasets: {TrainingDataset.objects.count()}")
    print(f"🤖 ML Models: {MLModel.objects.count()}")
    
    print("\n" + "-"*50)
    print("Project Status Breakdown")
    print("-"*50 + "\n")
    
    for status in ['processing', 'active', 'completed']:
        count = Project.objects.filter(status=status).count()
        print(f"{status.capitalize()}: {count}")
    
    print("\n")


if __name__ == '__main__':
    import django
    import os
    import sys
    
    # Setup Django
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecovision.settings')
    django.setup()
    
    # Run demo setup
    setup_demo_data()
    show_database_stats()
