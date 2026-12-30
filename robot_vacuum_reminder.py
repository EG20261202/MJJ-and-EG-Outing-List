import os
import sys
import smtplib
from datetime import datetime, timedelta, timezone
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

# =====================================================================
# 1. 基础配置（复用已有的 iCloud 邮箱配置）
# =====================================================================
SENDER_EMAIL = "ehutgu@me.com"
RECIPIENTS = ["ehutgu@me.com", "majj@vip.sina.com"]
SMTP_SERVER = "smtp.mail.me.com"
SMTP_PORT = 587

APP_PASSWORD = os.environ.get("ICLOUD_APP_PASSWORD", "").strip()
FORCE_SEND = os.environ.get("FORCE_SEND", "false").lower() == "true"

# 手动测试时，仅发给发件人自己，不打扰另一位
if FORCE_SEND:
    RECIPIENTS = [SENDER_EMAIL]

# =====================================================================
# 2. 获取当前北京时间，判断是否命中提醒规则
#    规则：每周六、周日，以及每年 5月4日、10月4日
# =====================================================================
beijing_tz = timezone(timedelta(hours=8))
now_bj = datetime.now(beijing_tz)
today = now_bj.date()
weekday = today.weekday()  # 0=周一 ... 5=周六, 6=周日
print(f"当前北京时间: {now_bj.strftime('%Y-%m-%d %H:%M:%S')} (星期{weekday + 1})")

reasons = []
if (today.month, today.day) == (5, 4):
    reasons.append("五一假期（5月4日）")
elif (today.month, today.day) == (10, 4):
    reasons.append("国庆假期（10月4日）")

if weekday == 5:
    reasons.append("周六")
elif weekday == 6:
    reasons.append("周日")

if not reasons and not FORCE_SEND:
    print("今天不是扫地机器人提醒日期，无需发送邮件。")
    sys.exit(0)

if not APP_PASSWORD:
    print("❌ 错误：未检测到 ICLOUD_APP_PASSWORD 密钥！")
    sys.exit(1)

# =====================================================================
# 3. 构造精美的 HTML 提醒邮件
# =====================================================================
date_str = f"{today.year}年{today.month}月{today.day}日"

if reasons:
    reason_text = " · ".join(reasons)
    subject = f"🤖 居家提醒：今天是{reason_text}，记得开扫地机器人干活啦！"
    headline = "该请扫地机器人开工啦 ✨"
    badge_text = f"{date_str} · {reason_text}"
    subtext = "中午 12 点到啦！趁着光线好，顺手把地面上的电线、拖鞋和小杂物归位，启动扫地机器人给家里做个全屋大扫除吧～"
else:
    subject = "🤖 测试成功：扫地机器人自动定时提醒已就绪！"
    headline = "扫地机器人提醒测试成功 🎉"
    badge_text = f"{date_str} · 手动测试"
    subtext = "这是一封测试邮件（仅发给您本人）。正式启用后，每周六、周日，以及每年 5月4日、10月4日 北京时间中午 12:00，系统都会准时给你们俩发提醒！"

html_body = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<body style="margin:0;padding:24px;background-color:#f4f7fb;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;color:#1e293b;">
  <div style="max-width:480px;margin:0 auto;background:#ffffff;border-radius:18px;border:1px solid #e2e8f0;overflow:hidden;box-shadow:0 6px 18px rgba(15,23,42,0.06);">
    <div style="background:linear-gradient(135deg,#e0f2fe,#eef2ff);padding:28px 20px 22px;border-bottom:1px solid #dbeafe;text-align:center;">
      <div style="font-size:40px;margin-bottom:10px;">
