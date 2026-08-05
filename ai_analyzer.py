import json
from openai import OpenAI


def analyze_discovery_call(transcript: str, hospital_name: str, api_key: str) -> dict:
    """
    Analyze a facility-manager discovery call transcript.
    Returns: {is_person_available, person_name, person_role, summary}
    """
    client = OpenAI(api_key=api_key)

    system = (
        "You are a sales intelligence assistant. Analyze the provided phone call transcript "
        "and extract structured information about the contact at the target organization. "
        "Respond ONLY with valid JSON matching the schema exactly."
    )
    user = f"""Transcript from a call to {hospital_name}:

---
{transcript}
---

Extract the following and respond with JSON only:
{{
  "is_person_available": true | false,        // Was the target person (facility manager) confirmed to be at the facility?
  "person_name": "string or null",            // Name of the facility manager if mentioned
  "person_role": "string or null",            // Their role/title (e.g. "Facility Manager", "Director of Facilities")
  "summary": "1-2 sentence plain-English summary of what was learned on this call"
}}

Rules:
- is_person_available = true if the call confirmed the person still works there (yes response, transferred to them, or their presence confirmed)
- is_person_available = false if the person is gone, unknown, refused to confirm, or call ended without confirmation
- If no name was mentioned, return null for person_name
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        response_format={"type": "json_object"},
        temperature=0,
    )
    try:
        return json.loads(response.choices[0].message.content)
    except Exception:
        return {
            "is_person_available": False,
            "person_name": None,
            "person_role": None,
            "summary": "Analysis failed — could not parse response.",
        }


def analyze_scheduling_call(transcript: str, person_name: str, api_key: str) -> dict:
    """
    Analyze an onsite-scheduling call transcript.
    Returns: {meeting_confirmed, meeting_date, meeting_time, summary}
    """
    client = OpenAI(api_key=api_key)

    system = (
        "You are a sales intelligence assistant. Analyze the provided phone call transcript "
        "to determine whether an onsite meeting was scheduled. "
        "Respond ONLY with valid JSON matching the schema exactly."
    )
    user = f"""Transcript from a scheduling call with {person_name}:

---
{transcript}
---

Extract the following and respond with JSON only:
{{
  "meeting_confirmed": true | false,   // Was an onsite meeting date/time agreed upon?
  "meeting_date": "string or null",    // Date agreed (e.g. "Tuesday August 12" or "next Thursday")
  "meeting_time": "string or null",    // Time agreed (e.g. "2:00 PM" or "morning")
  "summary": "1-2 sentence plain-English summary of the scheduling outcome"
}}

Rules:
- meeting_confirmed = true only if both a date AND a time (or at least a date) were explicitly agreed upon
- If call ended with "I'll think about it" or no commitment, meeting_confirmed = false
- Use exact words from the transcript for date and time values
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        response_format={"type": "json_object"},
        temperature=0,
    )
    try:
        return json.loads(response.choices[0].message.content)
    except Exception:
        return {
            "meeting_confirmed": False,
            "meeting_date": None,
            "meeting_time": None,
            "summary": "Analysis failed — could not parse response.",
        }
