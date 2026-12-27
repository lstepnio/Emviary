import httpx
import pytest

from emviary.providers import Providers
from emviary.service import Service
from emviary.settings import Config


def test_deployment_can_use_its_own_https_name(service):
    data = service.settings.config.model_dump()
    assert data["public_base_url"] == "https://emviary.majjix.com"
    data["public_base_url"] = "https://frame.example.org"
    assert Config.model_validate(data).public_base_url == "https://frame.example.org"


@pytest.mark.parametrize(
    "value",
    [
        "http://frame.example.org",
        "https://frame.example.org/",
        "https://frame.example.org:8443",
        "https://localhost",
        "https://user@frame.example.org",
        "https://x/../y",
    ],
)
def test_public_base_url_is_an_https_origin(service, value):
    data = service.settings.config.model_dump()
    data["public_base_url"] = value
    with pytest.raises(ValueError):
        Config.model_validate(data)


def test_nws_requests_name_this_deployment(service):
    seen = []

    def handler(request):
        seen.append(request.headers["User-Agent"])
        return httpx.Response(500)

    service.settings.config.public_base_url = "https://frame.example.org"
    user_agent = Service(service.settings).providers.user_agent
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        providers = Providers(service.store, client, user_agent=user_agent)
        with pytest.raises(httpx.HTTPError):
            providers.nws(service.settings.config.sites[0], "2026-10-21", service.clock())
    assert seen and set(seen) == {"Emviary (https://frame.example.org)"}
