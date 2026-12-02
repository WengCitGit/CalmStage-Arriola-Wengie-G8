import mimetypes
import os
import sys
import urllib.error
import urllib.request
from django.core.files.storage import FileSystemStorage


class SupabaseMediaStorage(FileSystemStorage):
    """
    Uploads profile photos to Supabase Storage when SUPABASE_URL and
    SUPABASE_SERVICE_ROLE_KEY are configured in .env; falls back to
    local FileSystemStorage during automated tests or offline dev.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.supabase_url = os.getenv('SUPABASE_URL', '').rstrip('/')
        self.service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY', '')
        self.bucket = os.getenv('SUPABASE_STORAGE_BUCKET', 'profile-photos')

    def _use_supabase(self):
        is_testing = 'test' in sys.argv
        return bool(self.supabase_url and self.service_key and not is_testing)

    def _save(self, name, content):
        if not self._use_supabase():
            return super()._save(name, content)

        clean_name = name.replace('\\', '/')
        upload_url = f"{self.supabase_url}/storage/v1/object/{self.bucket}/{clean_name}"
        content_type, _ = mimetypes.guess_type(clean_name)
        content_type = content_type or 'application/octet-stream'

        content.seek(0)
        file_bytes = content.read()

        req = urllib.request.Request(
            upload_url,
            data=file_bytes,
            method='POST',
            headers={
                'Authorization': f'Bearer {self.service_key}',
                'apikey': self.service_key,
                'Content-Type': content_type,
                'x-upsert': 'true',
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15):
                return clean_name
        except urllib.error.URLError:
            content.seek(0)
            return super()._save(name, content)

    def exists(self, name):
        if not self._use_supabase():
            return super().exists(name)
        return False

    def url(self, name):
        if not self._use_supabase():
            return super().url(name)
        clean_name = name.replace('\\', '/')
        return f"{self.supabase_url}/storage/v1/object/public/{self.bucket}/{clean_name}"