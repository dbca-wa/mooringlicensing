import logging
import mimetypes
from confy import env

import six
from django.conf import settings
from django.core.mail import EmailMultiAlternatives, EmailMessage
from django.template import loader, Template
from django.utils.encoding import smart_str
from django.utils.html import strip_tags
from confy import env

from ledger_api_client.ledger_models import Document

from mooringlicensing.settings import SYSTEM_NAME

from wagov_utils.components.utils.email import (
    TemplateEmailBase as WAGovUtilsTemplateEmailBase,
)

logger = logging.getLogger(__name__)


def _render(template, context):
    if isinstance(context, dict):
        context.update({'settings': settings})
    if isinstance(template, six.string_types):
        template = Template(template)
    return template.render(context)


class TemplateEmailBase(WAGovUtilsTemplateEmailBase):
    subject = ''
    html_template = 'mooringlicensing/emails/base_email.html'
    # txt_template can be None, in this case a 'tag-stripped' version of the html will be sent. (see send)
    txt_template = 'mooringlicensing/emails/base_email.txt'

    def send(self, to_addresses, from_address=None, context=None, attachments=None, cc=None, bcc=None, headers=None, reply_to=None):
        headers = headers or {}
        headers['ITSystem-ID'] = settings.LEDGER_SYSTEM_ID
        return super().send(to_addresses, from_address=from_address, context=context, attachments=attachments, cc=cc, bcc=bcc, headers=headers, reply_to=reply_to)

def _extract_email_headers(email_message, sender=None):
    if isinstance(email_message, (EmailMultiAlternatives, EmailMessage,)):
        # instead
        text = email_message.body
        subject = email_message.subject
        fromm = smart_str(sender) if sender else smart_str(
            email_message.from_email)
        # the to email is normally a list
        if isinstance(email_message.to, list):
            to = ','.join(email_message.to)
        else:
            to = smart_str(email_message.to)
        # we log the cc and bcc in the same cc field of the log entry as a ','
        # comma separated string
        all_ccs = []
        if email_message.cc:
            all_ccs += list(email_message.cc)
        if email_message.bcc:
            all_ccs += list(email_message.bcc)
        all_ccs = ','.join(all_ccs)

    else:
        text = smart_str(email_message)
        subject = ''
        to = ''
        fromm = smart_str(sender) if sender else SYSTEM_NAME
        all_ccs = ''

    email_data = {
        'subject': subject,
        'text': text,
        'to': to,
        'fromm': fromm,
        'cc': all_ccs
    }

    return email_data

