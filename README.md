Solution:
- Check SENDGRID_API_KEY in .env
- Verify DEFAULT_FROM_EMAIL is set
- Check email in EmailLog model
- For dev: set EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'