from tortoise import Model, fields
from datetime import datetime
from enum import Enum


class BaseModel(Model):
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        abstract = True

class Permission(Enum):
    User: str = "user"
    Admin: str = "admin"
    Manager: str = "manager"

class ScriptType(Enum):
    Bonus: str = "bonus"
    Regular: str = "regular"

class User(BaseModel):
    id = fields.IntField(pk=True)
    telegram_id = fields.BigIntField(unique=True)
    username = fields.CharField(max_length=255, null=True)
    first_name = fields.CharField(max_length=255, null=True)
    last_name = fields.CharField(max_length=255, null=True)
    role = fields.CharEnumField(enum_type=Permission, default=Permission.User)

    referred_by = fields.ForeignKeyField("models.User", related_name="referrals", null=True, on_delete=fields.SET_NULL)
    bonus_status = fields.IntField(default=0)

    class Meta:
        table = "users"

    def __str__(self):
        return f"{self.first_name} ({self.telegram_id})"

class UserScripts(BaseModel):
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="scripts")
    script_name = fields.CharField(max_length=255)

    script_type = fields.CharEnumField(enum_type=ScriptType, default=ScriptType.Regular)


    class Meta:
        table = "user_scripts"
        unique_together = ("user", "script_name")

class UserSettings(BaseModel):
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="settings")
    policey_accepted = fields.BooleanField(default=False)
    language = fields.CharField(max_length=255, default="ru")
    user_testing_script = fields.CharField(max_length=255, null=True)

    class Meta:
        table = "user_settings"
        unique_together = ("user", "policey_accepted", "language")

    def __str__(self):
        return f"Setting policey_accepted={self.policey_accepted} for user {self.user_id}"


class ReferralScript(BaseModel):
    id = fields.IntField(pk=True)
    referrer_user = fields.ForeignKeyField("models.User", on_delete=fields.CASCADE, related_name='invited')
    referred_user = fields.ForeignKeyField("models.User", on_delete=fields.CASCADE, related_name='referral_source')
    used = fields.BooleanField(default=False)

    class Meta:
        table = "referral_scripts"

    def __str__(self):
        return f"ReferralScript {self.id} (Referrer: {self.referrer_user}, Referred: {self.referred_user}, Used: {self.used})"


class PromoCode(BaseModel):
    id = fields.IntField(pk=True)
    code = fields.CharField(max_length=255, unique=True)
    discount = fields.FloatField()
    description = fields.TextField(null=True)

    max_usage = fields.IntField(default=1)
    used = fields.IntField(default=0)

    valid_from = fields.DatetimeField(auto_now_add=True)
    valid_to = fields.DatetimeField(null=True)

    active_status = fields.BooleanField(default=True)

    def __str__(self):
        return f"PromoCode {self.code}"
