from django.conf import settings
from django.core.mail import send_mail


def send_verification_code_email(*, recipient_email, code, election_name, deadline=None, instructions=''):
    subject = f"Your access code for {election_name}"
    deadline_text = f"\nVoting deadline: {deadline}\n" if deadline else ""
    instructions_text = f"\nInstructions: {instructions}\n" if instructions else ""
    message = (
        "Hello,\n\n"
        f"Your access code for {election_name} is: {code}\n\n"
        f"{deadline_text}"
        f"{instructions_text}"
        "Enter this code on the verification page to access the ballot.\n\n"
        "This code can only be used for one successful vote.\n\n"
        "If you were not expecting this email, you can ignore it."
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [recipient_email],
        fail_silently=False,
    )
