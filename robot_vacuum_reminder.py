import os
import sys
import smtplib
from datetime import date, datetime, timedelta, timezone
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

# =====================================================================
# 1. 基础配置
# =====================================================================
SENDER_EMAIL = "ehutgu@me.com"
RECIPIENTS = ["ehutgu@me.com", "majj@vip.sina.com"]
SMTP_SERVER = "smtp.mail.me.com"
SMTP_PORT = 587

APP_PASSWORD = os.environ.get("ICLOUD_APP_PASSWORD", "").strip()
FORCE_SEND = os.environ.get("FORCE_SEND", "false").lower() == "true"
TEST_MODE = os.environ.get("TEST_MODE", "auto").strip().lower()  # auto / prep / start

# 手动测试时，仅发给发件人自己
if FORCE_SEND:
    RECIPIENTS = [SENDER_EMAIL]

# =====================================================================
# 2. 节假日与特别出行日期配置
# =====================================================================
SPRING_FESTIVAL_DATES = {
    2026: (2, 17), 2027: (2, 6),  2028: (1, 26), 2029: (2, 13),
    2030: (2, 3),  2031: (1, 23), 2032: (2, 11), 2033: (1, 31),
    2034: (2, 19), 2035: (2, 8),  2036: (1, 28), 2037: (2, 15),
    2038: (2, 4),  2039: (1, 24), 2040: (2, 12), 2041: (2, 1),
    2042: (1, 22),
}

CNY_RETURN_OFFSET_DAYS = 5               # 春节返程启动：正月初六
SPECIAL_DEPART_DATE = date(2027, 4, 24)  # 2027年4月出行出发日
SPECIAL_RETURN_DATE = date(2027, 4, 28)  # 2027年4月出行返程日（暂定）
NY_DEPART_DATE = date(2026, 12, 31)      # 本次元旦出发日（11:00出发）
NY_RETURN_DATE = date(2027, 1, 3)        # 本次元旦返程日（星期天）

# =====================================================================
# 3. 判断当前阶段（prep=准备提醒 / start=开动提醒）
# =====================================================================
beijing_tz = timezone(timedelta(hours=8))
now_bj = datetime.now(beijing_tz)
today = now_bj.date()
weekday = today.weekday()  # 0=周一 ... 5=周六, 6=周日
print(f"当前北京时间: {now_bj.strftime('%Y-%m-%d %H:%M:%S')} (星期{weekday + 1})")

if FORCE_SEND and TEST_MODE in ("prep", "start"):
    stage = TEST_MODE
elif today == NY_DEPART_DATE and now_bj.hour < 12:
    stage = "prep"
elif today == NY_RETURN_DATE and now_bj.hour < 10:
    stage = "start"
else:
    stage = "prep" if now_bj.hour < 11 else "start"

reasons = []

if stage == "prep":
    # 本次元旦出发日（12月31日 10:00 和 10:50）
    if today == NY_DEPART_DATE:
        if (now_bj.hour == 10 and now_bj.minute >= 40) or now_bj.hour == 11:
            reasons.append("元旦出行前最后提醒（11:00出发）")
        else:
            reasons.append("元旦出行前准备（10:00）")
    if (today.month, today.day) == (4, 30):
        reasons.append("五一假期前一天")
    elif (today.month, today.day) == (9, 30):
        reasons.append("国庆假期前一天")
    if today == SPECIAL_DEPART_DATE - timedelta(days=1):
        reasons.append("2027年4月出行前一天")
    for yr in (today.year, today.year + 1):
        if yr in SPRING_FESTIVAL_DATES:
            m, d = SPRING_FESTIVAL_DATES[yr]
            if today == date(yr, m, d) - timedelta(days=1):
                reasons.append(f"{yr}年除夕（春节前一天）")
    # 常规周六、周日（跳过1月3日元旦返程日当天的10点准备提醒）
    if today != NY_RETURN_DATE:
        if weekday == 5:
            reasons.append("周六")
        elif weekday == 6:
            reasons.append("周日")
else:
    # 本次元旦返程日（1月3日星期天早上 09:00）
    if today == NY_RETURN_DATE and now_bj.hour < 10:
        reasons.append("元旦返程日（星期天早上）")
    else:
        if (today.month, today.day) == (5, 4):
            reasons.append("五一返程日（5月4日）")
        elif (today.month, today.day) == (10, 4):
            reasons.append("国庆返程日（10月4日）")
        if today == SPECIAL_RETURN_DATE:
            reasons.append("2027年4月出行返程日")
        for yr in (today.year - 1, today.year):
            if yr in SPRING_FESTIVAL_DATES:
                m, d = SPRING_FESTIVAL_DATES[yr]
                if today == date(yr, m, d) + timedelta(days=CNY_RETURN_OFFSET_DAYS):
                    reasons.append(f"{yr}年春节返程日")
        if weekday == 5:
            reasons.append("周六")
        elif weekday == 6:
            reasons.append("周日")

