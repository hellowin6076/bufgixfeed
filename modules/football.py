import requests
from datetime import datetime, timezone, timedelta
from logger import get_send_logger

KST = timezone(timedelta(hours=9))

LEAGUES = [
    ("eng.1", "EPL", False),
    ("uefa.champions", "UCL", True),
    ("eng.fa", "FA컵", True),
    ("eng.league_cup", "리그컵", True),
]

async def send_football_preview(bot, chat_id):
    now_kst = datetime.now(KST)
    start = now_kst.replace(hour=15, minute=0, second=0, microsecond=0)
    end = start + timedelta(hours=24)

    liverpool_lines = []
    other_lines = []

    for league_id, league_name, liverpool_only in LEAGUES:
        url = f'https://site.api.espn.com/apis/site/v2/sports/soccer/{league_id}/scoreboard'
        try:
            res = requests.get(url, timeout=10).json()
        except Exception as e:
            get_send_logger().warning(f"[football] {league_name} API 실패: {e}")
            continue

        for event in res.get('events', []):
            name = event['name']
            is_liverpool = 'Liverpool' in name

            if liverpool_only and not is_liverpool:
                continue

            utc_time = datetime.strptime(event['date'], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
            kst_time = utc_time.astimezone(KST)
            if not (start <= kst_time < end):
                continue

            kst_str = kst_time.strftime("%m/%d %H:%M")
            status = event['status']['type']['description']
            line = f"{'🔴' if is_liverpool else '⚪'} [{league_name}] {name}\n   🕐 {kst_str} KST | {status}"

            if is_liverpool:
                liverpool_lines.append(line)
            else:
                other_lines.append(line)

    if not liverpool_lines and not other_lines:
        return

    message = "⚽ *오늘의 축구*\n"
    message += "━━━━━━━━━━━━━━━\n"

    if liverpool_lines:
        message += "🔴 *리버풀*\n"
        for line in liverpool_lines:
            message += line + "\n\n"

    if other_lines:
        message += "⚪ *EPL 전체*\n"
        for line in other_lines:
            message += line + "\n\n"

    get_send_logger().info(f"\n{message}")
    await bot.send_message(chat_id=chat_id, text=message, parse_mode="Markdown")
