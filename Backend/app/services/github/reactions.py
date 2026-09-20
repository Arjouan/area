from fastapi import Request
import httpx
from sqlalchemy.orm import Session
from app.models.users import User


async def create_issue(db: Session, config: dict, action_payload: dict | None, current_user: User):
    try:
        repo_owner = config.get("owner") or config.get("repo_owner")
        repo_name = config.get("repo") or config.get("repo_name")
        title = config.get("title") or config.get("issue_title")
        body = config.get("body") or config.get("issue_body")
        
        if not all([repo_owner, repo_name, title, body]):
            raise ValueError(f"Missing required fields. Config: {config}")
    except Exception as e:
        print(f"[ERROR] Issue configuration error: {e}")
        raise ValueError(f"Wrong issue configuration: {e}")
    
    repo = f"https://api.github.com/repos/{repo_owner}/{repo_name}"
    
    if not current_user.github_user_token:
        print(f"[ERROR] User {current_user.email} has no GitHub token")
        return {"error": "unable to connect to github"}
    
    github_token = current_user.github_user_token
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github+json"
    }
    data = {"title": title, "body": body}
    
    print(f"[DEBUG] Creating issue in {repo_owner}/{repo_name}: {title}")
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{repo}/issues",
            headers=headers,
            json=data
        )
        print(f"[DEBUG] GitHub API response status: {r.status_code}")
        print(f"[DEBUG] GitHub API response: {r.json()}")
    return r.json()

import base64

async def update_file(db: Session, config: dict, action_payload: dict | None, current_user: User):
    owner = config.get("owner")
    repo = config.get("repo")
    path = config.get("path")
    message = config.get("message", "Update file via automation")
    content = config.get("content")
    branch = config.get("branch", "main")

    token = current_user.github_user_token
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json"
    }

    async with httpx.AsyncClient() as client:
        get_file = await client.get(f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={branch}", headers=headers)
        file_data = get_file.json()
        sha = file_data["sha"]

        encoded_content = base64.b64encode(content.encode()).decode()

        data = {
            "message": message,
            "content": encoded_content,
            "sha": sha,
            "branch": branch
        }

        r = await client.put(f"https://api.github.com/repos/{owner}/{repo}/contents/{path}", headers=headers, json=data)
        return r.json()

async def watch_repository(db: Session, config: dict, action_payload: dict | None, current_user: User):
    owner = config.get("owner")
    repo = config.get("repo")

    headers = {
        "Authorization": f"token {current_user.github_user_token}",
        "Accept": "application/vnd.github+json"
    }

    async with httpx.AsyncClient() as client:
        r = await client.put(
            f"https://api.github.com/repos/{owner}/{repo}/subscription",
            headers=headers,
            json={"subscribed": True}
        )
        return r.json()

async def create_branch(db: Session, config: dict, action_payload: dict | None, current_user: User):
    owner = config.get("owner")
    repo = config.get("repo")
    new_branch = config.get("branch")
    from_branch = config.get("from_branch", "main")

    token = current_user.github_user_token
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json"
    }

    async with httpx.AsyncClient() as client:
        ref = await client.get(f"https://api.github.com/repos/{owner}/{repo}/git/refs/heads/{from_branch}", headers=headers)
        sha = ref.json()["object"]["sha"]

        data = {"ref": f"refs/heads/{new_branch}", "sha": sha}
        r = await client.post(f"https://api.github.com/repos/{owner}/{repo}/git/refs", headers=headers, json=data)
        return r.json()