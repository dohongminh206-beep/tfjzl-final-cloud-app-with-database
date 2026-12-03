from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Course, Enrollment, Question, Choice, Submission


class ExamFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student', password='test-password')
        self.other = User.objects.create_user(username='other', password='test-password')
        self.course = Course.objects.create(name='Django basics', description='Practice')
        self.enrollment = Enrollment.objects.create(user=self.user, course=self.course)
        self.question = Question.objects.create(course=self.course, content='Choose correct answers', grade=5)
        self.right = Choice.objects.create(question=self.question, content='Correct', is_correct=True)
        self.wrong = Choice.objects.create(question=self.question, content='Wrong', is_correct=False)
        self.client.force_login(self.user)

    def test_pass_and_reject_extra_wrong_choice(self):
        url = reverse('onlinecourse:submit', args=[self.course.id])
        result = self.client.post(url, {f'choice_{self.question.id}': [self.right.id]}, follow=True)
        self.assertContains(result, 'Congratulations!')
        self.assertContains(result, 'Score: 100.0%')
        result = self.client.post(url, {f'choice_{self.question.id}': [self.right.id, self.wrong.id]}, follow=True)
        self.assertContains(result, 'Score: 0.0%')

    def test_submission_is_private(self):
        submission = Submission.objects.create(enrollment=self.enrollment)
        self.client.force_login(self.other)
        response = self.client.get(reverse('onlinecourse:show_exam_result', args=[self.course.id, submission.id]))
        self.assertEqual(response.status_code, 404)

# Create your tests here.

