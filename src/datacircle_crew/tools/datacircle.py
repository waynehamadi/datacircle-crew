"""CrewAI tools for the open Datacircle API: find the best GTM APIs. https://datacircle.dev

No key, no account. The calls: https://api.datacircle.dev/v1/openapi.json
"""
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Literal, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

BASE_URL = "https://api.datacircle.dev/v1"
USER_AGENT = "datacircle-crew/0.1.0"

# The keys each plan keeps in a tool's answer. The plan's page (page) has the rest.
PLAN_KEYS = (
    "rank", "provider", "plan", "score", "perThousand", "notFoundPerThousand",
    "billing", "pay", "currency", "units", "unit", "strengths", "latencyMs",
    "page", "pricingPage", "docs",
)


def _get(path: str, **params) -> dict | list:
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    url = f"{BASE_URL}{path}" + (f"?{query}" if query else "")
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        # The API says what it takes (an unknown slug lists the slugs): the agent reads it.
        body = error.read().decode("utf-8", "replace")
        try:
            return json.loads(body)
        except ValueError:
            return {"error": f"HTTP {error.code}", "body": body[:500]}


def _brief(plan: dict) -> dict:
    return {key: plan[key] for key in PLAN_KEYS if plan.get(key) is not None}


def _dump(answer) -> str:
    return json.dumps(answer, ensure_ascii=False, separators=(",", ":"))


class ListApisInput(BaseModel):
    query: Optional[str] = Field(
        None, description="Words of the API's name or slug, like 'email' or 'linkedin profile': the APIs that hold the most of them come first. Every API when left out."
    )


class DatacircleListApisTool(BaseTool):
    name: str = "list_gtm_apis"
    description: str = (
        "Lists the GTM APIs on Datacircle's sheet, each with its slug, how many plans and providers it has, "
        "its best plan (provider, plan, score out of 100, $ per 1,000) and its best page. "
        "Call it first to find an API's slug."
    )
    args_schema: Type[BaseModel] = ListApisInput

    def _run(self, query: Optional[str] = None) -> str:
        apis = _get("/apis")
        if isinstance(apis, dict):
            return _dump(apis)
        words = (query or "").lower().split()
        held = [(sum(w in f"{a['api']} {a['slug']}".lower() for w in words), a) for a in apis]
        found = [a for count, a in sorted(held, key=lambda h: -h[0]) if count or not words]
        return _dump([{key: a.get(key) for key in ("api", "slug", "plans", "providers", "best", "bestPage")} for a in found])


class BestPlansInput(BaseModel):
    slug: str = Field(..., description="The API's slug, as list_gtm_apis gives it, like 'email-finder'.")
    limit: int = Field(5, ge=1, le=50, description="How many plans to give, 1 to 50.")


class DatacircleBestPlansTool(BaseTool):
    name: str = "best_gtm_api_plans"
    description: str = (
        "Gives an API's plans best first by their score out of 100 on Datacircle's benchmark, each with its rank, "
        "provider, plan, $ per 1,000, what it charges when it finds nothing and its page on datacircle.dev."
    )
    args_schema: Type[BaseModel] = BestPlansInput

    def _run(self, slug: str, limit: int = 5) -> str:
        answer = _get(f"/apis/{urllib.parse.quote(slug)}/best", limit=limit)
        if "plans" in answer:
            answer["plans"] = [_brief(p) for p in answer["plans"]]
        return _dump(answer)


class SearchPlansInput(BaseModel):
    api: Optional[str] = Field(None, description="The API, its name or its slug as list_gtm_apis gives them. Every API when left out.")
    query: Optional[str] = Field(None, description="Words that must all appear in the provider's or plan's name.")
    sort: Literal["score", "provider", "price"] = Field(
        "score", description="score: best first. provider: A to Z. price: $ per 1,000, lowest first."
    )
    limit: int = Field(10, ge=1, le=50, description="How many plans to give, 1 to 50.")
    offset: int = Field(0, ge=0, description="How many found plans to skip first.")


class DatacircleSearchPlansTool(BaseTool):
    name: str = "search_gtm_api_plans"
    description: str = (
        "Searches every plan on Datacircle's sheet, or one API's, by provider or plan name, "
        "sorted by score, provider or price. total counts every plan found."
    )
    args_schema: Type[BaseModel] = SearchPlansInput

    def _run(self, api: Optional[str] = None, query: Optional[str] = None, sort: str = "score", limit: int = 10, offset: int = 0) -> str:
        answer = _get("/plans", api=api, query=query, sort=sort, limit=limit, offset=offset)
        if "plans" in answer:
            answer["plans"] = [{"api": p.get("api"), **_brief(p)} for p in answer["plans"]]
        return _dump(answer)


class ProviderInput(BaseModel):
    slug: str = Field(..., description="The provider's slug: its name in lowercase letters and digits, the rest a hyphen, like 'bright-data'.")


class DatacircleProviderTool(BaseTool):
    name: str = "gtm_api_provider"
    description: str = (
        "Gives each API one provider sells, its rank on each on Datacircle's benchmark, "
        "how many plans it has there and its best plan."
    )
    args_schema: Type[BaseModel] = ProviderInput

    def _run(self, slug: str) -> str:
        answer = _get(f"/providers/{urllib.parse.quote(slug)}")
        for api in answer.get("apis", []):
            plans = api.pop("plans", [])
            api["plans"] = len(plans)
            api["best"] = _brief(min(plans, key=lambda p: p.get("rank") or 10**9)) if plans else None
        return _dump(answer)


def datacircle_tools() -> list[BaseTool]:
    """The four tools, one for each call of the API."""
    return [DatacircleListApisTool(), DatacircleBestPlansTool(), DatacircleSearchPlansTool(), DatacircleProviderTool()]
