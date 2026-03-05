import smtplib
from email.mime.text import MIMEText
from email.header import Header
import os
from dotenv import load_dotenv

load_dotenv()

def send_registration_email(to_email, full_name):
    if not to_email:
        return

    sender = os.getenv('MAIL_USERNAME')
    password = os.getenv('MAIL_PASSWORD')

    if not sender or not password:
        print("--- Lỗi: Chưa cấu hình email trong file .env")
        return

    subject = "Chào mừng đến với Gym Master!"
    body = f"""
    Xin chào {full_name},

    Chúc mừng bạn đã đăng ký thành công tài khoản hội viên tại Gym Master.
    Hãy đăng nhập ngay để chọn gói tập và bắt đầu hành trình thay đổi bản thân!

    Trân trọng,
    Đội ngũ Gym Master.
    """

    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = Header(subject, 'utf-8')
    msg['From'] = sender
    msg['To'] = to_email

    try:
        server = smtplib.SMTP(host='smtp.gmail.com', port=587)
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, [to_email], msg.as_string())
        server.quit()
        print(f"--- Đã gửi email thành công tới {to_email}")
    except Exception as e:
        print(f"--- Lỗi gửi email: {str(e)}")