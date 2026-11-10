import os
import asyncio
import httpx
import sys


async def trigger_pagerduty_incident(summary: str, severity: str = "critical", error_code: str = None):
    PAGERDUTY_ROUTING_KEY = os.getenv("PAGERDUTY_ROUTING_KEY")
    PAGERDUTY_URL = os.getenv("PAGERDUTY_URL")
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


async def call_url():
    """
    Function to call the external URL and print the response.
    Returns True if the endpoint is healthy (status 200), False otherwise.
    """
    # URL of the external API to fetch data from
    healthz_url = os.getenv("TILED_HEALTHZ_URL")
    if not healthz_url:
        raise SystemExit("TILED_HEALTHZ_URL is not set. Skipping health check.")

    try:
        print(f"Contacting Tiled health endpoint")
        async with httpx.AsyncClient() as client:
            result = await client.get(healthz_url, timeout=4)
        status_code =  result.status_code

        print(f"Status code: {status_code}")
        if status_code != 200:
            print("Calling PagerDuty.")
            try:
                await trigger_pagerduty_incident(f"URL {healthz_url} returned status code {status_code}",
                error_code=str(status_code))
            except (ValueError, httpx.RequestError) as pagerduty_error:
                print(f"PagerDuty not configured or unavailable: {pagerduty_error}")
            return False
        else:
            print("Tiled is healthy and responding correctly.")
            return True
    except httpx.RequestError as e:
        print(f"Error calling URL: {e}")
        try:
            await trigger_pagerduty_incident(f"Unable to reach Tiled health endpoint: {e}",
            error_code="request_error")
        except (ValueError, httpx.RequestError) as pagerduty_error:
            print(f"PagerDuty not configured or unavailable: {pagerduty_error}")
        return False
    except ValueError as e:
        print(f"PagerDuty not configured: {e}")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(call_url())
        sys.exit(0 if success else 1)
    except SystemExit as e:
        sys.exit(e.code)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)
