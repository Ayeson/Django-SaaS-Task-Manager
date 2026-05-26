from rest_framework import serializers
from .models import Email

class EmailSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    sender_email = serializers.CharField(source='sender.email', read_only=True)
    confirmation_count = serializers.SerializerMethodField()

    class Meta:
        model = Email
        fields = [
            'id', 'sender', 'sender_name', 'sender_email', 'recipient_email',
            'recipient_name', 'subject', 'body', 'status', 'created_at',
            'sent_at', 'confirmed_at', 'error_message', 'is_confirmation',
            'parent_email', 'confirmation_count'
        ]
        read_only_fields = [
            'id', 'sender', 'status', 'created_at', 'sent_at',
            'confirmed_at', 'error_message', 'is_confirmation'
        ]

    def get_confirmation_count(self, obj):
        """Count number of confirmation emails sent for this email"""
        return obj.confirmations.filter(is_confirmation=True).count()


class EmailCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new emails"""
    
    class Meta:
        model = Email
        fields = ['recipient_email', 'recipient_name', 'subject', 'body']


class SendEmailSerializer(serializers.Serializer):
    """Serializer for sending an email"""
    email_id = serializers.IntegerField()

    def validate_email_id(self, value):
        try:
            email = Email.objects.get(id=value)
            if email.status not in ['draft', 'pending']:
                raise serializers.ValidationError(
                    f"Email is {email.status}, cannot send."
                )
            return value
        except Email.DoesNotExist:
            raise serializers.ValidationError("Email not found.")
