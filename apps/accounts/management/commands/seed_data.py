from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta
from apps.accounts.models import Role
from apps.organizations.models import Organization, Membership, Plan
from apps.billing.models import Subscription, Invoice
from apps.projects.models import Project, Label, Priority
from apps.tasks.models import Task, Status, Comment, Activity
from apps.notifications.models import Notification

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed database with sample data for all apps'

    def handle(self, *args, **options):
        self.stdout.write("Starting database seeding...")

        # Clear existing data
        self.clear_data()

        # Create users
        users = self.create_users()
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(users)} users"))

        # Create organizations
        orgs = self.create_organizations(users)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(orgs)} organizations"))

        # Create memberships
        memberships = self.create_memberships(users, orgs)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(memberships)} memberships"))

        # Create subscriptions
        subs = self.create_subscriptions(orgs)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(subs)} subscriptions"))

        # Create invoices
        invoices = self.create_invoices(orgs)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(invoices)} invoices"))

        # Create labels
        labels = self.create_labels(orgs)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(labels)} labels"))

        # Create projects
        projects = self.create_projects(orgs, users, labels)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(projects)} projects"))

        # Create tasks
        tasks = self.create_tasks(projects, users)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(tasks)} tasks"))

        # Create comments
        comments = self.create_comments(tasks, users)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(comments)} comments"))

        # Create activities
        activities = self.create_activities(tasks, users)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(activities)} activities"))

        # Create notifications
        notifications = self.create_notifications(users)
        self.stdout.write(self.style.SUCCESS(f"✓ Created {len(notifications)} notifications"))

        self.stdout.write(self.style.SUCCESS("\n✓ Database seeding completed successfully!"))
        self.stdout.write("\n📋 Sample Login Credentials:")
        self.stdout.write("  Admin:   admin@taskmanager.local / password123")
        self.stdout.write("  Owner:   john@company.com / password123")
        self.stdout.write("  Manager: jane@company.com / password123")
        self.stdout.write("  Member:  bob@company.com / password123")
        self.stdout.write("  Client:  client@external.com / password123")

    def clear_data(self):
        User.objects.exclude(is_superuser=True).delete()
        Organization.objects.all().delete()
        self.stdout.write("Cleared existing data (excluding superusers)")

    def create_users(self):
        users_data = [
            {
                "email": "admin@taskmanager.local",
                "username": "admin",
                "first_name": "Admin",
                "last_name": "User",
                "role": Role.SUPER_ADMIN,
                "email_verified": True,
            },
            {
                "email": "john@company.com",
                "username": "john_owner",
                "first_name": "John",
                "last_name": "Doe",
                "role": Role.OWNER,
                "email_verified": True,
            },
            {
                "email": "jane@company.com",
                "username": "jane_manager",
                "first_name": "Jane",
                "last_name": "Smith",
                "role": Role.MANAGER,
                "email_verified": True,
            },
            {
                "email": "bob@company.com",
                "username": "bob_member",
                "first_name": "Bob",
                "last_name": "Johnson",
                "role": Role.MEMBER,
                "email_verified": True,
            },
            {
                "email": "alice@company.com",
                "username": "alice_member",
                "first_name": "Alice",
                "last_name": "Williams",
                "role": Role.MEMBER,
                "email_verified": True,
            },
            {
                "email": "client@external.com",
                "username": "client_user",
                "first_name": "Client",
                "last_name": "Contact",
                "role": Role.CLIENT,
                "email_verified": True,
            },
        ]

        users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data["email"],
                defaults={k: v for k, v in user_data.items() if k != "email"}
            )
            if created:
                user.set_password("password123")
                user.save()
            users.append(user)
        return users

    def create_organizations(self, users):
        orgs_data = [
            {
                "name": "Acme Corporation",
                "owner": users[1],  # John
                "plan": Plan.PRO,
            },
            {
                "name": "Tech Startup Inc",
                "owner": users[1],  # John
                "plan": Plan.FREE,
            },
            {
                "name": "Digital Agency",
                "owner": users[2],  # Jane
                "plan": Plan.ENTERPRISE,
            },
        ]

        orgs = []
        for org_data in orgs_data:
            org, created = Organization.objects.get_or_create(
                name=org_data["name"],
                defaults={k: v for k, v in org_data.items() if k != "name"}
            )
            orgs.append(org)
        return orgs

    def create_memberships(self, users, orgs):
        memberships = []

        # Acme Corporation
        membership_data = [
            (orgs[0], users[1], Membership.Role.OWNER),
            (orgs[0], users[2], Membership.Role.ADMIN),
            (orgs[0], users[3], Membership.Role.MEMBER),
            (orgs[0], users[4], Membership.Role.MEMBER),
            (orgs[0], users[5], Membership.Role.CLIENT),
        ]

        # Tech Startup Inc
        membership_data.extend([
            (orgs[1], users[1], Membership.Role.OWNER),
            (orgs[1], users[3], Membership.Role.MEMBER),
        ])

        # Digital Agency
        membership_data.extend([
            (orgs[2], users[2], Membership.Role.OWNER),
            (orgs[2], users[4], Membership.Role.ADMIN),
            (orgs[2], users[5], Membership.Role.CLIENT),
        ])

        for org, user, role in membership_data:
            membership, created = Membership.objects.get_or_create(
                organization=org,
                user=user,
                defaults={"role": role}
            )
            if created:
                memberships.append(membership)
        return memberships

    def create_subscriptions(self, orgs):
        subs = []
        plans = [
            {"plan": "free", "status": "active"},
            {"plan": "pro", "status": "active"},
            {"plan": "enterprise", "status": "active"},
        ]

        for org, plan_data in zip(orgs, plans):
            sub, created = Subscription.objects.get_or_create(
                organization=org,
                defaults={
                    **plan_data,
                    "stripe_subscription_id": f"sub_{org.id}_{plan_data['plan']}",
                    "current_period_end": timezone.now() + timedelta(days=30),
                }
            )
            if created:
                subs.append(sub)
        return subs

    def create_invoices(self, orgs):
        invoices = []
        for org in orgs:
            for i in range(2):
                invoice, created = Invoice.objects.get_or_create(
                    organization=org,
                    stripe_invoice_id=f"in_{org.id}_{i}",
                    defaults={
                        "amount_due": 2990 if org.plan == Plan.PRO else (9990 if org.plan == Plan.ENTERPRISE else 0),
                        "currency": "usd",
                        "hosted_url": f"https://invoice.stripe.com/{org.id}/{i}",
                        "status": "paid" if i == 0 else "open",
                    }
                )
                if created:
                    invoices.append(invoice)
        return invoices

    def create_labels(self, orgs):
        labels_data = [
            {"name": "Bug", "color": "#FF6B6B"},
            {"name": "Feature", "color": "#4ECDC4"},
            {"name": "Documentation", "color": "#45B7D1"},
            {"name": "UI/UX", "color": "#F7B731"},
            {"name": "Backend", "color": "#5F27CD"},
            {"name": "Frontend", "color": "#00D2D3"},
        ]

        labels = []
        for org in orgs:
            for label_data in labels_data:
                label, created = Label.objects.get_or_create(
                    organization=org,
                    name=label_data["name"],
                    defaults={"color": label_data["color"]}
                )
                if created:
                    labels.append(label)
        return labels

    def create_projects(self, orgs, users, labels):
        projects = []
        project_data = [
            {
                "name": "Website Redesign",
                "description": "Complete redesign of company website with modern UI",
                "priority": Priority.HIGH,
                "progress": 65,
            },
            {
                "name": "Mobile App Development",
                "description": "Native iOS and Android application",
                "priority": Priority.URGENT,
                "progress": 45,
            },
            {
                "name": "API Integration",
                "description": "Integrate third-party payment and analytics APIs",
                "priority": Priority.MEDIUM,
                "progress": 20,
            },
            {
                "name": "Database Migration",
                "description": "Migrate from old database to PostgreSQL",
                "priority": Priority.HIGH,
                "progress": 80,
            },
        ]

        for org in orgs:
            org_members = org.memberships.filter(role__in=["owner", "admin", "member"]).values_list("user", flat=True)
            org_labels = Label.objects.filter(organization=org)[:4]

            for i, proj_data in enumerate(project_data[:2]):  # 2 projects per org
                project, created = Project.objects.get_or_create(
                    organization=org,
                    name=f"{proj_data['name']} - {org.slug}",
                    defaults={
                        **proj_data,
                        "deadline": timezone.now().date() + timedelta(days=30 + i*10),
                        "created_by": users[1],  # John
                    }
                )
                if created:
                    project.members.set(list(org_members)[:3])
                    project.labels.set(list(org_labels)[:2])
                    projects.append(project)
        return projects

    def create_tasks(self, projects, users):
        tasks = []
        task_data = [
            {
                "title": "Design homepage wireframes",
                "description": "Create detailed wireframes for homepage redesign",
                "status": Status.COMPLETED,
                "priority": Priority.HIGH,
            },
            {
                "title": "Implement authentication",
                "description": "Set up JWT authentication for API",
                "status": Status.IN_PROGRESS,
                "priority": Priority.URGENT,
            },
            {
                "title": "Write unit tests",
                "description": "Add comprehensive unit tests for backend",
                "status": Status.PENDING,
                "priority": Priority.MEDIUM,
            },
            {
                "title": "Code review",
                "description": "Review PR #123 from team member",
                "status": Status.REVIEW,
                "priority": Priority.HIGH,
            },
            {
                "title": "Database optimization",
                "description": "Add indexes and optimize slow queries",
                "status": Status.IN_PROGRESS,
                "priority": Priority.MEDIUM,
            },
        ]

        for project in projects:
            project_members = project.members.all()
            for i, task_d in enumerate(task_data):
                task, created = Task.objects.get_or_create(
                    project=project,
                    title=f"{task_d['title']} ({project.name})",
                    defaults={
                        **task_d,
                        "due_date": timezone.now() + timedelta(days=7+i),
                        "position": i,
                        "created_by": users[1],
                    }
                )
                if created:
                    if project_members.exists():
                        task.assignees.set(list(project_members)[:2])
                    tasks.append(task)
        return tasks

    def create_comments(self, tasks, users):
        comments = []
        comment_texts = [
            "This looks great! Let's move forward with this approach.",
            "Can you add more details to the implementation plan?",
            "I found a bug in the logic. Please review.",
            "Approved! Ready to merge.",
            "Let's discuss this in the next standup meeting.",
        ]

        for task in tasks[:len(tasks)//2]:  # Comments on half the tasks
            for i, text in enumerate(comment_texts[:2]):
                comment, created = Comment.objects.get_or_create(
                    task=task,
                    author=users[i % len(users)],
                    body=text,
                    defaults={"created_at": timezone.now() - timedelta(days=2-i)}
                )
                # Need to handle created_at differently
                if created:
                    comments.append(comment)
        return comments

    def create_activities(self, tasks, users):
        activities = []
        verbs = [
            "created",
            "assigned to",
            "changed status to",
            "added comment to",
            "marked as completed",
        ]

        for task in tasks:
            for i, verb in enumerate(verbs[:3]):
                activity, created = Activity.objects.get_or_create(
                    task=task,
                    actor=users[i % len(users)],
                    verb=verb,
                )
                if created:
                    activities.append(activity)
        return activities

    def create_notifications(self, users):
        notifications = []
        notification_types = [
            {"title": "Task assigned", "body": "You have been assigned a new task"},
            {"title": "Comment added", "body": "Someone commented on your task"},
            {"title": "Deadline approaching", "body": "Task deadline is in 2 days"},
            {"title": "Project updated", "body": "Project was updated by team member"},
            {"title": "Status changed", "body": "Task status has been changed"},
        ]

        for user in users[1:]:  # Skip admin user
            for i, notif_data in enumerate(notification_types[:3]):
                notification, created = Notification.objects.get_or_create(
                    user=user,
                    title=notif_data["title"],
                    defaults={
                        **notif_data,
                        "read": i < 2,  # First 2 are read
                        "url": f"/tasks/{i+1}/",
                    }
                )
                if created:
                    notifications.append(notification)
        return notifications
