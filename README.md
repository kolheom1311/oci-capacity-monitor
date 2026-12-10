# OCI Mumbai capacity monitor
Checks A1 Flex (2 OCPUs, 12 GB) in Mumbai without launching instances. Scheduled checks run every five minutes only on public repositories to avoid private runner charges.

Add repository secrets in Settings > Secrets and variables > Actions:
OCI_USER, OCI_TENANCY, OCI_FINGERPRINT, OCI_PRIVATE_KEY (complete unencrypted PEM), TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Start your Telegram bot first. Never commit credentials. Prefer a dedicated least-privilege OCI user.

Run Actions > OCI capacity monitor > Run workflow to test. Make the repository public to enable scheduled checks. After successful delivery of an availability alert, the workflow disables itself; re-enable it to resume. Failed disable operations can result in repeated alerts. Capacity reports do not reserve resources or verify quota; API permissions and live operation need testing. Schedules can be delayed or disabled after inactivity.
