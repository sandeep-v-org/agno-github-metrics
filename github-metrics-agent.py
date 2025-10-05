from agno import tools
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools          # optional web context
from dotenv import load_dotenv; load_dotenv()
import os, datetime as dt, requests
from agno.tools import Toolkit
from typing import List, Dict, Optional
GITHUB_API="https://api.github.com"
org_name = "sandeep-v-org"     # <-- set this

def _auth_headers():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN environment variable not set")
    return {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}

def _iso(dt_obj):  # ISO helper
    return dt_obj.replace(microsecond=0).isoformat() + "Z"


class GitHubTools(Toolkit):
    """
    Minimal GitHub toolkit: list repos, commits, PRs, reviews.
    Add/extend functions as you need (issues, labels, checks, etc.)
    """
    def __init__(self, org: Optional[str] = None):
        super().__init__(name="GitHubTools")
        self.org = org
        self.register(self.list_org_repos)

    def list_org_repos(self, org: Optional[str] = None, limit: int = 50) -> List[Dict]:
        org = org or self.org
        if not org: return []
        url = f"{GITHUB_API}/orgs/{org}/repos?per_page=100&type=all&sort=updated"
        out, page = [], 1
        while len(out) < limit:
            r = requests.get(f"{url}&page={page}", headers=_auth_headers(), timeout=30)
            r.raise_for_status()
            batch = r.json()
            if not batch: break
            for repo in batch:
                out.append({
                    "name": repo["name"],
                    "private": repo["private"],
                    "default_branch": repo["default_branch"],
                    "pushed_at": repo.get("pushed_at")
                })
                if len(out) >= limit: break
            page += 1
        return out
agent = Agent(
    name="EngMetricsAgent",
    role=f"You are an engineering metrics analyst for the GitHub org '{org_name}'. "
         f"Use tools for precise, up-to-date answers. Prefer tables.",
    model=OpenAIChat(id="gpt-5-nano"),
    tools=[GitHubTools(org=org_name), DuckDuckGoTools()],  # multiple tools are fine
    markdown=True,
    instructions="""
- When asked for stats (committers/PRs), call GitHubTools first.
- If the user asks for context (e.g., tech news affecting repo), use web search.
- Produce concise tables and short insights.
"""
)

if __name__ == "__main__":
    # Examples you can run:
    print(agent.run("how many files in agentic-ui-v3 repo").content)
