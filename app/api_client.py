import requests

class BackendClient:
    def __init__(self, api_url: str):
        self.api_url = api_url

    def send_people_count(self, payload: dict):
        response = requests.post(self.api_url, json=payload, timeout=10)
        response.raise_for_status()
        return response.json()