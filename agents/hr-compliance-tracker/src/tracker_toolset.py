# Compliance Tracker Toolset
import pandas as pd
import json
import logging
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Any, Dict
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# ─── Pretty Console Helpers ──────────────────────────────────────────────────

SEPARATOR = "═" * 60
THIN_SEP  = "─" * 60

def _banner(title: str):
    """Print a prominent section banner to the console."""
    print(f"\n{SEPARATOR}")
    print(f"  {title}")
    print(f"{SEPARATOR}")

def _timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

class EmailService:
    def __init__(self):
        # Resolve the agent's internal .env path
        # In Docker, files are co-located in /app/, outside Docker they are in src/
        base_dir = os.path.dirname(os.path.abspath(__file__))
        env_path = os.path.join(base_dir, ".env")
        
        # We use dotenv_values to read specifically from this file
        from dotenv import dotenv_values
        config = dotenv_values(env_path) if os.path.exists(env_path) else {}

        # Use file values first, falling back to os.environ only if not in file
        self.smtp_email = config.get("SMTP_EMAIL") or os.getenv("SMTP_EMAIL")
        self.smtp_password = config.get("SMTP_PASSWORD") or os.getenv("SMTP_PASSWORD")
        
        # Clean up any accidental quotes in the password
        if self.smtp_password:
            self.smtp_password = self.smtp_password.strip('"\'')
            
        self.is_mock = not (self.smtp_email and self.smtp_password)
        
        if self.is_mock:
            logger.info("EmailService: No credentials found in agent's .env. Running in MOCK mode.")
        else:
            masked_email = f"{self.smtp_email[:3]}***@{self.smtp_email.split('@')[1]}" if '@' in self.smtp_email else "***"
            logger.info(f"EmailService: Configured via agent's .env for {masked_email}. SMTP mode active.")

    def send(self, to_email: str, subject: str, html_body: str) -> bool:
        """Sends an HTML email via SMTP or logs it to console if in mock mode. Always logs to terminal for debugging."""
        
        # Always print a debug summary to the console for the user to see in the terminal
        mode_label = "MOCK" if self.is_mock else "SMTP"
        _banner(f"📧  {mode_label} EMAIL ACTION")
        print(f"  Timestamp : {_timestamp()}")
        print(f"  To        : {to_email}")
        print(f"  Subject   : {subject}")
        # Strip simple HTML tags for console printing summary
        plain_preview = html_body.replace('<br>', '\n').replace('<b>', '').replace('</b>', '').replace('<i>', '').replace('</i>', '')
        print(f"  Body      : {plain_preview[:150] + '...' if len(plain_preview) > 150 else plain_preview}")
        print(f"  {THIN_SEP}")

        if self.is_mock:
            print("  NOTE: No real email was sent (SMTP credentials missing)")
            print(SEPARATOR)
            return True

        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = self.smtp_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach the HTML body
            msg.attach(MIMEText(html_body, 'html'))

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.smtp_email, self.smtp_password)
            server.send_message(msg)
            server.quit()

            print("  STATUS    : ✅ Real email delivered via SMTP server.")
            print(SEPARATOR)
            return True
        except Exception as e:
            logger.error(f"EmailService: Failed to send email to {to_email}: {e}")
            print(f"  STATUS    : ❌ SMTP DELIVERY FAILED: {e}")
            print(SEPARATOR)
            return False

# ─── Tracker Toolset ─────────────────────────────────────────────────────────

