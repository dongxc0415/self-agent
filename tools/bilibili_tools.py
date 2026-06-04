"""B站 UP 主动态工具 — bilibili-api-python。"""
import asyncio
from bilibili_api import Credential
from bilibili_api import user as bili_user
from bilibili_api import request_settings

# 浏览器登录 Cookie，用于通过 B站风控验证
_CREDENTIAL = Credential(
    sessdata="637b2cdc%2C1795874906%2C8789a%2A61CjA7661OmTMpKJhbPdYgxLb7Z1sNdBT2nlA0KM9O3OOp36W9KrH4iuXuwq4VkkK6F1sSVk9ocEs4UTdYNlhqV3M4OTJRZjVDUGZMZ1Via1R1d1VtdlVpbDM0YjFoN0NycVM3Q1ZIN2JUcFVHdHNTV19KYkxzU0hHNGpjaFZTRU8yb20zU2pBVFhBIIEC",
    bili_jct="03b03757586157ada83ad7cef875e8e8",
    buvid3="2BE088B4-BD7F-711A-D1EE-4BCBAD92992538393infoc",
    buvid4="40D46600-A6F3-2FCB-0A92-EF3780DEB14E39040-026042812-CQ+p1IvP2vCe9OljCs7ImA%3D%3D",
    dedeuserid="2114379881",
)

# 自动生成 buvid（备用）
request_settings.set_enable_auto_buvid(True)


async def get_user_videos(uid: str, count: int = 5) -> dict:
    """获取 UP 主最新视频投稿。"""
    try:
        u = bili_user.User(uid=uid, credential=_CREDENTIAL)
        uinfo = await u.get_user_info()
        up_name = uinfo.get("name", uid)

        videos = await u.get_videos(ps=min(count, 30), pn=1)
        vlist = videos.get("list", {}).get("vlist", [])

        from datetime import datetime as dt
        results = []
        for v in vlist[:count]:
            created_ts = v.get("created", 0)
            created_str = dt.fromtimestamp(created_ts).strftime("%Y-%m-%d") if created_ts else "未知"
            results.append({
                "title": v.get("title", ""),
                "bvid": v.get("bvid", ""),
                "play": v.get("play", 0),
                "created": created_str,
                "length": v.get("length", ""),
                "description": (v.get("description", "") or "")[:150],
            })

        return {"up_name": up_name, "uid": uid, "videos": results}
    except Exception as e:
        err = str(e)
        if "412" in err:
            return {"error": "B站风控拦截(412)，Cookie 可能已过期，请重新获取"}
        return {"error": f"B站数据获取失败 (uid={uid}): {err}"}


async def get_following_videos(uids: list[str] | None = None, count: int = 5) -> dict:
    """获取所有关注UP主的最新视频。"""
    from memory.user_prefs import prefs
    target_uids = uids or prefs.get("bilibili_uids")
    if not target_uids:
        return {"error": "未配置关注的UP主"}

    results = []
    for uid in target_uids:
        r = await get_user_videos(uid, count=count)
        results.append(r)

    return {"following": results}


async def get_user_dynamics(uid: str, count: int = 5) -> dict:
    """获取 UP 主最新动态（视频+图文）。"""
    try:
        u = bili_user.User(uid=uid, credential=_CREDENTIAL)
        uinfo = await u.get_user_info()
        up_name = uinfo.get("name", uid)

        dynamics = await u.get_dynamics(1)
        items = dynamics.get("items", [])[:count]

        results = []
        for item in items:
            modules = item.get("modules", {})
            desc = modules.get("module_dynamic", {}).get("desc", {}).get("text", "")
            results.append({
                "type": item.get("type", ""),
                "text": desc[:200] if desc else "[非文本动态]",
                "timestamp": str(item.get("id_str", ""))[:10],
            })

        return {"up_name": up_name, "uid": uid, "dynamics": results}
    except Exception as e:
        err = str(e)
        if "412" in err:
            return {"error": "B站动态需要登录Cookie，可能已过期"}
        return {"error": f"B站动态获取失败 (uid={uid}): {err}"}
