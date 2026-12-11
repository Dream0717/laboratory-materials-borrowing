from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from django.http import Http404
from django.test import RequestFactory, SimpleTestCase, override_settings
from cryptography.fernet import InvalidToken

from greaterwms.views import _serve_spa_asset, media
from labborrow.mail_util import decrypt_smtp_password, encrypt_smtp_password
from labborrow.private_files import private_file_url
from labborrow.views import PrivateMediaView


class StaticAssetPathTests(SimpleTestCase):
    def test_asset_handler_rejects_paths_outside_spa_directory(self):
        request = RequestFactory().get('/css/../../manage.py')

        with self.assertRaises(Http404):
            _serve_spa_asset(request, '../../manage.py')


class SmtpPasswordEncryptionTests(SimpleTestCase):
    @override_settings(SECRET_KEY='test-secret-key')
    def test_smtp_password_is_encrypted_and_can_be_read_back(self):
        password = 'mailbox-auth-code'

        encrypted = encrypt_smtp_password(password)

        self.assertNotIn(password, encrypted)
        self.assertEqual(decrypt_smtp_password(encrypted), password)

    @override_settings(SECRET_KEY='rotated-test-secret')
    def test_smtp_password_cannot_be_decrypted_with_another_secret(self):
        with override_settings(SECRET_KEY='original-test-secret'):
            encrypted = encrypt_smtp_password('mailbox-auth-code')

        with self.assertRaises(InvalidToken):
            decrypt_smtp_password(encrypted)


class PrivateMediaTests(SimpleTestCase):
    def test_private_files_are_hidden_from_public_media_route(self):
        request = RequestFactory().get('/media/tenant-a/resale/proof.pdf')

        with self.assertRaises(Http404):
            media(request, 'tenant-a/resale/proof.pdf')

    def test_signed_private_file_url_serves_file(self):
        with TemporaryDirectory() as media_root:
            file_path = Path(media_root) / 'tenant-a' / 'resale' / 'proof.pdf'
            file_path.parent.mkdir(parents=True)
            file_path.write_bytes(b'%PDF test')
            url = private_file_url('tenant-a', 'tenant-a/resale/proof.pdf')
            token = parse_qs(urlsplit(url).query)['token'][0]
            request = RequestFactory().get('/labborrow/private-file/', {'token': token})

            with override_settings(MEDIA_ROOT=media_root):
                response = PrivateMediaView.as_view()(request)

            try:
                self.assertEqual(response.status_code, 200)
                self.assertEqual(b''.join(response.streaming_content), b'%PDF test')
            finally:
                response.close()
