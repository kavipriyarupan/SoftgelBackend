from Record.models import UserCreation, PageAccess, Page
from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from Record.models import Page


# This is for Creating a user CRUD operation
class UserCreationSerializer(serializers.ModelSerializer):
    page_access = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )

    class Meta:
        model = UserCreation
        fields = '__all__'  
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        page_ids = validated_data.pop('page_access', [])
        validated_data['password'] = make_password(validated_data['password'])
        user = super().create(validated_data)

        # Create PageAccess records
        for page_id in page_ids:
            PageAccess.objects.create(user=user, page_id=page_id, is_access=True)
        return user

    def update(self, instance, validated_data):
        if 'password' in validated_data:
            validated_data['password'] = make_password(validated_data['password'])

        page_ids = validated_data.pop('page_access', None)
        user = super().update(instance, validated_data)

        if page_ids is not None:
            # Remove existing access
            PageAccess.objects.filter(user=user).delete()
            for page_id in page_ids:
                PageAccess.objects.create(user=user, page_id=page_id, is_access=True)
        return user

# This is for Viewing all pages in DB table
class PageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = ['id', 'db_name', 'status','is_auth_db']
