"""足球数据工具 — sports-skills CLI。"""
import json
import subprocess
import sys
from typing import Optional


def _run_skill(command: list[str]) -> dict:
    """运行 sports-skills CLI 命令并返回 JSON。"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "sports_skills"] + command,
            capture_output=True,
            text=True,
            timeout=60,
            encoding="utf-8",
        )
        if result.returncode != 0:
            return {"error": result.stderr.strip() or "命令执行失败"}
        if not result.stdout.strip():
            return {"error": "无数据返回"}
        return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"error": "请求超时"}
    except json.JSONDecodeError:
        return {"error": f"JSON 解析失败: {result.stdout[:200]}"}
    except Exception as e:
        return {"error": str(e)}


def _strip_event(event: dict) -> dict:
    """精简比赛事件，只保留关键信息，删除赔率等冗余数据。"""
    competitors = []
    for c in event.get("competitors", []):
        team = c.get("team", {})
        competitors.append({
            "team_name": team.get("name", ""),
            "short_name": team.get("short_name", ""),
            "qualifier": c.get("qualifier", ""),
            "score": c.get("score", 0),
        })
    comp = event.get("competition", {})
    return {
        "id": event.get("id", ""),
        "status": event.get("status", ""),
        "start_time": event.get("start_time", ""),
        "competition": {"id": comp.get("id", ""), "name": comp.get("name", "")},
        "competitors": competitors,
        "scores": event.get("scores", {}),
        "venue": {
            "name": event.get("venue", {}).get("name", ""),
            "city": event.get("venue", {}).get("city", ""),
        },
    }


def get_daily_schedule(
    competition_ids: Optional[list[str]] = None,
    date: Optional[str] = None,
) -> dict:
    """获取今日足球赛程，可按 competition_id 列表筛选（如 ['bundesliga', 'premier-league']）。
    date 格式: YYYY-MM-DD，默认今天。
    """
    cmd = ["football", "get_daily_schedule"]
    if date:
        cmd.extend(["--date", date])

    data = _run_skill(cmd)
    if "error" in data:
        return data

    raw_events = data.get("data", {}).get("events", [])
    if competition_ids:
        raw_events = [
            e for e in raw_events
            if e.get("competition", {}).get("id") in competition_ids
        ]

    return {
        "date": data.get("data", {}).get("date", ""),
        "total": len(raw_events),
        "events": [_strip_event(e) for e in raw_events],
    }


def get_season_standings(season_id: str = "bundesliga-2025") -> dict:
    """获取联赛积分榜。season_id 如 'bundesliga-2025'"""
    return _run_skill(["football", "get_season_standings", "--season_id", season_id])


def get_player_profile(tm_player_id: str) -> dict:
    """获取球员信息（含身价）。tm_player_id 是 Transfermarkt 球员ID。"""
    return _run_skill(["football", "get_player_profile", "--tm_player_id", tm_player_id])


def get_current_season(competition_id: str) -> dict:
    """获取当前赛季信息。"""
    return _run_skill(["football", "get_current_season", "--competition_id", competition_id])


def get_team_schedule(
    team_id: str,
    competition_id: Optional[str] = None,
    season_year: Optional[str] = None,
) -> dict:
    """获取球队赛程。team_id 是 ESPN 球队ID。"""
    cmd = ["football", "get_team_schedule", "--team_id", team_id]
    if competition_id:
        cmd.extend(["--competition_id", competition_id])
    if season_year:
        cmd.extend(["--season_year", season_year])
    return _run_skill(cmd)


def search_team(query: str, competition_id: Optional[str] = None) -> dict:
    """搜索球队，返回球队 ID。"""
    cmd = ["football", "search_team", "--query", query]
    if competition_id:
        cmd.extend(["--competition_id", competition_id])
    return _run_skill(cmd)
