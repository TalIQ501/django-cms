from django.core.validators import RegexValidator

numeric_validator = RegexValidator(
    regex=r"^\d+$",
    message="Only numeric characters are allowed."
)