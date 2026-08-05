from typing import Optional
import requests


class VAPIClient:
    BASE_URL = "https://api.vapi.ai"

    def __init__(self, api_key: str, phone_number_id: str = ""):
        self.phone_number_id = phone_number_id
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {api_key}"})

    def start_call(
        self,
        to_number: str,
        system_prompt: str,
        first_message: str = "",
        assistant_id: str = "",
    ) -> dict:
        payload = {
            "type": "outboundPhoneCall",
            "phoneNumberId": self.phone_number_id,
            "customer": {"number": to_number},
        }
        # Delay first speech slightly so VAPI's trial-gate DTMF is fully processed
        # before the agent starts talking. Without this, the agent can begin speaking
        # while the trial prompt is still active and the call drops on keypress.
        _start_plan = {"waitSeconds": 2}

        # Phrases that trigger automatic call termination when the assistant says them
        _end_phrases = [
            "have a great day",
            "have a good day",
            "goodbye",
            "take care",
            "thanks for your time",
            "thank you for your time",
        ]

        if assistant_id:
            payload["assistantId"] = assistant_id
            overrides = {"startSpeakingPlan": _start_plan, "endCallPhrases": _end_phrases}
            if system_prompt:
                # VAPI's model is a discriminated union — provider + model are required
                overrides["model"] = {
                    "provider": "openai",
                    "model": "gpt-4o",
                    "messages": [{"role": "system", "content": system_prompt}],
                }
            if first_message:
                overrides["firstMessage"] = first_message
            payload["assistantOverrides"] = overrides
        else:
            payload["assistant"] = {
                "model": {
                    "provider": "openai",
                    "model": "gpt-4o",
                    "messages": [{"role": "system", "content": system_prompt}],
                },
                "voice": {"provider": "11labs", "voiceId": "Riley"},
                "firstMessage": first_message or "Hello, how can I help you today?",
                "startSpeakingPlan": _start_plan,
                "endCallPhrases": _end_phrases,
            }

        response = self.session.post(f"{self.BASE_URL}/call", json=payload)
        if not response.ok:
            try:
                detail = response.json()
            except Exception:
                detail = response.text
            raise Exception(f"VAPI {response.status_code}: {detail}")
        return response.json()

    def get_call(self, call_id: str) -> dict:
        response = self.session.get(f"{self.BASE_URL}/call/{call_id}")
        response.raise_for_status()
        return response.json()

    def get_status(self, call_id: str) -> str:
        return self.get_call(call_id)["status"]

    def get_transcript(self, call_id: str) -> Optional[str]:
        return self.get_call(call_id).get("transcript")

    def list_calls(self, limit: int = 50) -> list:
        response = self.session.get(f"{self.BASE_URL}/call", params={"limit": limit})
        response.raise_for_status()
        return response.json()

    def list_assistants(self) -> list:
        response = self.session.get(f"{self.BASE_URL}/assistant")
        response.raise_for_status()
        return response.json()
