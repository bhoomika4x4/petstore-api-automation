
class APIClient:
    """Reusable client for API operations."""

    def __init__(self, session, base_url, timeout):
        self.session = session
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def get(self, endpoint, params=None):
        return self.session.get(
            f"{self.base_url}{endpoint}",
            params=params,
            timeout=self.timeout
        )

    def post(self, endpoint, json=None):
        return self.session.post(
            f"{self.base_url}{endpoint}",
            json=json,
            timeout=self.timeout
        )

    def put(self, endpoint, json=None):
        return self.session.put(
            f"{self.base_url}{endpoint}",
            json=json,
            timeout=self.timeout
        )

    def delete(self, endpoint):
        return self.session.delete(
            f"{self.base_url}{endpoint}",
            timeout=self.timeout
        )

    def upload_file(self, endpoint, file=None):
        """Upload a file as raw binary data."""

        return self.session.post(
            f"{self.base_url}{endpoint}",
            data=file,
            headers={
                "Content-Type": "application/octet-stream"
            },
            timeout=self.timeout
        )
