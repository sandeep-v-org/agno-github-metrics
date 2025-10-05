import os, datetime as dt, requests
from agno.tools import Toolkit
from typing import List, Dict, Optional
GITHUB_API="https://api.github.com"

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

