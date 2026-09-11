from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import Group

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


class ApiTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        group = user.groups.first()
        token['role'] = group.name if group else None
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        group = self.user.groups.first()
        data['username'] = self.user.username
        data['role'] = group.name if group else None
        return data


class UserTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = [
            'id',
            'name'
        ]


class UserListSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source='groups.first.name', read_only=True)
    active_category = serializers.SerializerMethodField()
    company_displayname = serializers.StringRelatedField(source='initiator_company', read_only=True)
    office_allocation_displayname = serializers.StringRelatedField(source='office_allocation', read_only=True)

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'role',
            'is_active',
            'status',
            'ext_no',
            'phone_number',
            'initiator_company',
            'company_displayname',
            'office_allocation',
            'office_allocation_displayname',
            'active_category'
        ]

    def get_active_category(self, obj):
        categories = list(obj.complaint_category_active_user.all())
        if not categories:
            return None
        category = categories[0]
        return {'id': category.id, 'name': category.name}


class UserCreateSerializer(serializers.ModelSerializer):
    role = serializers.CharField(write_only=True, required=False)
    active_category = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'role',
            'active_category',
            'phone_number',
            'ext_no',
            'status',
        ]
        extra_kwargs = {'password': {'write_only': True}}

    def validate_username(self, value):
        value = value.strip().lower()
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value

    def create(self, validated_data):
        role_name = validated_data.pop('role', None)
        active_category_id = validated_data.pop('active_category', None)
        password = validated_data.pop('password')

        user = User(**validated_data)
        validate_password(password=password, user=user)
        user.set_password(password)
        user.save()

        if role_name:
            from django.contrib.auth.models import Group
            group = Group.objects.filter(name=role_name).first()
            if group:
                user.groups.add(group)

        if active_category_id is not None:
            from complaints.models import ComplaintCategory
            try:
                category = ComplaintCategory.objects.get(id=active_category_id)
                category.active_user = user
                category.save(update_fields=['active_user'])
            except ComplaintCategory.DoesNotExist:
                raise serializers.ValidationError({"active_category": "Invalid category id."})

        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    role = serializers.CharField(write_only=True, required=False)
    active_category = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'role',
            'phone_number',
            'password',
            'ext_no',
            'office_allocation',
            'initiator_company',
            'active_category',
            'status',
        ]

    def validate_username(self, value):
        value = value.strip().lower()
        if User.objects.filter(username=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value

    def update(self, instance, validated_data):
        role_name = validated_data.pop('role', None)
        active_category_sent = 'active_category' in validated_data
        active_category_id = validated_data.pop('active_category', None)
        password = validated_data.pop('password', None)

        old_role = instance.groups.first()
        old_role_name = old_role.name if old_role else None

        if password:
            validate_password(password=password, user=instance)
            instance.set_password(password)
            instance.save(update_fields=['password'])

        instance = super().update(instance, validated_data)

        if role_name and role_name != old_role_name:
            from django.contrib.auth.models import Group
            group = Group.objects.filter(name=role_name).first()
            if group:
                instance.groups.clear()
                instance.groups.add(group)

                if old_role_name == 'Coordinator':
                    from complaints.models import ComplaintCategory
                    ComplaintCategory.objects.filter(active_user=instance).update(active_user=None)

                elif old_role_name == 'Initiator':
                    instance.office_allocation = None
                    instance.initiator_company = None
                    instance.save(update_fields=['office_allocation', 'initiator_company'])

        if active_category_sent:
            from complaints.models import ComplaintCategory

            ComplaintCategory.objects.filter(active_user=instance).update(active_user=None)

            if active_category_id is not None:
                try:
                    category = ComplaintCategory.objects.get(id=active_category_id)
                    category.active_user = instance
                    category.save(update_fields=['active_user'])
                except ComplaintCategory.DoesNotExist:
                    raise serializers.ValidationError(
                        {"active_category": "Invalid category id."}
                )


        return instance


class ChangePasswordRequestSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value