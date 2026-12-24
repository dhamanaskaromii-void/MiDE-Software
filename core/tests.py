from django.test import TestCase
from django.urls import reverse


class CoreHomePageTests(TestCase):

    def test_home_page_loads_successfully(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)

    def test_home_page_uses_correct_template(self):
        response = self.client.get(reverse('home'))

        self.assertTemplateUsed(response, 'home.html')

class IndianMobileValidatorTests(TestCase):
    def test_accepts_and_normalizes_supported_formats(self):
        from core.validators import validate_indian_mobile
        for value in ('9876543210', '+919876543210', '919876543210', '98765-43210', '98765 43210'):
            with self.subTest(value=value):
                self.assertEqual(validate_indian_mobile(value), '9876543210')

    def test_rejects_invalid_mobile_numbers(self):
        from django.core.exceptions import ValidationError
        from core.validators import validate_indian_mobile
        for value in ('1234567890', '987654321', '98765432101', 'abcdefghij'):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_indian_mobile(value)
