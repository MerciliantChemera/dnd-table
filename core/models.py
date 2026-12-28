import secrets
import string

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Кастомная модель пользователя."""

    class Meta:
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'


def generate_invite_code(length:int = 8) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


class Campaign(models.Model):
    name = models.CharField('название', max_length=200)
    master = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    invite_code = models.CharField(
        'код приглашения',
        max_length=16,
        unique=True,
        default=generate_invite_code,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'компания'
        verbose_name_plural = 'компании'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.name


class Membership(models.Model):
    class Role(models.TextChoices):
        MASTER = 'master', 'Мастер'
        PLAYER = 'player', 'Игрок'

    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    role = models.CharField(
        'роль',
        max_length=10,
        choices=Role.choices,
        default=Role.PLAYER
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'участник'
        verbose_name_plural = 'участники'
        constraints = [
            models.UniqueConstraint(
                fields=['campaign', 'user'],
                name='unique_campaign_user'
            ),
        ]

    def __str__(self) -> str:
        return f'{self.user} в {self.campaign} ({self.role})'
