import base64
import logging
from supabase import create_client
from django.conf import settings

logger = logging.getLogger(__name__)

supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SECRET_KEY)


def upload_base64_image(base64_str, bucket, path_prefix):
    """
    Decodes a data-URL-style base64 string (e.g. "data:image/png;base64,....")
    and uploads it to the given Supabase Storage bucket.
    Returns the raw storage path — resolve to a usable URL separately.
    """
    header, encoded = base64_str.split(';base64,')
    ext = header.split('/')[-1]
    file_data = base64.b64decode(encoded)
    file_path = f"{path_prefix}.{ext}"

    supabase.storage.from_(bucket).upload(
        file_path,
        file_data,
        {"content-type": f"image/{ext}", "upsert": "true"},
    )

    return file_path


def get_public_image_url(bucket, file_path):
    if not file_path:
        return None
    return supabase.storage.from_(bucket).get_public_url(file_path)


def get_signed_image_url(bucket, file_path, expires_in=3600):
    if not file_path:
        return None
    result = supabase.storage.from_(bucket).create_signed_url(file_path, expires_in)
    return result.get('signedURL')