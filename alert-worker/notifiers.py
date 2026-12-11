"""Notification services for alerts."""
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import config


class EmailNotifier:
    """Send email notifications via SMTP."""
    
    @staticmethod
    def send(alert_data):
        """Send email alert."""
        if not config.SMTP_ENABLED or not config.SMTP_USER:
            print("⚠️  Email notifications disabled (SMTP not configured)")
            return False
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🚨 Security Alert: {alert_data['rule_name']}"
            msg['From'] = config.SMTP_FROM
            msg['To'] = ', '.join(config.SMTP_TO)
            
            # HTML content
            html_body = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .alert-box {{ 
                        border: 2px solid #d32f2f; 
                        border-radius: 5px; 
                        padding: 20px; 
                        background-color: #ffebee; 
                        margin: 20px 0;
                    }}
                    .severity-high {{ color: #d32f2f; font-weight: bold; }}
                    .severity-medium {{ color: #f57c00; font-weight: bold; }}
                    .severity-low {{ color: #fbc02d; font-weight: bold; }}
                    .detail {{ margin: 10px 0; }}
                    .label {{ font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="alert-box">
                    <h2>🚨 Security Alert</h2>
                    <div class="detail">
                        <span class="label">Rule:</span> {alert_data['rule_name']}
                    </div>
                    <div class="detail">
                        <span class="label">Severity:</span> 
                        <span class="severity-{alert_data['severity']}">{alert_data['severity'].upper()}</span>
                    </div>
                    <div class="detail">
                        <span class="label">Message:</span> {alert_data['message']}
                    </div>
                    <div class="detail">
                        <span class="label">Time:</span> {alert_data['timestamp']}
                    </div>
                    <div class="detail">
                        <span class="label">Details:</span>
                        <pre>{alert_data.get('details', 'N/A')}</pre>
                    </div>
                </div>
                <hr>
                <p style="color: #666; font-size: 12px;">
                    This is an automated alert from ELK Monitoring System.
                </p>
            </body>
            </html>
            """
            
            # Plain text fallback
            text_body = f"""
Security Alert: {alert_data['rule_name']}

Severity: {alert_data['severity'].upper()}
Message: {alert_data['message']}
Time: {alert_data['timestamp']}

Details:
{alert_data.get('details', 'N/A')}

---
This is an automated alert from ELK Monitoring System.
            """
            
            msg.attach(MIMEText(text_body, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))
            
            # Send email
            with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
                server.starttls()
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
                server.send_message(msg)
            
            print(f"✅ Email sent to {', '.join(config.SMTP_TO)}")
            return True
            
        except Exception as e:
            print(f"❌ Email sending failed: {e}")
            return False


class WebhookNotifier:
    """Send webhook notifications to Discord/Slack."""
    
    @staticmethod
    def send(alert_data):
        """Send webhook notification."""
        if not config.WEBHOOK_ENABLED or not config.WEBHOOK_URL:
            print("⚠️  Webhook notifications disabled (URL not configured)")
            return False
        
        try:
            if config.WEBHOOK_TYPE == 'discord':
                payload = WebhookNotifier._discord_payload(alert_data)
            elif config.WEBHOOK_TYPE == 'slack':
                payload = WebhookNotifier._slack_payload(alert_data)
            else:
                print(f"❌ Unknown webhook type: {config.WEBHOOK_TYPE}")
                return False
            
            response = requests.post(
                config.WEBHOOK_URL,
                json=payload,
                timeout=10
            )
            
            if response.status_code in [200, 204]:
                print(f"✅ Webhook sent to {config.WEBHOOK_TYPE}")
                return True
            else:
                print(f"❌ Webhook failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Webhook sending failed: {e}")
            return False
    
    @staticmethod
    def _discord_payload(alert_data):
        """Format Discord webhook payload."""
        # Color based on severity
        colors = {
            'high': 0xd32f2f,     # red
            'medium': 0xf57c00,   # orange
            'low': 0xfbc02d       # yellow
        }
        color = colors.get(alert_data['severity'], 0x666666)
        
        return {
            "embeds": [{
                "title": f"🚨 Security Alert: {alert_data['rule_name']}",
                "description": alert_data['message'],
                "color": color,
                "fields": [
                    {
                        "name": "Severity",
                        "value": alert_data['severity'].upper(),
                        "inline": True
                    },
                    {
                        "name": "Time",
                        "value": alert_data['timestamp'],
                        "inline": True
                    },
                    {
                        "name": "Details",
                        "value": f"```{alert_data.get('details', 'N/A')}```",
                        "inline": False
                    }
                ],
                "footer": {
                    "text": "ELK Monitoring System"
                },
                "timestamp": datetime.utcnow().isoformat()
            }]
        }
    
    @staticmethod
    def _slack_payload(alert_data):
        """Format Slack webhook payload."""
        # Color based on severity
        colors = {
            'high': 'danger',
            'medium': 'warning',
            'low': 'good'
        }
        color = colors.get(alert_data['severity'], '#666666')
        
        return {
            "attachments": [{
                "fallback": f"Security Alert: {alert_data['rule_name']}",
                "color": color,
                "title": f"🚨 {alert_data['rule_name']}",
                "text": alert_data['message'],
                "fields": [
                    {
                        "title": "Severity",
                        "value": alert_data['severity'].upper(),
                        "short": True
                    },
                    {
                        "title": "Time",
                        "value": alert_data['timestamp'],
                        "short": True
                    },
                    {
                        "title": "Details",
                        "value": f"```{alert_data.get('details', 'N/A')}```",
                        "short": False
                    }
                ],
                "footer": "ELK Monitoring System",
                "ts": int(datetime.utcnow().timestamp())
            }]
        }


class NotificationManager:
    """Manage all notification channels."""
    
    @staticmethod
    def send_alert(alert_data):
        """Send alert to all enabled channels."""
        results = {}
        
        # Send email
        if config.SMTP_ENABLED:
            results['email'] = EmailNotifier.send(alert_data)
        
        # Send webhook
        if config.WEBHOOK_ENABLED:
            results['webhook'] = WebhookNotifier.send(alert_data)
        
        return results
