      # =====================================================================
      # 1. 基础配置（发件人、收件人、清单网址）
      # =====================================================================
      SENDER_EMAIL = "ehutgu@me.com"
      RECIPIENTS = ["ehutgu@me.com", "majj@vip.sina.com"]
      CHECKLIST_URL = "https://eg20261202.github.io/MJJ-and-EG-Outing-List/"
      SMTP_SERVER = "smtp.mail.me.com"
      SMTP_PORT = 587

      APP_PASSWORD = os.environ.get("ICLOUD_APP_PASSWORD", "").strip()
      FORCE_SEND = os.environ.get("FORCE_SEND", "false").lower() == "true"

      # =====================================================================
      # 2. 精确春节（正月初一）公历日期表（2026 ~ 2042）
      # =====================================================================
      SPRING_FESTIVAL_DATES = {
          2026: (2, 17),
          2027: (2, 6),
          2028: (1, 26),
          2029: (2, 13),
          2030: (2, 3),
          2031: (1, 23),
          2032: (2, 11),
          2033: (1, 31),
          2034: (2, 19),
          2035: (2, 8),
          2036: (1, 28),
          2037: (2, 15),
          2038: (2, 4),
          2039: (1, 24),
          2040: (2, 12),
          2041: (2, 1),
          2042: (1, 22),
      }

      # =====================================================================
      # 3. 获取当前北京时间日期，并判断是否命中提醒规则
      # =====================================================================
      beijing_tz = timezone(timedelta(hours=8))
      today = datetime.now(beijing_tz).date()
      print(f"当前北京时间日期: {today.isoformat()}")

      matched_events = []

      # 规则 A：每年 5月1日（劳动节）前 3、2、1 天
      may_day = date(today.year, 5, 1)
      diff_may = (may_day - today).days
      if diff_may in (1, 2, 3):
          matched_events.append((f"{today.year}年五一假期（5月1日）", diff_may))

      # 规则 B：每年 10月1日（国庆节）前 3、2、1 天
      national_day = date(today.year, 10, 1)
      diff_nat = (national_day - today).days
      if diff_nat in (1, 2, 3):
          matched_events.append((f"{today.year}年国庆假期（10月1日）", diff_nat))

      # 规则 C：每年春节（正月初一）前 3、2、1 天
      for yr in (today.year, today.year + 1):
          if yr in SPRING_FESTIVAL_DATES:
              m, d = SPRING_FESTIVAL_DATES[yr]
              cny_date = date(yr, m, d)
              diff_cny = (cny_date - today).days
              if diff_cny in (1, 2, 3):
                  matched_events.append((f"{yr}年春节（{m}月{d}日）", diff_cny))

      # 规则 D：2027年4月24日 前 2 天（即 2027年4月22日）
      special_trip = date(2027, 4, 24)
      diff_special = (special_trip - today).days
      if diff_special == 2:
          matched_events.append(("2027年4月24日特别出行", diff_special))

      if not matched_events and not FORCE_SEND:
          print("今天不是提醒日期，无需发送邮件。")
          sys.exit(0)

      if not APP_PASSWORD:
          print("❌ 错误：未检测到 ICLOUD_APP_PASSWORD 密钥！请先在 GitHub Settings -> Secrets 中添加。")
          sys.exit(1)

      # =====================================================================
      # 4. 构造精美的 HTML 提醒邮件
      # =====================================================================
      if matched_events:
          event_name, days_left = matched_events[0]
          subject = f"🧳 出行提醒：距离【{event_name}】还有 {days_left} 天，快来勾选行李清单！"
          headline = f"距离 {event_name} 还有 {days_left} 天"
          subtext = "提前打开双人实时同步清单，把要带的东西一件件放进行李箱，别落下 U KEY 和证件哦～"
      else:
          subject = "🧳 测试成功：MJJ & EG 外出物品清单自动邮件提醒已就绪！"
          headline = "邮件自动推送测试成功 🎉"
          subtext = "这是一封手动触发的测试邮件。以后每年五一、国庆、春节前 3/2/1 天，以及 2027年4月24日前2天，系统都会准时把下方链接发给你们俩！"

      html_body = f"""
      <!DOCTYPE html>
      <html lang="zh-CN">
      <body style="margin:0;padding:24px;background-color:#faf9f6;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;color:#292524;">
        <div style="max-width:480px;margin:0 auto;background:#ffffff;border-radius:16px;border:1px solid #e7e5e4;overflow:hidden;box-shadow:0 4px 12px rgba(0,0,0,0.04);">
          <div style="background:linear-gradient(135deg,#ecfdf5,#f0fdfa);padding:24px 20px;border-bottom:1px solid #d1fae5;text-align:center;">
            <div style="font-size:36px;margin-bottom:8px;">🧳</div>
            <h2 style="margin:0;font-size:20px;color:#065f46;">{headline}</h2>
          </div>
          <div style="padding:24px 20px;text-align:center;">
            <p style="margin:0 0 22px;font-size:14px;line-height:1.7;color:#57534e;">
              {subtext}
            </p>
            <a href="{CHECKLIST_URL}"
               style="display:inline-block;padding:13px 28px;background-color:#10b981;color:#ffffff;text-decoration:none;font-weight:bold;font-size:15px;border-radius:12px;">
              👉 打开外出物品清单
            </a>
            <p style="margin:20px 0 0;font-size:12px;color:#a8a29e;word-break:break-all;">
              如果按钮无法点击，请复制网址到浏览器打开：<br/>
              <a href="{CHECKLIST_URL}" style="color:#059669;">{CHECKLIST_URL}</a>
            </p>
          </div>
          <div style="padding:14px 20px;background:#fafaf9;border-top:1px solid #f5f5f4;text-align:center;font-size:12px;color:#a8a29e;">
            MJJ & EG 专属外出清单 · 自动定时提醒
          </div>
        </div>
      </body>
      </html>
      """

      msg = MIMEMultipart("alternative")
      msg["From"] = formataddr((str(Header("外出清单小助手", "utf-8")), SENDER_EMAIL))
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
          print(f"✅ 邮件发送成功！收件人: {', '.join(RECIPIENTS)}")
      except Exception as e:
          print(f"❌ 邮件发送失败: {e}")
          sys.exit(1)
      PYEOF
