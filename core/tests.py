from django.test import TestCase
from django.urls import reverse


class HomepageTests(TestCase):
    """Verify Teh Kataji homepage, navigation routes, and cart interaction."""

    def test_homepage_renders_all_sections(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)

        html = response.content.decode('utf-8')
        self.assertIn('Teh Kataji', html)
        self.assertIn('Featured Indonesian Teas', html)
        self.assertIn('Garut Highland Green', html)
        self.assertIn('Kerinci Volcanic Oolong', html)
        self.assertIn('Java Silver Jasmine', html)
        self.assertIn('Malabar Reserve Black', html)
        self.assertIn('From Sundanese Mist to Your Teacup', html)
        self.assertIn('The Quiet Strength of Volcanic Leaves', html)
        self.assertIn('Shared Around Quiet Tables', html)
        self.assertIn('hello@tehkataji.id', html)

    def test_linked_routes_resolve_cleanly(self):
        for url in [
            reverse('core:home'),
            reverse('core:about'),
            reverse('catalog:product_list'),
            reverse('catalog:product_detail', kwargs={'slug': 'garut-highland-green'}),
            reverse('cart:cart_detail'),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f'Expected 200 for {url}')

    def test_add_to_cart_updates_session_ajax(self):
        response = self.client.post(
            reverse('cart:cart_add'),
            data={'slug': 'garut-highland-green', 'quantity': '1'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload['ok'])
        self.assertEqual(payload['cart_count'], 1)
        self.assertEqual(payload['tea_name'], 'Garut Highland Green')

