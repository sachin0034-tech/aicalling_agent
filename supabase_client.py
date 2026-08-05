import requests


class SupabaseClient:
    def __init__(self, url: str, key: str):
        self.base = url.rstrip("/") + "/rest/v1"
        self.headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    def insert_call_record(self, record: dict) -> dict:
        r = requests.post(f"{self.base}/call_records", json=record, headers=self.headers)
        if not r.ok:
            raise Exception(f"Supabase insert failed {r.status_code}: {r.text}")
        rows = r.json()
        return rows[0] if rows else {}

    def update_call_record(self, record_id: str, updates: dict) -> dict:
        headers = {**self.headers, "Prefer": "return=representation"}
        r = requests.patch(
            f"{self.base}/call_records",
            json=updates,
            headers=headers,
            params={"id": f"eq.{record_id}"},
        )
        if not r.ok:
            raise Exception(f"Supabase update failed {r.status_code}: {r.text}")
        rows = r.json()
        return rows[0] if rows else {}

    def list_call_records(self, limit: int = 100) -> list:
        r = requests.get(
            f"{self.base}/call_records",
            headers=self.headers,
            params={"order": "created_at.desc", "limit": limit},
        )
        if not r.ok:
            raise Exception(f"Supabase list failed {r.status_code}: {r.text}")
        return r.json()

    def get_by_vapi_call_id(self, vapi_call_id: str) -> dict:
        r = requests.get(
            f"{self.base}/call_records",
            headers=self.headers,
            params={"vapi_call_id": f"eq.{vapi_call_id}", "limit": 1},
        )
        if not r.ok:
            raise Exception(f"Supabase get failed {r.status_code}: {r.text}")
        rows = r.json()
        return rows[0] if rows else {}