if not reasons and not FORCE_SEND:
    print(f"当前阶段({stage})，今天无需发送扫地机器人提醒。")
    sys.exit(0)

if not APP_PASSWORD:
    print("❌ 错误：未检测到 ICLOUD_APP_PASSWORD 密钥！")
    sys.exit(1)

# =====================================================================
# 4. 构造 HTML 提醒邮件
# =====================================================================
date_str = f"{today.year}年{today.month}月{today.day}日"
time_str = now_bj.strftime("%H:%M")
reason_text = " · ".join(reasons) if reasons else "手动测试"

if stage == "prep":
    theme_bg = "linear-gradient(135deg,#fff7ed,#fef3c7)"
    theme_border = "#fde68a"
    badge_color = "#d97706"
    badge_border = "#fcd34d"
    icon = "🧹"
    subject = f"🧹 扫地前准备提醒：{reason_text}，记得检查水箱和地面哦！"
    headline = "扫地机器人开工前准备 ✨"
    badge_text = f"{date_str} {time_str} · {reason_text}"
    subtext = "提前把水箱和地面收拾妥当，不管是中午启动，还是出门游玩返程前远程一键清扫，都能顺顺利利！"
    checklist_title = "📋 出发 / 开工前必查清单："
    checklist_items = [
        "确认清水箱已加满水，污水箱已倒空洗净",
        "收起地上的充电线、拖鞋、袜子和小杂物",
        "把需要清扫的房间门打开并固定好（防反锁）",
        "确认基站通电、Wi-Fi 在线，方便随时远程启动",
    ]
else:
    theme_bg = "linear-gradient(135deg,#e0f2fe,#eef2ff)"
    theme_border = "#dbeafe"
    badge_color = "#0284c7"
    badge_border = "#bae6fd"
    icon = "🤖"
    subject = f"🤖 居家提醒：{reason_text}，记得开扫地机器人干活啦！"
    headline = "该请扫地机器人开工啦 ✨"
    badge_text = f"{date_str} {time_str} · {reason_text}"
    subtext = "时间到啦！现在就可以打开手机 App 远程启动，或者直接按机身按键，让扫地机器人把家里打扫得干干净净～"
    checklist_title = "🚀 一键启动小提示："
    checklist_items = [
        "打开扫地机器人 App，选择「全屋清扫 / 扫拖模式」",
        "返程前远程启动，一进家门就能光脚踩干净地板",
    ]

items_html = "".join(f"<div>• {item}</div>" for item in checklist_items)

html_body = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<body style="margin:0;padding:24px;background-color:#f4f7fb;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;color:#1e293b;">
  <div style="max-width:480px;margin:0 auto;background:#ffffff;border-radius:18px;border:1px solid #e2e8f0;overflow:hidden;box-shadow:0 6px 18px rgba(15,23,42,0.06);">
    <div style="background:{theme_bg};padding:28px 20px 22px;border-bottom:1px solid {theme_border};text-align:center;">
      <div style="font-size:40px;margin-bottom:10px;">{icon}</div>
      <div style="display:inline-block;padding:4px 12px;background:#ffffff;color:{badge_color};font-size:12px;font-weight:bold;border-radius:999px;margin-bottom:10px;border:1px solid {badge_border};">
        {badge_text}
      </div>
      <h2 style="margin:0;font-size:21px;color:#0f172a;">{headline}</h2>
    </div>
    <div style="padding:24px 22px;text-align:center;">
      <p style="margin:0 0 20px;font-size:14px;line-height:1.8;color:#475569;">
        {subtext}
      </p>
      <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:14px 16px;text-align:left;font-size:13px;line-height:1.9;color:#334155;">
        <div style="font-weight:bold;color:#0f172a;margin-bottom:4px;">{checklist_title}</div>
        {items_html}
      </div>
    </div>
    <div style="padding:14px 20px;background:#f8fafc;border-top:1px solid #f1f5f9;text-align:center;font-size:12px;color:#94a3b8;">
      居家清洁小助手 · 自动定时提醒
    </div>
  </div>
</body>
</html>
"""

msg = MIMEMultipart("alternative")
msg["From"] = formataddr((str(Header("居家清洁小助手", "utf-8")), SENDER_EMAIL))
msg["To"] = ", ".join(RECIPIENTS)
msg["Subject"] = Header(subject, "utf-8")
msg.attach(MIMEText(html_body, "html", "utf-8"))

# =====================================================================
# 5. 通过苹果 iCloud SMTP 发送邮件
# =====================================================================
try:
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENTS, msg.as_string())
    print(f"✅ 邮件发送成功({stage})！收件人: {', '.join(RECIPIENTS)}")
except Exception as e:
    print(f"❌ 邮件发送失败: {e}")
    sys.exit(1)
