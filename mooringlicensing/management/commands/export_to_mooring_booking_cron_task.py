from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from pathlib import Path
import subprocess
from mooringlicensing.components.emails.emails import TemplateEmailBase
import logging
logger = logging.getLogger(__name__)

LOGFILE = 'logs/run_export_to_mooring_booking_cron_task.log'

class MooringBookingCronTaskNotificationEmail(TemplateEmailBase):
    subject = '{} - Export to Mooring Booking Cronjob'.format(settings.SYSTEM_NAME_SHORT)
    html_template = 'mooringlicensing/emails/cron_task_notification.html'
    txt_template = None

class Command(BaseCommand):
    help = 'Run Mooring Licensing Export to Mooring Booking Cron tasks'

    def handle(self, *args, **options):
        try:
            stdout_redirect = ' | tee -a {}'.format(LOGFILE)
            subprocess.call('cat /dev/null > {}'.format(LOGFILE), shell=True)  # empty the log file

            logger.info('Running command {}'.format(__name__))
            subprocess.call('python manage_ml.py export_to_mooring_booking' + stdout_redirect, shell=True)

            logger.info('Command {} completed'.format(__name__))
            self.send_email()
        except:
            self.send_email()

    def send_email(self):
        contents_of_cron_email = Path(LOGFILE).read_text()
        context = {"log_txt":contents_of_cron_email}
        recipients = settings.CRON_NOTIFICATION_EMAIL.replace(' ','').split(',') if settings.CRON_NOTIFICATION_EMAIL else settings.NOTIFICATION_EMAIL.replace(' ','').split(',')
        email = MooringBookingCronTaskNotificationEmail()
        email.send(recipients, context=context)