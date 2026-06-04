"""用户偏好存储 — JSON 文件持久化，运行时注入 prompt。"""
import json
import os

_PREFS_FILE = os.path.join(os.path.dirname(__file__), "user_prefs.json")

_DEFAULTS = {
    "city": "长沙",
    "city_adcode": "430100",
    "watchlist": ["000100"],
    "funds": ["018043", "164212", "016664"],
    "leagues": ["德甲", "英超", "西甲"],
    "league_ids": ["bundesliga", "premier-league", "la-liga"],
    "team": "拜仁慕尼黑",
    "bilibili_uids": ["946974", "8599153", "2229752", "1591295479", "1500156660"],
    "arxiv_queries": ["agent", "large language model"],
}


class UserPreferences:
    """单例偏好存储。首次访问从 JSON 加载，未持久化则用默认值。"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaded = False
        return cls._instance

    def _ensure_loaded(self):
        if self._loaded:
            return
        if os.path.exists(_PREFS_FILE):
            with open(_PREFS_FILE, "r", encoding="utf-8") as f:
                stored = json.load(f)
            # 只取 _DEFAULTS 里有的 key，防止写入脏数据
            self._data = {k: stored.get(k, v) for k, v in _DEFAULTS.items()}
        else:
            self._data = dict(_DEFAULTS)
        self._loaded = True

    def get(self, key: str):
        self._ensure_loaded()
        return self._data.get(key)

    def all(self) -> dict:
        self._ensure_loaded()
        return dict(self._data)

    def update(self, **kwargs):
        """更新偏好并持久化。只接受已知 key。"""
        self._ensure_loaded()
        for k, v in kwargs.items():
            if k in _DEFAULTS:
                self._data[k] = v
        self._save()

    def reset(self):
        """恢复默认值。"""
        self._data = dict(_DEFAULTS)
        self._save()

    def _save(self):
        with open(_PREFS_FILE, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)


# 模块级快捷入口
prefs = UserPreferences()
