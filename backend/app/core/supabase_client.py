
from typing import Optional

from supabase import Client, create_client
from app.core.config import get_settings
from app.core.logging import logger

_anon_client: Optional[Client] = None
_service_client: Optional[Client] = None


def get_supabase_anon() -> Client:
    """Return Supabase client using anon/publishable key."""
    global _anon_client

    settings = get_settings()

    if not settings.is_supabase_configured:
        raise RuntimeError(
            "Supabase is not configured. Check SUPABASE_URL and SUPABASE_ANON_KEY."
        )

    if _anon_client is None:
        _anon_client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_ANON_KEY
        )

    return _anon_client


def get_supabase_admin() -> Client:
    """Return Supabase client using server-side secret key."""
    global _service_client

    settings = get_settings()

    print("SECRET KEY LOADED:", bool(settings.SUPABASE_SERVICE_ROLE_KEY))
    print("SECRET KEY PREFIX:", settings.SUPABASE_SERVICE_ROLE_KEY[:10])

    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
        logger.warning("Secret key missing; falling back to anon client.")
        return get_supabase_anon()

    if _service_client is None:
        _service_client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY
        )

    return _service_client
