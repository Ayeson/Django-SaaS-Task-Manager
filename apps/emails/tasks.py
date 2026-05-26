from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import Email

@shared_task
def send_email_task(email_id):
    """
    Celery task to send an email and create a confirmation email.
    """
    try:
        email = Email.objects.get(id=email_id)
        
        # Send the email
        send_mail(
            subject=email.subject,
            message=email.body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email.recipient_email],
            fail_silently=False,
        )
        
        # Mark as sent
        email.mark_sent()
        
        # Create and send confirmation email
        send_confirmation_email_task.delay(email_id)
        
        return f"Email {email_id} sent successfully"
    
    except Email.DoesNotExist:
        return f"Email {email_id} not found"
    except Exception as e:
        email.mark_failed(str(e))
        return f"Failed to send email {email_id}: {str(e)}"


@shared_task
def send_confirmation_email_task(parent_email_id):
    """
    Celery task to send a confirmation email after the main email is sent.
    """
    try:
        parent_email = Email.objects.get(id=parent_email_id)
        
        if parent_email.status != 'sent':
            return f"Parent email {parent_email_id} is not in sent status"
        
        # Create confirmation email
        confirmation_subject = f"Confirmation: {parent_email.subject}"
        confirmation_body = f"""
Hi {parent_email.recipient_name or parent_email.recipient_email},

This is to confirm that your email has been successfully delivered.

Original Email Details:
- Subject: {parent_email.subject}
- Sent at: {parent_email.sent_at}
- From: {parent_email.sender.get_full_name()} <{parent_email.sender.email}>

If you did not expect this email or have any questions, please contact support.

Best regards,
{settings.DEFAULT_FROM_EMAIL}
        """
        
        confirmation_email = Email.objects.create(
            sender=parent_email.sender,
            recipient_email=parent_email.recipient_email,
            recipient_name=parent_email.recipient_name,
            subject=confirmation_subject,
            body=confirmation_body,
            status='sent',
            sent_at=__import__('django.utils.timezone', fromlist=['now']).now(),
            is_confirmation=True,
            parent_email=parent_email,
        )
        
        # Send confirmation email
        send_mail(
            subject=confirmation_subject,
            message=confirmation_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[parent_email.recipient_email],
            fail_silently=False,
        )
        
        # Mark confirmation as confirmed
        confirmation_email.mark_confirmed()
        
        return f"Confirmation email created and sent for email {parent_email_id}"
    
    except Email.DoesNotExist:
        return f"Parent email {parent_email_id} not found"
    except Exception as e:
        return f"Failed to send confirmation email for {parent_email_id}: {str(e)}"
