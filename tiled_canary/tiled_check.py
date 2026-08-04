import os
import asyncio
import httpx
import subprocess

# URL of the external API to fetch data from
URL = "https://tiled.nsls2.bnl.gov/healthz"


async def trigger_pagerduty_incident(summary: str, severity: str = "critical", error_code: str = None):
    PAGERDUTY_ROUTING_KEY = os.getenv("PAGERDUTY_ROUTING_KEY")
    PAGERDUTY_URL = os.getenv("PAGERDUTY_URL")
    print(f"Getting url from env: {PAGERDUTY_URL}")
    if PAGERDUTY_ROUTING_KEY is not None and PAGERDUTY_URL is not None:
        payload = {
            "routing_key": PAGERDUTY_ROUTING_KEY,
            "event_action": "trigger",
            "payload": {
                "summary": summary,
                "source": "canary-app",
                "severity": severity,
                "component": "tiled",
                "custom_details": {
                    "error_code": error_code
                }
            }
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(PAGERDUTY_URL, json=payload)
            return response.status_code
    else:
        raise ValueError("PagerDuty routing key or URL not set. Skipping incident trigger.")


def call_url():
    """
    Function to call the external URL and print the response.
    """
    try:
        # Call the external API using subprocess
        result = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", URL],
        check=True,
        capture_output=True,
        text=True)
        
        # Print the HTTP status code
        status_code = result.stdout.strip()
        print(f"Status code: {status_code}")
        if status_code == "200":
            asyncio.run(trigger_pagerduty_incident(f"URL {URL} returned status code {status_code}", error_code=status_code))
    except subprocess.CalledProcessError as e:
        print(f"Error calling URL: {e}")


if __name__ == "__main__":
    call_url()
