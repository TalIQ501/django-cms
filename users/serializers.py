from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import Group
from django.db import transaction

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from complaints.utils import reassign_complaints
from companies.models import Company
from .models import User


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
    initiator_company = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    office_allocation = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'role',
            'active_category',
            'phone_number',
            'initiator_company',
            'office_allocation',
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
        company_id = validated_data.pop('initiator_company', None)
        alloc_id = validated_data.pop('office_allocation', None)
        active_category_id = validated_data.pop('active_category', None)
        password = validated_data.pop('password')

        # --- Validate everything up front, before any DB write ---
        group = None
        if role_name:
            from django.contrib.auth.models import Group
            group = Group.objects.filter(name=role_name).first()

            if role_name == 'Manager':
                if User.objects.filter(groups__name='Manager').exists():
                    raise serializers.ValidationError({"role": "Manager already assigned."})

        company = None
        allocation = None
        if role_name == 'Initiator':
            if company_id is None:
                raise serializers.ValidationError({"initiator_company": "Initiators must have a company."})
            if alloc_id is None:
                raise serializers.ValidationError({"office_allocation": "Initiators must have an office allocation."})

            try:
                company = Company.objects.get(id=company_id)
            except Company.DoesNotExist:
                raise serializers.ValidationError({"initiator_company": "Invalid company id."})

            try:
                allocation = OfficeAllocation.objects.get(id=alloc_id)
            except OfficeAllocation.DoesNotExist:
                raise serializers.ValidationError({"office_allocation": "Invalid office allocation id."})

        category = None
        if active_category_id is not None:
            from complaints.models import ComplaintCategory
            try:
                category = ComplaintCategory.objects.get(id=active_category_id)
            except ComplaintCategory.DoesNotExist:
                raise serializers.ValidationError({"active_category": "Invalid category id."})

        # --- All validation passed — now perform the writes atomically ---
        with transaction.atomic():
            user = User(**validated_data)
            if company is not None:
                user.initiator_company = company
            if allocation is not None:
                user.office_allocation = allocation

            validate_password(password=password, user=user)
            user.set_password(password)
            user.save()

            if group:
                user.groups.add(group)

            if category is not None:
                category.active_user = user
                reassign_complaints(user, category)
                category.save(update_fields=['active_user'])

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

    def update(self, user, validated_data):
        role_name = validated_data.pop('role', None)
        active_category_sent = 'active_category' in validated_data
        active_category_id = validated_data.pop('active_category', None)
        password = validated_data.pop('password', None)

        old_role = user.groups.first()
        old_role_name = old_role.name if old_role else None

        if password:
            validate_password(password=password, user=user)
            user.set_password(password)
            user.save(update_fields=['password'])

        user = super().update(user, validated_data)

        if role_name and role_name != old_role_name:
            from django.contrib.auth.models import Group
            group = Group.objects.filter(name=role_name).first()\

            if role_name == 'Manager':
                manager = User.objects.filter(groups__name='Manager').first()
                if manager is not None:
                    raise serializers.ValidationError({"role_name": "Manager already assigned"})

            if group:
                user.groups.clear()
                user.groups.add(group)

                if old_role_name == 'Coordinator':
                    from complaints.models import ComplaintCategory
                    ComplaintCategory.objects.filter(active_user=user).update(active_user=None)

                elif old_role_name == 'Initiator':
                    user.office_allocation = None
                    user.initiator_company = None
                    user.save(update_fields=['office_allocation', 'initiator_company'])

        if active_category_sent:
            from complaints.models import ComplaintCategory

            ComplaintCategory.objects.filter(active_user=user).update(active_user=None)

            if active_category_id is not None:
                try:
                    category = ComplaintCategory.objects.get(id=active_category_id)
                    category.active_user = user
                    reassign_complaints(user, category)
                    category.save(update_fields=['active_user'])
                except ComplaintCategory.DoesNotExist:
                    raise serializers.ValidationError(
                        {"active_category": "Invalid category id."}
                )

        return user


class ChangePasswordRequestSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class ApiTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        if self.user.status != 'active':
            raise serializers.ValidationError({"detail": "Account is inactive."})

        if self.user.initiator_company and self.user.initiator_company.status != 'active':
            raise serializers.ValidationError({"detail": "Company is inactive."})

        data['user'] = UserListSerializer(self.user).data
        return data