from types import SimpleNamespace
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import PresentationReview


def _mock_feedback():
    return SimpleNamespace(
        overall_summary="Clear structure and confident thesis explanation.",
        strengths=["Well-defined problem statement", "Logical architecture flow", "Clear database schema"],
        improvements=["Add timing transitions", "Summarize key metrics", "Slow down on demo slide"],
        qa_pairs=[
            SimpleNamespace(
                question="How does CalmStage enforce role-based access?",
                suggested_answer="Through view-level decorators and object ownership filters."
            )
        ],
    )


class AICoachTests(TestCase):
    def setUp(self):
        self.student_a = CustomUser.objects.create_user(
            username='coach_student_a',
            email='coach_a@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.STUDENT,
        )
        self.student_b = CustomUser.objects.create_user(
            username='coach_student_b',
            email='coach_b@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.STUDENT,
        )
        self.teacher = CustomUser.objects.create_user(
            username='coach_teacher',
            email='coach_teacher@calmstage.test',
            password='Password123!',
            role=CustomUser.Role.TEACHER,
        )

    def test_coach_dashboard_requires_login(self):
        url = reverse('ai_coach_dashboard')
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_teacher_cannot_access_ai_coach(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse('ai_coach_dashboard'))
        self.assertEqual(response.status_code, 403)

    def test_coach_form_requires_file_or_script(self):
        self.client.force_login(self.student_a)
        response = self.client.post(
            reverse('ai_coach_dashboard'),
            {'title': 'Empty Submission'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please upload a .pptx file or paste your presentation script.')
        self.assertEqual(PresentationReview.objects.count(), 0)

    def test_coach_form_rejects_non_pptx_file(self):
        self.client.force_login(self.student_a)
        bad_file = SimpleUploadedFile('notes.pdf', b'%PDF-1.4 dummy', content_type='application/pdf')
        response = self.client.post(
            reverse('ai_coach_dashboard'),
            {'title': 'Wrong Format', 'pptx_file': bad_file},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Only .pptx PowerPoint files are supported.')

    @patch('ai_coach.views.analyze_presentation_content', return_value=_mock_feedback())
    def test_valid_script_submission_creates_review(self, mock_ai):
        self.client.force_login(self.student_a)
        response = self.client.post(
            reverse('ai_coach_dashboard'),
            {
                'title': 'CSIT327 Final Defense Script',
                'script_text': 'Good morning panel. Today I will present CalmStage, our presentation anxiety support web application.',
            },
        )
        self.assertEqual(response.status_code, 302)
        review = PresentationReview.objects.get(title='CSIT327 Final Defense Script')
        self.assertEqual(review.user, self.student_a)
        self.assertEqual(review.source_type, PresentationReview.SourceType.SCRIPT)
        self.assertEqual(len(review.qa_pairs), 1)
        mock_ai.assert_called_once()

    @patch('ai_coach.views.analyze_presentation_content', return_value=_mock_feedback())
    @patch('ai_coach.views.extract_pptx_text', return_value='Slide 1:\nCalmStage Overview')
    def test_valid_pptx_upload_and_ownership_isolation(self, mock_extract, mock_ai):
        self.client.force_login(self.student_a)
        pptx_file = SimpleUploadedFile(
            'defense.pptx',
            b'PK\x03\x04fake-pptx-bytes',
            content_type='application/vnd.openxmlformats-officedocument.presentationml.presentation',
        )
        response = self.client.post(
            reverse('ai_coach_dashboard'),
            {'title': 'Slide Deck Review', 'pptx_file': pptx_file},
        )
        self.assertEqual(response.status_code, 302)
        review = PresentationReview.objects.get(title='Slide Deck Review')
        self.assertEqual(review.source_type, PresentationReview.SourceType.PPTX)

        # Student B cannot view Student A's review
        self.client.force_login(self.student_b)
        detail_resp = self.client.get(reverse('coach_review_detail', args=[review.pk]))
        self.assertEqual(detail_resp.status_code, 404)