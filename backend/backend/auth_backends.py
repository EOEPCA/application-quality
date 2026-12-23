import logging
from urllib.parse import urlencode

from django.conf import settings
from mozilla_django_oidc.auth import OIDCAuthenticationBackend

logger = logging.getLogger(__name__)


class CustomOIDCAuthenticationBackend(OIDCAuthenticationBackend):
    def verify_claims(self, claims):
        if "email" not in claims:
            username = claims.get("preferred_username", claims["sub"])
            claims["email"] = f"{username}@example.com"
        logger.info("Claims to verify: %s", claims)
        return super().verify_claims(claims)

    def create_user(self, claims):
        user = super().create_user(claims)
        user.username = claims.get("preferred_username", claims["sub"])
        user.first_name = claims.get("given_name", user.username)
        user.last_name = claims.get("family_name", "")
        logger.info("Creating user with username '%s'", user.username)
        user.save()
        return user

    def update_user(self, user, claims):
        user = super().update_user(user, claims)
        user.first_name = claims.get("given_name", user.username)
        user.last_name = claims.get("family_name", "")
        logger.info("Updating user with username '%s'", user.username)
        user.save(update_fields=["first_name", "last_name", "email"])
        return user


def logout_next_url(request):
    """Build the OIDC Provider (Keycloak) RP-initiated logout URL."""
    logger.info("Received logout request: %s", request)
    # Keycloak serves the logout endpoint next to the userinfo endpoint:
    # Replacing the last path segment, e.g. .../openid-connect/userinfo -> .../openid-connect/logout
    base_url = settings.OIDC_OP_USER_ENDPOINT.rstrip("/").rsplit("/", 1)[0]
    params = {"client_id": settings.OIDC_RP_CLIENT_ID}
    if settings.OIDC_POST_LOGOUT_REDIRECT_URL:
        params[settings.OIDC_LOGOUT_REDIRECT_URI_PARAMETER_NAME] = settings.OIDC_POST_LOGOUT_REDIRECT_URL
    url = f"{base_url}/logout?{urlencode(params)}"
    logger.info("Logout next URL: %s", url)
    return url
