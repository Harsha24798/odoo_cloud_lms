# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import secrets
import string


class LmsCertificate(models.Model):
    """
    Course completion certificates.
    Automatically generated when student completes a course.
    """
    _name = 'lms.certificate'
    _description = 'Course Certificate'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'issue_date desc, id desc'
    _rec_name = 'certificate_number'

    # ========== BASIC INFORMATION ==========
    certificate_number = fields.Char(
        string='Certificate Number',
        required=True,
        copy=False,
        readonly=True,
        default='New',
        help='Unique certificate number'
    )

    verification_code = fields.Char(
        string='Verification Code',
        required=True,
        copy=False,
        readonly=True,
        help='Unique code for verification'
    )

    student_id = fields.Many2one(
        'res.users',
        string='Student',
        required=True,
        ondelete='restrict',
        tracking=True,
        help='Student who earned the certificate'
    )

    student_name = fields.Char(
        string='Student Name',
        related='student_id.name',
        store=True,
        readonly=True
    )

    student_email = fields.Char(
        string='Student Email',
        related='student_id.email',
        store=True,
        readonly=True
    )

    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        required=True,
        ondelete='restrict',
        tracking=True,
        help='Course completed'
    )

    course_name = fields.Char(
        string='Course Name',
        related='course_id.name',
        store=True,
        readonly=True
    )

    enrollment_id = fields.Many2one(
        'lms.enrollment',
        string='Enrollment',
        required=True,
        ondelete='cascade',
        help='Related enrollment record'
    )

    # ========== TEMPLATE & CONTENT ==========
    template_id = fields.Many2one(
        'lms.certificate.template',
        string='Template',
        required=True,
        ondelete='restrict',
        help='Certificate template used'
    )

    template_name = fields.Char(
        string='Template Name',
        related='template_id.name',
        store=True,
        readonly=True
    )

    # ========== DATES ==========
    issue_date = fields.Date(
        string='Issue Date',
        required=True,
        default=fields.Date.today,
        tracking=True,
        help='Date certificate was issued'
    )

    expiry_date = fields.Date(
        string='Expiry Date',
        help='Certificate expiry date (if applicable)'
    )

    # ========== COURSE DETAILS ==========
    completion_date = fields.Datetime(
        string='Completion Date',
        related='enrollment_id.completion_date',
        store=True,
        readonly=True,
        help='Date when course was completed'
    )

    final_score = fields.Float(
        string='Final Score (%)',
        help='Final course score/grade'
    )

    total_hours = fields.Float(
        string='Total Hours',
        compute='_compute_total_hours',
        store=True,
        help='Total hours spent on course'
    )

    # ========== STATUS ==========
    state = fields.Selection([
        ('draft', 'Draft'),
        ('issued', 'Issued'),
        ('revoked', 'Revoked'),
        ('expired', 'Expired')
    ], string='Status', default='draft', required=True, tracking=True)

    is_valid = fields.Boolean(
        string='Is Valid',
        compute='_compute_is_valid',
        store=True,
        help='Certificate validity status'
    )

    revoked_date = fields.Date(
        string='Revoked Date',
        tracking=True
    )

    revoked_reason = fields.Text(
        string='Revocation Reason'
    )

    # ========== VERIFICATION ==========
    verification_url = fields.Char(
        string='Verification URL',
        compute='_compute_verification_url',
        help='Public URL to verify certificate'
    )

    qr_code = fields.Binary(
        string='QR Code',
        compute='_compute_qr_code',
        help='QR code for verification'
    )

    view_count = fields.Integer(
        string='View Count',
        default=0,
        help='Number of times certificate was viewed'
    )

    download_count = fields.Integer(
        string='Download Count',
        default=0,
        help='Number of times certificate was downloaded'
    )

    # ========== METADATA ==========
    active = fields.Boolean(string='Active', default=True)

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company
    )

    # ========== COMPUTED METHODS ==========

    @api.depends('enrollment_id.lesson_progress_ids.time_spent')
    def _compute_total_hours(self):
        """Calculate total hours from lesson progress."""
        for certificate in self:
            total_minutes = sum(
                certificate.enrollment_id.lesson_progress_ids.mapped('time_spent')
            )
            certificate.total_hours = total_minutes / 60.0

    @api.depends('state', 'expiry_date')
    def _compute_is_valid(self):
        """Check if certificate is valid."""
        today = fields.Date.today()
        for certificate in self:
            if certificate.state == 'revoked':
                certificate.is_valid = False
            elif certificate.state == 'expired':
                certificate.is_valid = False
            elif certificate.expiry_date and certificate.expiry_date < today:
                certificate.is_valid = False
                if certificate.state != 'expired':
                    certificate.state = 'expired'
            else:
                certificate.is_valid = certificate.state == 'issued'

    def _compute_verification_url(self):
        """Generate verification URL."""
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for certificate in self:
            certificate.verification_url = f"{base_url}/certificate/verify/{certificate.verification_code}"

    def _compute_qr_code(self):
        """Generate QR code for verification URL."""
        for certificate in self:
            if certificate.verification_code:
                try:
                    import qrcode
                    import io
                    import base64
                    
                    qr = qrcode.QRCode(version=1, box_size=10, border=5)
                    qr.add_data(certificate.verification_url)
                    qr.make(fit=True)
                    
                    img = qr.make_image(fill_color="black", back_color="white")
                    buffer = io.BytesIO()
                    img.save(buffer, format='PNG')
                    certificate.qr_code = base64.b64encode(buffer.getvalue())
                except ImportError:
                    # qrcode library not installed, skip QR code generation
                    certificate.qr_code = False
            else:
                certificate.qr_code = False

    # ========== CRUD METHODS ==========

    @api.model_create_multi
    def create(self, vals_list):
        """Generate certificate number and verification code on create."""
        for vals in vals_list:
            if vals.get('certificate_number', 'New') == 'New':
                vals['certificate_number'] = self.env['ir.sequence'].next_by_code(
                    'lms.certificate'
                ) or 'CERT-NEW'
            
            if 'verification_code' not in vals:
                vals['verification_code'] = self._generate_verification_code()
        
        return super(LmsCertificate, self).create(vals_list)

    # ========== HELPER METHODS ==========

    def _generate_verification_code(self):
        """Generate unique verification code."""
        while True:
            # Generate 16-character alphanumeric code
            code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(16))
            # Add dashes for readability: XXXX-XXXX-XXXX-XXXX
            formatted_code = '-'.join([code[i:i+4] for i in range(0, 16, 4)])
            
            # Check if code already exists
            if not self.search([('verification_code', '=', formatted_code)], limit=1):
                return formatted_code

    # ========== ACTIONS ==========

    def action_issue(self):
        """Issue the certificate."""
        for certificate in self:
            if certificate.state == 'draft':
                certificate.write({
                    'state': 'issued',
                    'issue_date': fields.Date.today()
                })
                certificate.message_post(
                    body=_('Certificate issued to %s') % certificate.student_name
                )

    def action_revoke(self):
        """Revoke the certificate."""
        for certificate in self:
            if certificate.state == 'issued':
                certificate.write({
                    'state': 'revoked',
                    'revoked_date': fields.Date.today()
                })
                certificate.message_post(
                    body=_('Certificate revoked')
                )

    def action_reissue(self):
        """Re-issue a revoked certificate."""
        for certificate in self:
            if certificate.state == 'revoked':
                certificate.write({
                    'state': 'issued',
                    'revoked_date': False,
                    'revoked_reason': False
                })
                certificate.message_post(
                    body=_('Certificate re-issued')
                )

    def action_download(self):
        """Increment download count and return PDF."""
        self.ensure_one()
        self.download_count += 1
        return self.env.ref('cloud_lms.action_report_certificate').report_action(self)

    def action_send_email(self):
        """Send certificate via email to student."""
        self.ensure_one()
        template = self.env.ref('cloud_lms.email_template_certificate', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
            self.message_post(
                body=_('Certificate sent to %s') % self.student_email
            )

    # ========== CONSTRAINTS ==========
    
    _sql_constraints = [
        ('verification_code_unique', 'UNIQUE(verification_code)',
         'Verification code must be unique!'),
        ('enrollment_unique', 'UNIQUE(enrollment_id)',
         'Only one certificate can be issued per enrollment!')
    ]

    @api.constrains('expiry_date', 'issue_date')
    def _check_dates(self):
        for certificate in self:
            if certificate.expiry_date and certificate.issue_date:
                if certificate.expiry_date < certificate.issue_date:
                    raise ValidationError(_('Expiry date cannot be before issue date.'))