class TrackerToolset:
    def __init__(self, data_file: str | None = None):
        if data_file is None:
            # Files are co-located in /app/
            base_dir = os.path.dirname(os.path.abspath(__file__))
            data_file = os.path.join(base_dir, "mock_hr_data.csv")
        self.data_file = data_file
        self.email_service = EmailService()

    # ── Internal helpers ──────────────────────────────────────────────────

    def _get_hr_signature(self) -> str:
        return (
            "<br><br>"
            "--<br>"
            "<b>Aditya</b><br>"
            "<i>Human Resources</i><br>"
            "<a href='mailto:avkhalkar@gmail.com'>avkhalkar@gmail.com</a>"
        )

    def _load_dataframe(self) -> pd.DataFrame:
        """Load and validate the CSV file, raising clear errors on failure."""
        if not os.path.exists(self.data_file):
            raise FileNotFoundError(f"Data file not found: {self.data_file}")
        df = pd.read_csv(self.data_file)
        required_cols = {"name", "email", "manager_email", "manager_name", "training_status", "days_overdue"}
        missing = required_cols - set(df.columns)
        if missing:
            raise ValueError(f"CSV is missing required columns: {missing}")
        return df

    # ── Tools ─────────────────────────────────────────────────────────────

    def read_training_data(self) -> str:
        """Reads and returns the list of all employee training records."""
        try:
            df = self._load_dataframe()
            records = df.to_dict("records")

            _banner("📋  TRAINING DATA LOADED")
            print(f"  Timestamp : {_timestamp()}")
            print(f"  Source    : {self.data_file}")
            print(f"  Records   : {len(records)} employees")
            print(THIN_SEP)
            for i, r in enumerate(records, 1):
                status_icon = "✅" if r["training_status"] == "completed" else "⏳"
                print(f"  {i:>2}. {status_icon}  {r['name']:<20}  {r['email']:<30}  manager_name={r['manager_name']}  status={r['training_status']}  overdue={r['days_overdue']}d")
            print(SEPARATOR)

            return json.dumps(records, indent=2)
        except Exception as e:
            logger.error("read_training_data failed: %s", e)
            return json.dumps({"error": str(e)})

    def analyze_compliance(self) -> str:
        """Analyzes compliance data and returns lists of compliant and non-compliant employees."""
        try:
            df = self._load_dataframe()
            completed = df[df["training_status"] == "completed"].to_dict("records")
            pending = df[df["training_status"] == "pending"].to_dict("records")

            _banner("🔍  COMPLIANCE ANALYSIS")
            print(f"  Timestamp : {_timestamp()}")
            print(f"  ✅ Compliant     : {len(completed)} employees")
            print(f"  ⏳ Non-compliant : {len(pending)} employees")
            if pending:
                print(THIN_SEP)
                print("  Non-compliant employees:")
                for r in pending:
                    overdue_flag = " 🚨 ESCALATION NEEDED" if r["days_overdue"] > 14 else ""
                    print(f"    • {r['name']:<20}  overdue {r['days_overdue']:>3}d{overdue_flag}")
            print(SEPARATOR)

            result = {
                "compliant_employees": completed,
                "non_compliant_employees": pending,
            }
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error("analyze_compliance failed: %s", e)
            return json.dumps({"error": str(e)})

    def send_reminder(self, email: str, employee_name: str, manager_name: str, manager_email: str, severity: str = "normal") -> str:
        """Sends a reminder email to an employee. 'severity' should be 'normal' or 'severe' based on days_overdue."""
        if severity == "severe":
            subject = "URGENT ACTION REQUIRED – Mandatory Training Severely Overdue"
            html_body = f"""
            <div style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
                <p>Dear {employee_name},</p>
                <p>This is an <b>URGENT</b> reminder that your mandatory compliance training is severely overdue.</p>
                <p>Due to the prolonged delay, your manager (<b>{manager_name}</b>, <a href="mailto:{manager_email}">{manager_email}</a>) has been notified regarding this compliance failure.</p>
                <p>Please complete this training <b>immediately</b> to avoid further escalation step.</p>
                <p>Best regards,<br>The Compliance Team</p>
                {self._get_hr_signature()}
            </div>
            """
        else:
            subject = "Action Required – Complete Your Mandatory Training"
            html_body = f"""
            <div style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
                <p>Dear {employee_name},</p>
                <p>This is a friendly reminder to complete your mandatory compliance training as soon as possible.</p>
                <p>Failure to complete this requirement promptly may result in escalation to your manager.</p>
                <p>Best regards,<br>The Compliance Team</p>
                {self._get_hr_signature()}
            </div>
            """
        
        success = self.email_service.send(email, subject, html_body)
        return f"Reminder ({severity}) sent to {employee_name} ({email})" if success else f"Failed to send reminder to {employee_name}"

    def escalate_to_manager(self, employee_email: str, employee_name: str, manager_email: str, manager_name: str, days_overdue: int) -> str:
        """Sends an escalation email to a manager for an overdue employee."""
        subject = f"URGENT – Employee Training Overdue ({days_overdue} days) - Action Required"
        html_body = f"""
        <div style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
            <p>Dear {manager_name},</p>
            <p>This is to notify you that <b>{employee_name}</b> (<a href="mailto:{employee_email}">{employee_email}</a>) has not completed their mandatory compliance training and is now <b><span style="color: #d9534f;">{days_overdue} days overdue</span></b>.</p>
            <p>Continuous failure to complete compliance training poses a risk. Please follow up with {employee_name} immediately to ensure compliance.</p>
            <p>Best regards,<br>The Compliance Team</p>
            {self._get_hr_signature()}
        </div>
        """
        
        success = self.email_service.send(manager_email, subject, html_body)
        return f"Escalation sent to manager {manager_name} about {employee_name}" if success else f"Failed to send escalation to manager {manager_name}"

    def get_completion_stats(self) -> str:
        """Calculates and returns overall training completion statistics."""
        try:
            df = self._load_dataframe()
            total = len(df)
            completed_count = len(df[df["training_status"] == "completed"])
            pending_count = len(df[df["training_status"] == "pending"])
            # Threshold aligned with agent prompt: > 14 days
            escalation_threshold = 14
            escalation_count = len(df[(df["training_status"] == "pending") & (df["days_overdue"] > escalation_threshold)])
            avg_overdue = round(df[df["training_status"] == "pending"]["days_overdue"].mean(), 1) if pending_count > 0 else 0

            pct = round((completed_count / total) * 100, 1) if total > 0 else 0

            _banner("📊  COMPLIANCE COMPLETION REPORT")
            print(f"  Timestamp           : {_timestamp()}")
            print(THIN_SEP)
            print(f"  Total Employees     : {total}")
            print(f"  ✅ Completed        : {completed_count}  ({pct}%)")
            print(f"  ⏳ Pending          : {pending_count}  ({round(100 - pct, 1)}%)")
            print(f"  🚨 Need Escalation  : {escalation_count}")
            print(f"  📅 Avg Days Overdue : {avg_overdue}")
            print(THIN_SEP)

            # Simple progress bar
            bar_len = 30
            filled = int(bar_len * pct / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            print(f"  Progress: [{bar}] {pct}%")
            print(SEPARATOR)

            stats = {
                "total_employees": total,
                "completed_count": completed_count,
                "pending_count": pending_count,
                "completion_percentage": pct,
                "escalation_needed_count": escalation_count,
                "average_days_overdue": avg_overdue,
            }
            return json.dumps(stats, indent=2)
        except Exception as e:
            logger.error("get_completion_stats failed: %s", e)
            return json.dumps({"error": str(e)})

    def get_tools(self) -> list:
        """Returns the list of tools wrapped for LangChain."""
        return [
            tool(self.read_training_data),
            tool(self.analyze_compliance),
            tool(self.send_reminder),
            tool(self.escalate_to_manager),
            tool(self.get_completion_stats),
        ]
