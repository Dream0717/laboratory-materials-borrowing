from urllib.parse import quote

from django.core import signing


PRIVATE_FILE_SALT = 'labborrow.private-file.v1'


def private_file_url(openid, path):
    token = signing.dumps({'openid': str(openid), 'path': str(path)}, salt=PRIVATE_FILE_SALT)
    return f'/labborrow/private-file/?token={quote(token)}'


def decode_private_file_token(token):
    return signing.loads(token, salt=PRIVATE_FILE_SALT, max_age=1800)
