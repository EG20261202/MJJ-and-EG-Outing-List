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
      <div style="font-size:40px;margin-bottom:10px;">🤖</div>
      <div style="display:inline-block;padding:4px 12px;background:#ffffff;color:#0284c7;font-size:12px;font-weight:bold;border-radius:999px;margin-bottom:10px;border:1px solid #bae6fd;">
        {badge_text}
      </div>
      <h2 style="margin:0;font-size:21px;color:#0f172a;">{headline}</h2>
    </div>
    <div style="padding:24px 22px;text-align:center;">
      <p style="margin:0 0 20px;font-size:14px;line-height:1.8;color:#475569;">
        {subtext}
      </p>
      <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:14px 16px;text-align:left;font-size:13px;line-height:1.9;color:#334155;">
        <div style="font-weight:bold;color:#0f172a;margin-bottom:4px;">🧹 开工前小检查：</div>
        <div>• 确认清水箱有水 / 污水箱已清空</div>
        <div>• 收起地上的充电线、袜子或地垫边角</div>
        <div>• 打开 App 或按下机身按键启动清扫</div>
      </div>
    </div>
    <div style="padding:14px 20px;background:#f8fafc;border-top:1px solid #f1f5f9;text-align:center;font-size:12px;color:#94a3b8;">
      居家小助手 · 每周六日 &amp; 5/4、10/4 中午 12:00 自动提醒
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
# 4. 通过苹果 iCloud SMTP 发送邮件
# =====================================================================
try:
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENTS, msg.as_string())
    print(f"✅ 邮件发送成功！收件人: {', '.join(RECIPIENTS)}")
except Exception as e:
    print(f"❌ 邮件发送失败: {e}")
    sys.exit(1)
