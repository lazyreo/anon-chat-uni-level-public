class UiCopy:
    """Shared user-facing screen copy."""

    @staticmethod
    def safety_reminder() -> str:
        return (
            "> Reminder: never share passwords, OTPs or bank details. "
            "Tap /report if anything feels off."
        )

    @staticmethod
    def main_menu_text(
        nickname: str,
        gender: str,
        grade: str,
        school: str,
    ) -> str:
        return (
            "🏠 **Home**\n\n"
            f"👤 Nickname: {nickname}\n"
            f"🙋 Gender: {gender}\n"
            f"📚 Year: {grade}\n"
            f"🏛️ School: {school}\n\n"
            "> Pick an option below."
        )

    @staticmethod
    def welcome_verify_text() -> str:
        return (
            "👋 Hey, welcome to **SMUyap**!\n\n"
            "This is a space to meet fellow SMU students. Find a study buddy "
            "for that 3-hour seminar, someone to grab lunch with at Koufu, a "
            "running partner, or just someone to rant to about bidding.\n\n"
            "Chats are anonymous. If you click, feel free to swap contacts. "
            "Just stay safe and use your judgement.\n\n"
            "✉️ **First, verify you're from SMU**\n"
            "Send your SMU email address.\n"
            "Example: `yourname@smu.edu.sg`\n\n"
            f"{UiCopy.safety_reminder()}"
        )

    @staticmethod
    def verify_inbox_text(email: str) -> str:
        return (
            "📬 **Check your inbox**\n\n"
            f"We've sent a 6-digit code to `{email}`.\n\n"
            "Paste it here. Can't find it? Check your Outlook junk folder, "
            "or tap **🔄 Resend code**."
        )

    @staticmethod
    def verify_resend_text() -> str:
        return (
            "🔄 **Code resent**\n\n"
            "📬 **Check your inbox**\n\n"
            "We've sent a fresh 6-digit code. Paste it here. Can't find it? "
            "Check your Outlook junk folder.\n\n"
            f"{UiCopy.email_safety_reminder_markdown()}"
        )

    @staticmethod
    def email_safety_reminder_plain() -> str:
        return (
            "Reminder: never share passwords, OTPs or bank details. "
            "Never forward this code — enter it only in the SMUyap Telegram bot."
        )

    @staticmethod
    def email_safety_reminder_markdown() -> str:
        return f"> {UiCopy.email_safety_reminder_plain()}"

    @staticmethod
    def verification_email_subject() -> str:
        return "📬 Your SMUyap verification code"

    @staticmethod
    def verification_email_text(code: str, expiry_minutes: int) -> str:
        return (
            "👋 Hey, welcome to SMUyap!\n\n"
            "You're one step away from meeting fellow SMU students — study "
            "buddies, lunch at Koufu, running partners, or someone to rant "
            "to about bidding.\n\n"
            "✉️ First, verify you're from SMU\n\n"
            "Paste this 6-digit code into the SMUyap Telegram bot:\n\n"
            f"    {code}\n\n"
            f"This code expires in {expiry_minutes} minutes.\n\n"
            "Can't find this email? Check your Outlook junk folder.\n\n"
            f"{UiCopy.email_safety_reminder_plain()}\n\n"
            "Didn't sign up for SMUyap? You can safely ignore this email."
        )

    @staticmethod
    def verification_email_html(code: str, expiry_minutes: int) -> str:
        safety = UiCopy.email_safety_reminder_plain()
        return f"""\
<p>👋 Hey, welcome to <strong>SMUyap</strong>!</p>

<p>
  This is a space to meet fellow SMU students. Find a study buddy for that
  3-hour seminar, someone to grab lunch with at Koufu, a running partner, or
  just someone to rant to about bidding.
</p>

<p>✉️ <strong>First, verify you&rsquo;re from SMU</strong></p>

<p>
  Copy the <strong>6-digit code</strong> below and paste it into the
  <strong>SMUyap Telegram bot</strong>.
</p>

<div style="background:#f4f4f5;padding:20px 24px;border-radius:12px;text-align:center;margin:24px 0;">
  <p style="margin:0 0 10px;font-size:14px;color:#71717a;">Your verification code</p>
  <p style="margin:0;font-size:34px;font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:8px;font-weight:700;color:#18181b;user-select:all;-webkit-user-select:all;">
    {code}
  </p>
</div>

<p style="color:#71717a;font-size:14px;">
  ⏱️ This code expires in <strong>{expiry_minutes} minutes</strong>.
</p>

<p style="color:#71717a;font-size:14px;">
  Can&rsquo;t find this email? Check your <strong>Outlook junk folder</strong>.
</p>

<blockquote style="margin:20px 0;padding:12px 16px;border-left:4px solid #a1a1aa;color:#52525b;font-size:14px;">
  {safety}
</blockquote>

<p style="color:#a1a1aa;font-size:13px;">
  Didn&rsquo;t sign up for SMUyap? You can safely ignore this email.
</p>
"""

    @staticmethod
    def domain_not_allowed_text() -> str:
        return (
            "⚠️ Looks like that's not an SMU email. "
            "Please use your `@smu.edu.sg` address."
        )

    @staticmethod
    def domain_revoked_verify_text() -> str:
        return (
            "⚠️ **SMU email required**\n\n"
            "The email on your account isn't accepted — it may be from an "
            "unrecognized domain. You've been signed out; verify again with "
            "your `@smu.edu.sg` address.\n\n"
            f"{UiCopy.welcome_verify_text()}"
        )

    @staticmethod
    def verified_nickname_text() -> str:
        return (
            "🎉 **You're in!**\n\n"
            "👤 **What should we call you?**\n"
            "This is what your matches will see. Use a nickname if you'd "
            "rather stay anonymous."
        )

    @staticmethod
    def gender_prompt_text() -> str:
        return (
            "🙋 **How do you identify?**\n\n"
            "Tap one below."
        )

    @staticmethod
    def year_prompt_text() -> str:
        return (
            "📚 **What year are you in?**\n\n"
            "Tap one below."
        )

    @staticmethod
    def school_prompt_text() -> str:
        return (
            "🏛️ **Which school are you from?**\n\n"
            "Tap one below."
        )

    @staticmethod
    def interests_prompt_text() -> str:
        return (
            "✨ **What are you into?**\n\n"
            "Send a few interests, separated by commas.\n"
            "e.g. running, investing, case comps, K-pop, CCAs, cafe hopping"
        )

    @staticmethod
    def searching_text() -> str:
        return (
            "🔍 **Finding you a match…**\n\n"
            "We're looking for another SMU student to pair you with. It might "
            "take a bit, so keep notifications on and we'll ping you once "
            "someone's ready."
        )

    @staticmethod
    def matched_text(profile_card: str) -> str:
        return (
            "✨ **Matched!**\n\n"
            f"{profile_card}\n\n"
            "> You have been matched, have fun!"
        )

    @staticmethod
    def chat_ended_text() -> str:
        return (
            "👋 **Chat ended**\n\n"
            "I hope you enjoyed it :)"
            "You can start a new match anytime.\n\n"
            "> Tap **🔍 Find a friend** below."
        )


ui_copy = UiCopy()