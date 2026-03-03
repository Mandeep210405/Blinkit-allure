import os
import subprocess
import shutil
import json
import smtplib
from email.message import EmailMessage
from datetime import datetime

# ALLURE_CMD = r"C:\allure-2.37.0\bin\allure.bat"


def main():

    base = "Results_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    result_path = os.path.join("Results", base)
    os.makedirs(result_path, exist_ok=True)

    allure_result_dir = os.path.join(result_path, "allure-results")
    allure_report_dir = os.path.join(result_path, "allure-report")

    print("Running pytest...")
    pytest_result = subprocess.run(
        ["pytest", "tests/", "--alluredir", allure_result_dir, "-v"]
    )

    print(f"Pytest Exit Code: {pytest_result.returncode}")

    if pytest_result.returncode == 5:
        print("❌ No tests were collected. Check that test file/class/method names start with 'test_' or 'Test'.")
        return
    
    print("Generating Allure Report...")


    allure_run = subprocess.run([
        'Allure',
        "generate",
        allure_result_dir,
        "-o",
        allure_report_dir,
        "--clean"
    ],shell=True)

    if allure_run.returncode != 0:
        print("❌ Allure report generation failed.")
    else:
        print("✅ Allure report generated.")

    summary = extract_allure_summary(allure_report_dir)
    print(f"\n📊 Summary: {summary}")

    zip_file = shutil.make_archive(result_path, 'zip', result_path)
    print(f"✅ Zipped results to: {zip_file}")


    send_email(zip_file, summary)

    print("✅ Execution Completed")


def extract_allure_summary(report_path):

    summary_file = os.path.join(report_path, "widgets", "summary.json")

    if not os.path.exists(summary_file):
        print("⚠ summary.json not found")
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "duration": 0
        }

    try:
        with open(summary_file, "r") as f:
            data = json.load(f)

        stat = data.get("statistic", {})
        time_data = data.get("time", {})

        return {
            "total": stat.get("total", 0),
            "passed": stat.get("passed", 0),
            "failed": stat.get("failed", 0),
            "skipped": stat.get("skipped", 0),
            "duration": round(time_data.get("duration", 0) / 1000, 2)
        }

    except Exception as e:
        print("Error reading summary:", e)
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "duration": 0
        }


def send_email(zip_path, summary):

    try:
        with open("email_config.json", "r") as file:
            config = json.load(file)

        smtp_server = config["smtp"]["server"]
        smtp_port = config["smtp"]["port"]

        sender_email = config["email"]["from"]
        app_password = config["email"]["app_password"]

        to_list = config["recipients"]["to"]
        cc_list = config["recipients"]["cc"]

        base_subject = config["mail_content"]["subject"]

        subject = f"{base_subject} | Passed: {summary['passed']} | Failed: {summary['failed']}"

        html_body = f"""
        <html>
        <body>
            <h2>Automation Execution Report</h2>
            <table border="1" cellpadding="8" cellspacing="0">
                <tr>
                    <th>Total</th>
                    <th>Passed</th>
                    <th>Failed</th>
                    <th>Skipped</th>
                    <th>Duration (sec)</th>
                </tr>
                <tr>
                    <td>{summary['total']}</td>
                    <td style="color:green;">{summary['passed']}</td>
                    <td style="color:red;">{summary['failed']}</td>
                    <td>{summary['skipped']}</td>
                    <td>{summary['duration']}</td>
                </tr>
            </table>
            <br>
            <p>Allure detailed report is attached in the ZIP file.</p>
        </body>
        </html>
        """

        msg = EmailMessage()
        msg["From"] = sender_email
        msg["To"] = ", ".join(to_list)
        msg["Cc"] = ", ".join(cc_list)
        msg["Subject"] = subject

        msg.set_content("View in HTML format.")
        msg.add_alternative(html_body, subtype="html")

        with open(zip_path, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="zip",
                filename=os.path.basename(zip_path)
            )

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)

        print("✅ Mail Sent Successfully")

    except FileNotFoundError:
        print("⚠ email_config.json not found — skipping email.")

    except Exception as e:
        print("❌ Email Sending Failed")
        print("Error:", e)


if __name__ == "__main__":
    main()
