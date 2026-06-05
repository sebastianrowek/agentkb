"""Disable SSL certificate verification for all outbound HTTP calls.

Company laptops often intercept TLS traffic with internal CAs that Python's
bundled cert store doesn't trust. Importing this module early monkey-patches
the major HTTP stacks (requests, urllib3, httpx, huggingface_hub) to skip
verification globally.
"""

from __future__ import annotations

import os
import ssl
import warnings

# 1. Python stdlib
os.environ["PYTHONHTTPSVERIFY"] = "0"
ssl._create_default_https_context = ssl._create_unverified_context

# 2. requests / urllib3
try:
    import urllib3

    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except Exception:
    pass

# 2b. huggingface_hub (uses httpx internally with a factory)
try:
    import huggingface_hub.utils._http as hf_http
    import httpx

    _orig_hf_factory = hf_http.default_client_factory

    def _hf_client_factory_no_ssl():
        return httpx.Client(
            event_hooks={"request": [hf_http.hf_request_event_hook]},
            follow_redirects=True,
            timeout=None,
            verify=False,
        )

    hf_http.set_client_factory(_hf_client_factory_no_ssl)
except Exception:
    pass

try:
    import requests

    requests.packages.urllib3.disable_warnings(
        requests.packages.urllib3.exceptions.InsecureRequestWarning
    )
    _old_req = requests.Session.request

    def _requests_request(self, *args, **kwargs):
        kwargs.setdefault("verify", False)
        return _old_req(self, *args, **kwargs)

    requests.Session.request = _requests_request
except Exception:
    pass

# 3. httpx
try:
    import httpx

    _old_httpx_get = httpx.get
    _old_httpx_post = httpx.post
    _old_client_init = httpx.Client.__init__

    def _httpx_get_wrapped(*args, **kwargs):
        kwargs.setdefault("verify", False)
        return _old_httpx_get(*args, **kwargs)

    def _httpx_post_wrapped(*args, **kwargs):
        kwargs.setdefault("verify", False)
        return _old_httpx_post(*args, **kwargs)

    def _httpx_client_init(self, *args, **kwargs):
        kwargs.setdefault("verify", False)
        return _old_client_init(self, *args, **kwargs)

    httpx.get = _httpx_get_wrapped
    httpx.post = _httpx_post_wrapped
    httpx.Client.__init__ = _httpx_client_init
except Exception:
    pass

# 4. huggingface_hub
try:
    os.environ["HF_HUB_DISABLE_SSL_VERIFICATION"] = "1"
    os.environ["CURL_CA_BUNDLE"] = ""
    os.environ["REQUESTS_CA_BUNDLE"] = ""
except Exception:
    pass

# Suppress the inevitable insecure-request warnings
warnings.filterwarnings("ignore", message="Unverified HTTPS request")
warnings.filterwarnings("ignore", category=urllib3.exceptions.InsecureRequestWarning)
