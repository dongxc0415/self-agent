import os
from dotenv import load_dotenv

load_dotenv()

# LLM
LLM_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
LLM_BASE_URL = "https://api.deepseek.com"
LLM_MODEL = "deepseek-chat"

# 高德天气
AMAP_API_KEY = os.getenv("AMAP_API_KEY", "")

# 用户偏好（默认值，会从 ChromaDB 读取覆盖）
DEFAULT_CITY = "长沙"
DEFAULT_CITY_ADCODE = "430100"
DEFAULT_WATCHLIST = []       # 自选股列表
DEFAULT_FUNDS = ["018043", "164212", "016664"]  # 天弘基金持仓
DEFAULT_LEAGUES = ["德甲", "英超", "西甲"]
DEFAULT_LEAGUE_IDS = ["bundesliga", "premier-league", "la-liga"]
DEFAULT_TEAM = "拜仁慕尼黑"
DEFAULT_BILIBILI_UIDS = ["946974", "8599153", "2229752", "1591295479", "1500156660"]
DEFAULT_ARXIV_QUERIES = ["agent", "large language model"]
