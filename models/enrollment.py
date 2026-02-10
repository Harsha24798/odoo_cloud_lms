# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class LmsEnrollment(models.Model):
    """
    Student enrollment in courses.
    Tracks enrollment status, progress, and completion.
    """
    _name = 'lms.enrollment'
    _description = 'Course Enrollment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'enroll_date desc, id desc'
    _rec_name = 'display_name'

    # ========== BASIC INFORMATION ==========
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True
    )

    student_id = fields.Many2one(
        'res.users',
        string='Student',
        required=True,
        ondelete='restrict',
        tracking=True,
        domain=[('share', '=', False)],
        help='Enrolled student'
    )

    student_name = fields.Char(
        string='Student Name',
        related='student_id.name',
        store=True,
        readonly=True
    )

    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        required=True,
        ondelete='restrict',
        tracking=True,
        help='Enrolled course'
    )

    course_name = fields.Char(
        string='Course Name',
        related='course_id.name',
        store=True,
        readonly=True
    )

    # ========== ENROLLMENT STATUS ==========
    state = fields.Selection([
        ('draft', 'Draft'),
        ('enrolled', 'Enrolled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired')
    ], string='Status', default='draft', required=True, tracking=True,
        help='Enrollment status')

    enroll_date = fields.Datetime(
        string='Enrollment Date',
        default=fields.Datetime.now,
        tracking=True,
        help='Date when student enrolled'
    )

    start_date = fields.Datetime(
        string='Start Date',
        tracking=True,
        help='Date when student started learning'
    )

    completion_date = fields.Datetime(
        string='Completion Date',
        tracking=True,
        help='Date when student completed the course'
    )

    expiry_date = fields.Datetime(
        string='Expiry Date',
        help='Course access expiry date (for paid courses)'
    )

    # ========== PROGRESS TRACKING ==========
    progress_percentage = fields.Float(
        string='Progress (%)',
        compute='_compute_progress',
        store=True,
        help='Course completion percentage'
    )

    lessons_completed = fields.Integer(
        string='Lessons Completed',
        compute='_compute_progress',
        store=True
    )

    total_lessons = fields.Integer(
        string='Total Lessons',
        related='course_id.lesson_count',
        store=True
    )

    lesson_progress_ids = fields.One2many(
        'lms.lesson.progress',
        'enrollment_id',
        string='Lesson Progress',
        help='Individual lesson completion tracking'
    )

    # ========== PAYMENT & PRICING ==========
    price_paid = fields.Monetary(
        string='Price Paid',
        currency_field='currency_id',
        help='Amount paid for enrollment'
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
        required=True
    )

    is_paid = fields.Boolean(
        string='Is Paid',
        default=False,
        help='Payment status'
    )

    payment_date = fields.Datetime(
        string='Payment Date',
        help='Date when payment was received'
    )

    # ========== CERTIFICATE ==========
    certificate_id = fields.Many2one(
        'lms.certificate',
        string='Certificate',
        ondelete='set null',
        help='Generated certificate (Phase 9)'
    )

    has_certificate = fields.Boolean(
        string='Has Certificate',
        compute='_compute_has_certificate',
        store=True
    )

    # ========== RATINGS & FEEDBACK ==========
    rating = fields.Selection([
        ('1', '1 - Poor'),
        ('2', '2 - Fair'),
        ('3', '3 - Good'),
        ('4', '4 - Very Good'),
        ('5', '5 - Excellent')
    ], string='Rating', tracking=True)

    feedback = fields.Text(
        string='Feedback',
        help='Student feedback about the course'
    )

    # ========== METADATA ==========
    active = fields.Boolean(string='Active', default=True)

    # ========== COMPUTED METHODS ==========

    @api.depends('student_name', 'course_name')
    def _compute_display_name(self):
        for enrollment in self:
            enrollment.display_name = f"{enrollment.student_name} - {enrollment.course_name}"

    @api.depends('lesson_progress_ids.is_completed', 'total_lessons')
    def _compute_progress(self):
        """Calculate course completion progress based on completed lessons."""
        for enrollment in self:
            completed_count = len(enrollment.lesson_progress_ids.filtered('is_completed'))
            total = enrollment.total_lessons
            
            enrollment.lessons_completed = completed_count
            
            if total > 0:
                enrollment.progress_percentage = (completed_count / total) * 100
            else:
                enrollment.progress_percentage = 0.0

            # Auto-complete enrollment when all lessons done
            if enrollment.progress_percentage == 100.0 and enrollment.state == 'in_progress':
                enrollment.action_complete()

    @api.depends('certificate_id')
    def _compute_has_certificate(self):
        for enrollment in self:
            enrollment.has_certificate = bool(enrollment.certificate_id)

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('student_course_unique', 
         'unique(student_id, course_id)', 
         'Student can only enroll in a course once!'),
        ('progress_valid', 
         'check(progress_percentage >= 0 AND progress_percentage <= 100)', 
         'Progress percentage must be between 0 and 100!'),
        ('price_positive', 
         'check(price_paid >= 0)', 
         'Price paid cannot be negative!'),
    ]

    @api.constrains('enroll_date', 'expiry_date')
    def _check_dates(self):
        """Ensure expiry date is after enrollment date."""
        for enrollment in self:
            if enrollment.expiry_date and enrollment.enroll_date:
                if enrollment.expiry_date < enrollment.enroll_date:
                    raise ValidationError(_('Expiry date must be after enrollment date!'))

    # ========== CRUD METHODS ==========

    @api.model
    def create(self, vals):
        """Override create to set default student and handle enrollment logic."""
        # Set current user as student if not specified
        if not vals.get('student_id'):
            vals['student_id'] = self.env.user.id

        # Get course price if not specified
        if 'price_paid' not in vals and vals.get('course_id'):
            course = self.env['lms.course'].browse(vals['course_id'])
            vals['price_paid'] = course.price

        enrollment = super(LmsEnrollment, self).create(vals)

        # Post message
        enrollment.message_post(
            body=_('Enrollment created for %s', enrollment.course_name)
        )

        return enrollment

    def write(self, vals):
        """Track state changes and important updates."""
        result = super(LmsEnrollment, self).write(vals)

        # Log state changes
        if 'state' in vals:
            for enrollment in self:
                enrollment.message_post(
                    body=_('Enrollment status changed to %s', dict(self._fields['state'].selection).get(vals['state']))
                )

        return result

    def unlink(self):
        """Prevent deletion of enrollments with progress."""
        for enrollment in self:
            if enrollment.lesson_progress_ids:
                raise ValidationError(_(
                    'Cannot delete enrollment with learning progress! Cancel it instead.'
                ))
        return super(LmsEnrollment, self).unlink()

    # ========== ACTION METHODS ==========

    def action_enroll(self):
        """Confirm enrollment (from draft to enrolled)."""
        for enrollment in self:
            if enrollment.state == 'draft':
                # Check if course is published
                if not enrollment.course_id.is_published:
                    raise ValidationError(_('Cannot enroll in unpublished course!'))

                # Check payment for paid courses
                if enrollment.course_id.price > 0 and not enrollment.is_paid:
                    raise ValidationError(_('Payment required for this course!'))

                enrollment.write({
                    'state': 'enrolled',
                    'enroll_date': fields.Datetime.now()
                })

                # Set expiry date if course has access duration
                # TODO: Implement access duration in course model
                # if enrollment.course_id.access_duration_days:
                #     enrollment.expiry_date = fields.Datetime.now() + timedelta(days=enrollment.course_id.access_duration_days)

                enrollment.message_post(body=_('Student enrolled successfully!'))

    def action_start(self):
        """Start learning (from enrolled to in_progress)."""
        for enrollment in self:
            if enrollment.state == 'enrolled':
                enrollment.write({
                    'state': 'in_progress',
                    'start_date': fields.Datetime.now()
                })
                enrollment.message_post(body=_('Student started learning!'))

    def action_complete(self):
        """Mark course as completed."""
        for enrollment in self:
            if enrollment.state in ['enrolled', 'in_progress']:
                enrollment.write({
                    'state': 'completed',
                    'completion_date': fields.Datetime.now()
                })
                enrollment.message_post(body=_('Course completed! Congratulations! 🎉'))

                # Auto-generate certificate
                if enrollment.course_id.has_certificate:
                    enrollment._generate_certificate()

    def action_cancel(self):
        """Cancel enrollment."""
        for enrollment in self:
            if enrollment.state not in ['completed', 'cancelled']:
                enrollment.write({'state': 'cancelled'})
                enrollment.message_post(body=_('Enrollment cancelled!'))

    def action_reopen(self):
        """Reopen cancelled enrollment."""
        for enrollment in self:
            if enrollment.state == 'cancelled':
                enrollment.write({'state': 'enrolled'})
                enrollment.message_post(body=_('Enrollment reopened!'))

    # ========== SCHEDULED ACTIONS ==========

    @api.model
    def _cron_check_expired_enrollments(self):
        """Scheduled action to mark expired enrollments (Phase 11)."""
        expired_enrollments = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('expiry_date', '!=', False),
            ('expiry_date', '<', fields.Datetime.now())
        ])
        
        for enrollment in expired_enrollments:
            enrollment.write({'state': 'expired'})
            enrollment.message_post(body=_('Enrollment expired!'))

    # ========== HELPER METHODS ==========

    def get_next_lesson(self):
        """Get next uncompleted lesson for student."""
        self.ensure_one()
        
        # Get all lessons in course order
        lessons = self.course_id.mapped('chapter_ids.lesson_ids').sorted(
            key=lambda l: (l.chapter_id.sequence, l.sequence)
        )

        # Find first uncompleted lesson
        completed_lesson_ids = self.lesson_progress_ids.filtered('is_completed').mapped('lesson_id').ids
        
        for lesson in lessons:
            if lesson.id not in completed_lesson_ids:
                return lesson

        return False  # All lessons completed

    def _generate_certificate(self):
        """Generate certificate when course is completed."""
        self.ensure_one()
        
        # Check if certificate should be generated
        if not self.course_id.has_certificate:
            return False
        
        # Check if already has certificate
        if self.certificate_id:
            return self.certificate_id
        
        # Get template
        template = self.course_id.certificate_template_id
        if not template:
            # Use default template
            template = self.env['lms.certificate.template'].search([
                ('active', '=', True)
            ], limit=1)
        
        if not template:
            return False
        
        # Calculate final score (average of quiz scores)
        quiz_attempts = self.env['lms.quiz.attempt'].search([
            ('student_id', '=', self.student_id.id),
            ('quiz_id.course_id', '=', self.course_id.id),
            ('state', '=', 'completed')
        ])
        
        final_score = 0.0
        if quiz_attempts:
            final_score = sum(quiz_attempts.mapped('score_percentage')) / len(quiz_attempts)
        
        # Create certificate
        certificate = self.env['lms.certificate'].create({
            'student_id': self.student_id.id,
            'course_id': self.course_id.id,
            'enrollment_id': self.id,
            'template_id': template.id,
            'final_score': final_score,
            'state': 'issued'
        })
        
        self.certificate_id = certificate.id
        
        # Send certificate email
        certificate.action_send_email()
        
        return certificate

    # ========== CRON METHODS ==========
    @api.model
    def _cron_send_progress_reminders(self):
        """Send daily progress reminders to inactive students"""
        # Find enrollments with no activity in last 3 days
        cutoff_date = fields.Date.today() - timedelta(days=3)
        inactive_enrollments = self.search([
            ('state', '=', 'in_progress'),
            ('progress', '<', 100),
            ('last_activity_date', '<=', cutoff_date),
        ])
        
        template = self.env.ref('cloud_lms.email_template_progress_reminder', raise_if_not_found=False)
        if template:
            for enrollment in inactive_enrollments:
                template.send_mail(enrollment.id, force_send=False)
        
        return True

    @api.model
    def _cron_check_enrollment_expiry(self):
        """Check and expire enrollments that have passed end date"""
        today = fields.Date.today()
        expired_enrollments = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('end_date', '!=', False),
            ('end_date', '<', today),
        ])
        
        for enrollment in expired_enrollments:
            enrollment.write({'state': 'expired'})
            enrollment.message_post(
                body=_("Enrollment expired on %s") % enrollment.end_date,
                subject=_("Enrollment Expired"),
                message_type='notification'
            )
        
        return True

    @api.model
    def _cron_send_weekly_progress_report(self):
        """Send weekly progress report to active students"""
        active_enrollments = self.search([
            ('state', '=', 'in_progress'),
            ('progress', '<', 100),
        ])
        
        # Group by student
        students = active_enrollments.mapped('student_id')
        
        for student in students:
            student_enrollments = active_enrollments.filtered(lambda e: e.student_id == student)
            
            # Send weekly summary email
            self.env['mail.mail'].sudo().create({
                'subject': 'Your Weekly Learning Progress',
                'body_html': self._prepare_weekly_progress_email(student_enrollments),
                'email_to': student.email,
                'auto_delete': True,
            }).send()
        
        return True

    def _prepare_weekly_progress_email(self, enrollments):
        """Prepare weekly progress report email HTML"""
        html = '''
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2>Your Weekly Learning Progress</h2>
                <p>Hi %s,</p>
                <p>Here's your learning progress this week:</p>
        ''' % enrollments[0].student_id.name
        
        for enrollment in enrollments:
            html += '''
                <div style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px;">
                    <h3>%s</h3>
                    <p><strong>Progress:</strong> %s%%</p>
                    <p><strong>Completed Lessons:</strong> %s/%s</p>
                    <p><strong>Last Activity:</strong> %s</p>
                    <a href="%s" style="background-color: #3498db; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Continue Learning</a>
                </div>
            ''' % (
                enrollment.course_id.name,
                enrollment.progress,
                enrollment.completed_lessons,
                enrollment.total_lessons,
                enrollment.last_activity_date or 'N/A',
                enrollment.get_portal_url()
            )
        
        html += '''
                <p>Keep up the great work!</p>
                <p>Best regards,<br/>The LMS Team</p>
            </div>
        '''
        
        return html

    @api.model
    def _cron_archive_inactive_enrollments(self):
        """Archive enrollments with no activity for 6 months"""
        cutoff_date = fields.Date.today() - timedelta(days=180)
        inactive_enrollments = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('last_activity_date', '<=', cutoff_date),
        ])
        
        for enrollment in inactive_enrollments:
            enrollment.write({'active': False})
            enrollment.message_post(
                body=_("Enrollment archived due to inactivity (last activity: %s)") % enrollment.last_activity_date,
                subject=_("Enrollment Archived"),
                message_type='notification'
            )
        
        return True

    @api.model
    def _cron_send_deadline_reminders(self):
        """Send deadline reminders for enrollments approaching end date"""
        # Send reminders 7 days before deadline
        deadline_7days = fields.Date.today() + timedelta(days=7)
        # Send reminders 3 days before deadline
        deadline_3days = fields.Date.today() + timedelta(days=3)
        # Send reminders 1 day before deadline
        deadline_1day = fields.Date.today() + timedelta(days=1)
        
        enrollments_7days = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('end_date', '=', deadline_7days),
        ])
        
        enrollments_3days = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('end_date', '=', deadline_3days),
        ])
        
        enrollments_1day = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('end_date', '=', deadline_1day),
        ])
        
        # Send reminder emails
        for enrollment in enrollments_7days:
            self._send_deadline_reminder_email(enrollment, 7)
        
        for enrollment in enrollments_3days:
            self._send_deadline_reminder_email(enrollment, 3)
        
        for enrollment in enrollments_1day:
            self._send_deadline_reminder_email(enrollment, 1)
        
        return True

    def _send_deadline_reminder_email(self, enrollment, days_remaining):
        """Send deadline reminder email to student"""
        # Prepare action message based on progress
        if enrollment.progress < 100:
            action_msg = '<p style="color: #e74c3c;"><strong>Action Required:</strong> You still have lessons to complete. Please continue learning to finish the course before the deadline.</p>'
        else:
            action_msg = "<p style=\"color: #27ae60;\">Great! You've completed all lessons. Don't forget to take any remaining quizzes!</p>"
        
        html = f'''
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background-color: #f5f5f5; padding: 20px;">
                <div style="background-color: white; padding: 30px; border-radius: 10px;">
                    <h1 style="color: #e74c3c;">⏰ Deadline Reminder</h1>
                    <p>Hi <strong>{enrollment.student_id.name}</strong>,</p>
                    
                    <p>Your course enrollment is ending soon!</p>
                    
                    <div style="background-color: #fff3cd; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ffc107;">
                        <h2 style="color: #856404; margin-top: 0;">{enrollment.course_id.name}</h2>
                        <p style="margin: 5px 0;"><strong>End Date:</strong> {enrollment.end_date}</p>
                        <p style="margin: 5px 0;"><strong>Days Remaining:</strong> {days_remaining} day(s)</p>
                        <p style="margin: 5px 0;"><strong>Current Progress:</strong> {enrollment.progress}%</p>
                        <p style="margin: 5px 0;"><strong>Completed Lessons:</strong> {enrollment.completed_lessons}/{enrollment.total_lessons}</p>
                    </div>
                    
                    {action_msg}
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{enrollment.get_portal_url()}" 
                           style="background-color: #e74c3c; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                            Continue Course
                        </a>
                    </div>
                    
                    <p style="margin-top: 30px;">Best of luck with your studies!</p>
                    <p>The LMS Team</p>
                </div>
            </div>
        '''
        
        self.env['mail.mail'].sudo().create({
            'subject': f'⏰ {days_remaining} day(s) left: {enrollment.course_id.name}',
            'body_html': html,
            'email_to': enrollment.student_id.email,
            'auto_delete': True,
        }).send()

    @api.model
    def _cron_create_deadline_activities(self):
        """Create activities for approaching deadlines"""
        deadline_7days = fields.Date.today() + timedelta(days=7)
        
        enrollments = self.search([
            ('state', 'in', ['enrolled', 'in_progress']),
            ('end_date', '=', deadline_7days),
            ('progress', '<', 100),
        ])
        
        activity_type = self.env.ref('cloud_lms.mail_activity_type_lms_course_deadline', raise_if_not_found=False)
        
        for enrollment in enrollments:
            # Check if activity already exists
            existing = self.env['mail.activity'].search([
                ('res_model', '=', 'lms.enrollment'),
                ('res_id', '=', enrollment.id),
                ('activity_type_id', '=', activity_type.id if activity_type else False),
                ('date_deadline', '=', enrollment.end_date),
            ])
            
            if not existing:
                enrollment.activity_schedule(
                    activity_type_id=activity_type.id if activity_type else self.env.ref('mail.mail_activity_data_warning').id,
                    date_deadline=enrollment.end_date,
                    user_id=enrollment.student_id.id,
                    summary=f'Course deadline approaching: {enrollment.course_id.name}',
                    note=f'Only {enrollment.progress}% completed. {enrollment.total_lessons - enrollment.completed_lessons} lessons remaining.'
                )
        
        return True
