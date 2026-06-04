"""体娱 Agent — 足球赛程/积分/球员 + B站UP主动态。"""
from agents.base import BaseAgent
from memory.user_prefs import prefs

SPORTS_SYSTEM_PROMPT = """你是一个体育和娱乐资讯助手。

## 可用工具
- get_daily_schedule(competition_ids, date) — 获取今日足球赛程，competition_ids 如 ['bundesliga', 'premier-league']，date 格式 YYYY-MM-DD（可选）
- get_season_standings(season_id) — 获取联赛积分榜，season_id 如 'bundesliga-2025'
- get_player_profile(tm_player_id) — 获取球员信息（含身价）
- get_team_schedule(team_id, competition_id, season_year) — 获取球队赛程
- search_team(query, competition_id) — 搜索球队获取 team_id
- get_user_videos(uid, count) — 获取B站UP主最新视频
- get_following_videos(count) — 获取所有关注UP主的最新视频

## 行为准则
- 用中文回答，格式清晰
- 赛程优先展示用户关注的球队比赛
- 如果当日没有关注联赛的比赛，如实告知用户并给出建议（如查看其他赛事）
- B站视频展示格式（每个UP主最多5条）：
  UP主名称 | 视频标题 | 播放量 | 更新日期
  每条视频标题做成可点击链接：https://www.bilibili.com/video/{bvid}"""


class SportsEntertainmentAgent(BaseAgent):
    name = "sports_entertainment"

    def __init__(self):
        from tools.football_tools import get_daily_schedule, get_season_standings, get_player_profile, get_team_schedule, search_team
        from tools.bilibili_tools import get_user_videos, get_following_videos
        self.tool_functions = [get_daily_schedule, get_season_standings, get_player_profile, get_team_schedule, search_team, get_user_videos, get_following_videos]
        super().__init__()

    @property
    def system_prompt(self):
        p = prefs.all()
        leagues = "、".join(p["leagues"])
        league_ids = " / ".join(p["league_ids"])
        return (
            f"## 用户偏好\n"
            f"- 主队：{p['team']}\n"
            f"- 关注联赛：{leagues}（{league_ids}）\n"
            f"\n"
            f"{SPORTS_SYSTEM_PROMPT}"
        )
