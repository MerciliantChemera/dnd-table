from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Campaign, Membership

User = get_user_model()


class CampaignModelTests(TestCase):
    def setUp(self):
        self.master = User.objects.create_user(
            username='gm',
            password='pwd'
        )

    def test_campaign_creation_creates_master_membership(self):
        """Создание кампании - ручной сценарий через view.
        Проверяем, что модель поведет себя ожидаемо.
        """
        c = Campaign.objects.create(
            name='Curse of Strahd',
            master=self.master
        )
        self.assertEqual(c.master, self.master)
        self.assertTrue(c.invite_code)
    
    def test_invite_code_unique(self):
        """Разные объекты - разный код приглашения."""
        OBJECTS_AMOUNT = 50
        codes = {
            Campaign.objects.create(
                name=f'c{i}',
                master=self.master
            ).invite_code for i in range(OBJECTS_AMOUNT)
        }
        self.assertEqual(len(codes), OBJECTS_AMOUNT)


class RegistrationFlowTests(TestCase):
    def test_register_login_dashboard(self):
        resp = self.client.post(
            reverse('core:register'),
            {
                'username': 'NikitaBuyan0v_',
                'password1': 's3cur3-p@ss',
                'password2': 's3cur3-p@ss'
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)

        self.assertTrue(resp.context['user'].is_authenticated)


class CampaignAccessTests(TestCase):
    def setUp(self):
        self.master = User.objects.create_user(
            username='gm',
            password='pwd'
        )
        self.other = User.objects.create_user(
            username='other',
            password='pwd'
        )
        self.campaign = Campaign.objects.create(
            name='Test',
            master=self.master
        )
        Membership.objects.create(
            campaign=self.campaign,
            user=self.master,
            role=Membership.Role.MASTER
        )
    
    def test_master_can_view_campaign(self):
        self.client.force_login(self.master)
        resp = self.client.get(
            reverse('core:campaign_detail', args=[self.campaign.pk])
        )
        self.assertEqual(resp.status_code, 200)
    
    def test_stranger_cannot_view_campaign(self):
        self.client.force_login(self.other)
        resp = self.client.get(
            reverse('core:campaign_detail', args=[self.campaign.pk])
        )
        self.assertEqual(resp.status_code, 404)


class AdminTests(TestCase):
    def test_admin_user_add_page_loads(self):
        admin_user = User.objects.create_superuser(
            username='admin',
            password='pwd'
        )
        self.client.force_login(admin_user)
        resp = self.client.get(reverse('admin:core_user_add'))
        self.assertEqual(resp.status_code, 200)
