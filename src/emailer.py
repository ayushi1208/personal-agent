"""
Email sender using Gmail SMTP.
Builds and sends an HTML digest email.
"""
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List


def _build_article_cards(articles: List[dict]) -> str:
    """Render each article as an HTML card."""
    cards = []
    for article in articles:
        title = article.get("title", "")
        url = article.get("url", "#")
        source = article.get("source", "")
        highlight = article.get("highlight", "")

        cards.append(f"""
        <div style="margin-bottom:24px;padding:16px 20px;background:#f8f9fa;
                    border-left:4px solid #4285f4;border-radius:6px;">
            <h3 style="margin:0 0 8px 0;font-size:16px;line-height:1.4;">
                <a href="{url}" style="color:#1a0dab;text-decoration:none;">{title}</a>
            </h3>
            <p style="margin:0 0 10px 0;color:#444;font-size:14px;line-height:1.6;">
                {highlight}
            </p>
            <span style="font-size:12px;color:#888;">Source: {source}</span>
            &nbsp;&nbsp;
            <a href="{url}" style="font-size:12px;color:#4285f4;text-decoration:none;">
                Read more &rarr;
            </a>
        </div>""")
    return "\n".join(cards)


def build_html_email(digest: dict) -> str:
    """
    Render the full HTML email from a digest dict.

    Args:
        digest: Dict with "overall_summary" and "articles" keys.

    Returns:
        HTML string ready to be sent as an email body.
    """
    date_str = datetime.now().strftime("%B %d, %Y")
    overall_summary = digest.get("overall_summary", "")
    articles = digest.get("articles", [])
    article_count = len(articles)
    article_cards = _build_article_cards(articles)

    return f"""\
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f0f2f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f0f2f5;padding:24px 0;">
    <tr><td align="center">
      <table width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%;background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.08);">

        <!-- Header -->
        <tr>
          <td style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:36px 40px;">
            <h1 style="color:#fff;margin:0 0 6px 0;font-size:28px;letter-spacing:-0.5px;">
              AI News Digest
            </h1>
            <p style="color:rgba(255,255,255,0.85);margin:0;font-size:15px;">
              {date_str} &middot; {article_count} stories
            </p>
          </td>
        </tr>

        <!-- Overview box -->
        <tr>
          <td style="padding:28px 40px 0 40px;">
            <div style="background:#e8f0fe;padding:20px 24px;border-radius:8px;">
              <h2 style="margin:0 0 10px 0;font-size:15px;color:#1a73e8;text-transform:uppercase;
                          letter-spacing:0.5px;">Today's Overview</h2>
              <p style="margin:0;line-height:1.7;color:#333;font-size:15px;">
                {overall_summary}
              </p>
            </div>
          </td>
        </tr>

        <!-- Stories -->
        <tr>
          <td style="padding:28px 40px 8px 40px;">
            <h2 style="margin:0 0 20px 0;font-size:20px;color:#111;
                        border-bottom:2px solid #eee;padding-bottom:12px;">
              Top Stories
            </h2>
            {article_cards}
          </td>
        </tr>

        <!-- Footer -->
        <tr>
          <td style="padding:24px 40px 32px 40px;border-top:1px solid #eee;text-align:center;
                      color:#aaa;font-size:12px;line-height:1.8;">
            <p style="margin:0;">AI News Digest &middot; Powered by Google Gemini &amp; RSS Feeds</p>
            <p style="margin:4px 0 0 0;">
              Sources: Google News &middot; ArXiv &middot; Hugging Face &middot;
              MIT Tech Review &middot; The Verge &middot; VentureBeat
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>
</body>
</html>"""


def send_email(digest: dict) -> None:
    """
    Send the HTML digest email via Gmail SMTP (SSL on port 465).

    Required environment variables:
        EMAIL_SENDER    — Gmail address used to send the email.
        EMAIL_PASSWORD  — Gmail App Password (not your account password).
        EMAIL_RECIPIENT — Destination email (defaults to EMAIL_SENDER if unset).

    Args:
        digest: Dict with "overall_summary" and "articles" keys.
    """
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    recipient = os.getenv("EMAIL_RECIPIENT") or sender

    if not sender or not password:
        raise ValueError(
            "EMAIL_SENDER and EMAIL_PASSWORD must be set in your .env file.\n"
            "Use a Gmail App Password — see: https://myaccount.google.com/apppasswords"
        )

    date_str = datetime.now().strftime("%B %d, %Y")
    subject = f"AI News Digest — {date_str}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient

    html_body = build_html_email(digest)
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, recipient, msg.as_string())

    print(f"  Email sent to {recipient}")
