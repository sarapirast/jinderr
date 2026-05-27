import os
import requests

from typing import Any, Dict, Optional

# JSEARCH FETCHER 

def fetch_jsearch(
    title: Optional[str] = None,
    location: Optional[str] = None,
    remote: Optional[bool] = None,
    date_posted: str = "week",
    page: int = 1,
    num_pages: int = 1,
) -> Dict[str, Any]:
    """
    call JSearch via RapidAPI and return the raw JSON response.
    Also saves the result to sample_data/jsearch_live.json.
    """
    api_key = os.environ.get("RAPIDAPI_KEY")
    if not api_key:
        raise RuntimeError("RAPIDAPI_KEY env var is not set")

    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }

    # query text
    query_parts = []
    if title:
        query_parts.append(title)
    if location:
        query_parts.append(f"in {location}")

    # if nothing specified
    if query_parts:
        query = " ".join(query_parts)
    else:
        query = "jobs"

    params: Dict[str, Any] = {
        "query": query,
        "page": page,
        "num_pages": num_pages,
        "date_posted": date_posted,  # 
    }

    if remote is not None:
        # API expects string "true"/"false"
        params["remote_jobs_only"] = "true" if remote else "false"

    resp = requests.get(
        "https://jsearch.p.rapidapi.com/search",
        headers=headers,
        params=params,
        timeout=15,
    )
    resp.raise_for_status()
    raw = resp.json()   

    return raw


#  USAJOBS FETCHER

def fetch_usajobs(
    title: Optional[str] = None,
    location: Optional[str] = None,
    remote: Optional[bool] = None,
    date_posted_days: int = 7,
    results_per_page: int = 25,
    page: int = 1,
) -> Dict[str, Any]:
    """
    call USAJobs search endpoint and return raw JSON
    """
    email = os.environ.get("USAJOBS_EMAIL")
    api_key = os.environ.get("USAJOBS_API_KEY")
    if not email or not api_key:
        raise RuntimeError("USAJOBS_EMAIL or USAJOBS_API_KEY env vars not set")

    headers = {
        "Host": "data.usajobs.gov",
        "User-Agent": email,
        "Authorization-Key": api_key,
    }

    # keyword if no specific title
    keyword = title or "jobs"

    params: Dict[str, Any] = {
        "Keyword": keyword,
        "ResultsPerPage": results_per_page,
        "Page": page,
        "DatePosted": max(0, min(date_posted_days, 60)),  # clamp 0–60
    }

    if location:
        params["LocationName"] = location

    if remote is not None:
        params["RemoteIndicator"] = "True" if remote else "False"

    resp = requests.get(
        "https://data.usajobs.gov/api/search",
        headers=headers,
        params=params,
        timeout=15,
    )
    resp.raise_for_status()
    raw = resp.json()  # full USAJobs

    return raw


#  GRANTS.GOV FETCHER

def fetch_grants(
    keyword: Optional[str] = None,
    rows: int = 10,
    opp_statuses: str = "forecasted|posted",
) -> Dict[str, Any]:
    """
    Call Grants.gov search2 endpoint and return raw JSON.
    Also saves to sample_data/grants_live.json.
    """
    url = "https://api.grants.gov/v1/api/search2"

    effective_keyword = keyword or "education"

    body: Dict[str, Any] = {
        "keyword": effective_keyword,
        "rows": rows,
        "oppStatuses": opp_statuses,
        # Add 'eligibilities', 'agencies', etc. if you want later
    }

    headers = {
        "Content-Type": "application/json",
    }

    resp = requests.post(
        url,
        headers=headers,
        json=body,
        timeout=15,
    )
    resp.raise_for_status()
    raw = resp.json() 

    # The matcher can decide what to do with it
    return raw
