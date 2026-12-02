from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import CopingCard, UserFavoriteCard


class CopingCardHardeningTests(TestCase):
    def setUp(self):
        self.student_a = CustomUser.objects.create_user(
            username='student_a',
            email='student_a@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.STUDENT,
        )
        self.student_b = CustomUser.objects.create_user(
            username='student_b',
            email='student_b@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.STUDENT,
        )
        self.teacher = CustomUser.objects.create_user(
            username='teacher_test',
            email='teacher@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.TEACHER,
        )
        self.admin = CustomUser.objects.create_user(
            username='admin_test',
            email='admin@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.ADMIN,
        )

        self.default_card, _ = CopingCard.objects.get_or_create(
            title='Progress Over Perfection',
            is_custom=False,
            defaults={
                'category': CopingCard.Category.REFRAMING,
                'card_text': 'My audience wants to learn from my ideas, not judge every pause.',
            },
        )
        self.custom_card_a = CopingCard.objects.create(
            title='My Capstone Reminder',
            category=CopingCard.Category.CUSTOM,
            card_text='I built and tested this project myself—I know how it works.',
            is_custom=True,
            created_by=self.student_a,
        )

    def test_card_list_requires_login(self):
        url = reverse('card_list')
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_student_create_custom_card_valid(self):
        self.client.force_login(self.student_a)
        response = self.client.post(
            reverse('card_create'),
            {
                'title': 'Steady Breathing Cue',
                'card_text': 'Take one slow breath before answering each panel question.',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            CopingCard.objects.filter(
                title='Steady Breathing Cue',
                is_custom=True,
                created_by=self.student_a,
            ).exists()
        )

    def test_student_create_custom_card_exceeds_250_chars(self):
        self.client.force_login(self.student_a)
        response = self.client.post(
            reverse('card_create'),
            {
                'title': 'Too Long Card',
                'card_text': 'A' * 251,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'cannot exceed 250 characters')
        self.assertFalse(CopingCard.objects.filter(title='Too Long Card').exists())

    def test_student_create_custom_card_blank_whitespace(self):
        self.client.force_login(self.student_a)
        initial_count = CopingCard.objects.count()
        response = self.client.post(
            reverse('card_create'),
            {
                'title': '   ',
                'card_text': '    ',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(CopingCard.objects.count(), initial_count)

    def test_student_cannot_view_other_students_custom_card(self):
        self.client.force_login(self.student_b)
        response = self.client.get(reverse('card_detail', args=[self.custom_card_a.pk]))
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_edit_or_delete_other_students_card(self):
        self.client.force_login(self.student_b)
        edit_resp = self.client.get(reverse('card_update', args=[self.custom_card_a.pk]))
        del_resp = self.client.post(reverse('card_delete', args=[self.custom_card_a.pk]))
        self.assertEqual(edit_resp.status_code, 403)
        self.assertEqual(del_resp.status_code, 403)
        self.assertTrue(CopingCard.objects.filter(pk=self.custom_card_a.pk).exists())

    def test_student_cannot_edit_or_delete_default_card(self):
        self.client.force_login(self.student_a)
        edit_resp = self.client.get(reverse('card_update', args=[self.default_card.pk]))
        del_resp = self.client.post(reverse('card_delete', args=[self.default_card.pk]))
        self.assertEqual(edit_resp.status_code, 403)
        self.assertEqual(del_resp.status_code, 403)
        self.assertTrue(CopingCard.objects.filter(pk=self.default_card.pk).exists())

    def test_teacher_cannot_create_or_favorite_cards(self):
        self.client.force_login(self.teacher)
        create_resp = self.client.get(reverse('card_create'))
        fav_resp = self.client.post(reverse('toggle_favorite', args=[self.default_card.pk]))
        self.assertEqual(create_resp.status_code, 403)
        self.assertEqual(fav_resp.status_code, 403)

    def test_student_favorite_limit_enforced_at_20(self):
        self.client.force_login(self.student_a)
        for i in range(20):
            card = CopingCard.objects.create(
                title=f'Default Prompt {i}',
                category=CopingCard.Category.CONFIDENCE,
                card_text='I am calm and ready.',
                is_custom=False,
            )
            self.client.post(reverse('toggle_favorite', args=[card.pk]))

        self.assertEqual(UserFavoriteCard.objects.filter(user=self.student_a).count(), 20)

        # Attempt 21st favorite
        self.client.post(reverse('toggle_favorite', args=[self.custom_card_a.pk]))
        self.assertEqual(UserFavoriteCard.objects.filter(user=self.student_a).count(), 20)

    def test_toggle_favorite_post_only_and_invalid_id_404(self):
        self.client.force_login(self.student_a)
        get_fav = self.client.get(reverse('toggle_favorite', args=[self.default_card.pk]))
        invalid_detail = self.client.get(reverse('card_detail', args=[999999]))
        self.assertEqual(get_fav.status_code, 405)
        self.assertEqual(invalid_detail.status_code, 404)