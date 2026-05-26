import smtplib

try:
    server = smtplib.SMTP('smtp.gmail.com', 465)
    server.starttls()
    server.login('apexelections@gmail.com', 'xnen usdg xmfj gbud')
    print("Logged in successfully")
except smtplib.SMTPAuthenticationError:
    print("Failed to log in: Incorrect username or password")
except Exception as e:
    print(f"An error occurred: {e}")
finally:
    server.quit()
