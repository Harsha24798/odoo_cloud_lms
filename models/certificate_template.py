# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsCertificateTemplate(models.Model):
    """
    Certificate templates for course completion certificates.
    Supports custom layouts, colors, and content.
    """
    _name = 'lms.certificate.template'
    _description = 'Certificate Template'
    _order = 'name, id'

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Template Name',
        required=True,
        help='Name of the certificate template'
    )

    code = fields.Char(
        string='Template Code',
        required=True,
        copy=False,
        help='Unique code for the template'
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )

    description = fields.Text(
        string='Description',
        help='Template description'
    )

    # ========== DESIGN & LAYOUT ==========
    orientation = fields.Selection([
        ('portrait', 'Portrait'),
        ('landscape', 'Landscape')
    ], string='Orientation', default='landscape', required=True)

    background_image = fields.Binary(
        string='Background Image',
        help='Background image for the certificate'
    )

    logo_image = fields.Binary(
        string='Logo',
        help='Organization logo'
    )

    # ========== CERTIFICATE CONTENT ==========
    title = fields.Char(
        string='Certificate Title',
        default='Certificate of Completion',
        required=True,
        help='Main title displayed on certificate'
    )

    body_text = fields.Html(
        string='Body Text',
        default="""
        <p style="text-align: center; font-size: 18px;">
            This is to certify that<br/>
            <strong style="font-size: 24px;">{student_name}</strong><br/>
            has successfully completed the course<br/>
            <strong style="font-size: 22px;">{course_name}</strong><br/>
            on {completion_date}
        </p>
        """,
        help='Certificate body text (supports HTML and placeholders)'
    )

    footer_text = fields.Html(
        string='Footer Text',
        help='Footer text (signatures, credentials, etc.)'
    )

    # ========== STYLING ==========
    primary_color = fields.Char(
        string='Primary Color',
        default='#1F4E78',
        help='Primary color (hex code)'
    )

    secondary_color = fields.Char(
        string='Secondary Color',
        default='#2E86AB',
        help='Secondary color (hex code)'
    )

    font_family = fields.Selection([
        ('arial', 'Arial'),
        ('helvetica', 'Helvetica'),
        ('times', 'Times New Roman'),
        ('georgia', 'Georgia'),
        ('courier', 'Courier New')
    ], string='Font Family', default='arial')

    # ========== VERIFICATION ==========
    include_qr_code = fields.Boolean(
        string='Include QR Code',
        default=True,
        help='Include QR code for verification'
    )

    include_verification_url = fields.Boolean(
        string='Include Verification URL',
        default=True,
        help='Include verification URL on certificate'
    )

    # ========== STATISTICS ==========
    certificate_count = fields.Integer(
        string='Certificates Issued',
        compute='_compute_certificate_count',
        store=True
    )

    course_ids = fields.One2many(
        'lms.course',
        'certificate_template_id',
        string='Courses Using Template'
    )

    # ========== COMPUTED METHODS ==========
    @api.depends('course_ids.certificate_template_id')
    def _compute_certificate_count(self):
        for template in self:
            template.certificate_count = self.env['lms.certificate'].search_count([
                ('template_id', '=', template.id)
            ])

    # ========== CONSTRAINTS ==========
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Template code must be unique!')
    ]

    @api.constrains('code')
    def _check_code(self):
        for template in self:
            if not template.code or len(template.code) < 3:
                raise ValidationError(_('Template code must be at least 3 characters long.'))

    # ========== ACTIONS ==========
    def action_view_certificates(self):
        """Open certificates using this template."""
        self.ensure_one()
        return {
            'name': _('Certificates'),
            'type': 'ir.actions.act_window',
            'res_model': 'lms.certificate',
            'view_mode': 'tree,form',
            'domain': [('template_id', '=', self.id)],
            'context': {'default_template_id': self.id}
        }
