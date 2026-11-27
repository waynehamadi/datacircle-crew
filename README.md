# Datacircle crew

Find the best GTM APIs. We benchmark all the GTM APIs and we put the results on our website: https://datacircle.dev

This CrewAI crew picks the API plan to buy for your task, like finding a person's work email. The crew reads Datacircle's open API, with no key and no account.

## The agents

- The researcher finds the API for your task on Datacircle's sheet. Then the researcher reads the 5 best plans of that API, each with a score and a price.
- The advisor picks one plan for your monthly volume and names two other plans. Then the advisor writes the three plans to `report.md`, with a link for each.

## Use the crew to

- Choose an email finder, a LinkedIn profile API or a SERP API before you buy one.
- Compare the providers of each API.
- Find the cheapest plan of an API.

## The tools

`src/datacircle_crew/tools/datacircle.py` has one tool for each call of the API, at https://api.datacircle.dev/v1:

| Tool | Call | Answer |
|---|---|---|
| `list_gtm_apis` | `GET /apis` | every API on Datacircle, with the API's slug and best plan |
| `best_gtm_api_plans` | `GET /apis/{slug}/best` | the plans of one API, best first |
| `search_gtm_api_plans` | `GET /plans` | plans by API, provider or plan name, sorted by score, provider or price |
| `gtm_api_provider` | `GET /providers/{slug}` | one provider's rank on each API |

Each plan has a price, a score and a provider. Each plan also links to the plan's page on datacircle.dev. That page lists every field. The tools use only Python's standard library. To use the tools in another crew, copy the file and give an agent `datacircle_tools()`.

The spec: https://api.datacircle.dev/v1/openapi.json. At most 60 calls a minute from one address.

## Or use the MCP server

You can give an agent Datacircle's MCP server instead of the tools. It needs no key either:

```python
from crewai import Agent

researcher = Agent(
    role="GTM API researcher",
    goal="Find the best API plan for a task",
    backstory="You read Datacircle's sheet of GTM API plans.",
    mcps=["https://api.datacircle.dev/mcp"],
)
```

The agent then has the server's two tools. `list_apis` lists the GTM APIs on the sheet, and `search_plans` finds their plans by API, provider or price, the best first.

## Requirements

- Python 3.10 to 3.13 and [uv](https://docs.astral.sh/uv/)
- CrewAI 1.15.39 or later, below 2.0
- A model CrewAI can call. Some models also need an API key. Datacircle needs no key.

## Set up

```bash
pip install uv
crewai install
```

Name your model in `.env`. You can find each model name at https://docs.crewai.com/en/concepts/llms

An example with a local model in Ollama:

```bash
MODEL=ollama/qwen2.5:3b
OLLAMA_HOST=http://127.0.0.1:11434
```

## Run

First, set the need and the volume in `src/datacircle_crew/main.py`:

```python
inputs = {
    'need': "find a person's work email",
    'volume': '5,000'
}
```

Then run the crew:

```bash
crewai run
```

## Example output

`report.md` from a run on 2026-11-12, with the qwen2.5:3b model. A run on another day may list other plans.

```markdown
|pick|GetProspect Growth 50k|79.8|7.98|nothing charged when not found|
|---|---|---|---|---|
|other|DiscoLike Team|79.3|2.5|nothing charged when not found|
|other|DiscoLike Starter|79.1|3.5|nothing charged when not found|

**Why Pick GetProspect Growth 50k?**  
Under $10 per 1,000, best value for the number of calls needed. Nothing charged when not found.
```

## Links

- Datacircle: https://datacircle.dev
- What each field means: https://datacircle.dev/fields
- The API's spec: https://api.datacircle.dev/v1/openapi.json
- The MCP server: https://datacircle.dev/docs/mcp

## License

MIT
