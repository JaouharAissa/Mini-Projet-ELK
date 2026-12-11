#!/usr/bin/env python3
"""Alert Worker - Monitor and send alerts based on configured rules."""
import time
import signal
import sys
from datetime import datetime

import config
from rules import RuleEngine
from notifiers import NotificationManager

# Force unbuffered output
import os
os.environ['PYTHONUNBUFFERED'] = '1'
sys.stdout = os.fdopen(sys.stdout.fileno(), 'w', 1)
sys.stderr = os.fdopen(sys.stderr.fileno(), 'w', 1)

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle shutdown signals."""
    global running
    print("\n⚠️  Shutting down alert worker...")
    running = False


def main():
    """Main worker loop."""
    print("🚀 Starting Alert Worker", flush=True)
    print(f"📋 Check interval: {config.CHECK_INTERVAL}s", flush=True)
    print(f"📧 Email notifications: {'enabled' if config.SMTP_ENABLED else 'disabled'}", flush=True)
    print(f"🔗 Webhook notifications: {'enabled' if config.WEBHOOK_ENABLED else 'disabled'}", flush=True)
    print("=" * 60, flush=True)
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Initialize rule engine
    rule_engine = RuleEngine()
    notification_manager = NotificationManager()
    
    check_count = 0
    
    try:
        while running:
            check_count += 1
            timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{timestamp}] Check #{check_count}")
            print("-" * 60)
            
            # Check all rules
            alerts = rule_engine.check_all_rules()
            
            if alerts:
                print(f"📢 {len(alerts)} alert(s) triggered")
                
                # Send notifications for each alert
                for alert in alerts:
                    print(f"\n🚨 Processing alert: {alert['rule_name']}")
                    print(f"   Severity: {alert['severity']}")
                    print(f"   Message: {alert['message']}")
                    
                    # Send notifications
                    results = notification_manager.send_alert(alert)
                    
                    # Log results
                    for channel, success in results.items():
                        status = "✅" if success else "❌"
                        print(f"   {status} {channel.capitalize()}: {'sent' if success else 'failed'}")
            else:
                print("✓ No alerts triggered")
            
            # Wait for next check
            if running:
                print(f"\n💤 Sleeping for {config.CHECK_INTERVAL}s...")
                time.sleep(config.CHECK_INTERVAL)
    
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n🛑 Cleaning up...")
        rule_engine.close()
        print("✅ Alert worker stopped")
        sys.exit(0)


if __name__ == '__main__':
    main()
