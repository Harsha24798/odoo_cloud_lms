# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsCourse(models.Model):
    """
    Main course model representing individual courses in the LMS.
    Inherits mail.thread for chatter/messaging functionality.
    """
    _name = 'lms.course'
    _description = 'LMS Course'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # Messaging features
    _order = 'sequence, name'

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Course Title',
        required=True,
        tracking=True,  # Track changes in chatter
        translate=True,
        help='Main course title visible to students'
    )

    code = fields.Char(
        string='Course Code',
        required=True,
        copy=False,  # Don't copy when duplicating
        readonly=True,
        default='New',
        help='Unique course identifier (auto-generated)'
    )

    short_description = fields.Text(
        string='Short Description',
        tracking=True,
        help='Brief summary (max 500 chars) for course listings'
    )

    description = fields.Html(
        string='Full Description',
        sanitize=True,  # Remove dangerous HTML
        help='Detailed course description with formatting'
    )

    # ========== CATEGORIZATION ==========
    category_id = fields.Many2one(
        'lms.course.category',
        string='Category',
        required=True,
        ondelete='restrict',
        tracking=True,
        help='Course category/subject'
    )

    tag_ids = fields.Many2many(
        'lms.course.tag',
        'lms_course_tag_rel',  # Relation table
        'course_id',
        'tag_id',
        string='Tags',
        help='Keywords for filtering (e.g., Python, Beginner, Web Development)'
    )

    # ========== INSTRUCTOR ==========
    instructor_id = fields.Many2one(
        'res.users',
        string='Instructor',
        required=True,
        tracking=True,
        default=lambda self: self.env.user,  # Current user
        domain=[('share', '=', False)],  # Only internal users
        help='Course instructor/teacher'
    )

    instructor_name = fields.Char(
        string='Instructor Name',
        related='instructor_id.name',
        store=True,
        readonly=True
    )

    # ========== COURSE SETTINGS ==========
    level = fields.Selection([
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert')
    ], string='Difficulty Level', default='beginner', required=True, tracking=True)

    language = fields.Selection([
        ('en_US', 'English'),
        ('es_ES', 'Spanish'),
        ('fr_FR', 'French'),
        ('de_DE', 'German'),
        ('zh_CN', 'Chinese'),
    ], string='Language', default='en_US', required=True)

    duration_hours = fields.Float(
        string='Duration (Hours)',
        digits=(5, 2),  # Max 999.99
        help='Estimated completion time'
    )

    # ========== STATE & PUBLISHING ==========
    state = fields.Selection([
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived')
    ], string='Status', default='draft', required=True, tracking=True, copy=False)

    is_published = fields.Boolean(
        string='Published',
        default=False,
        tracking=True,
        help='Visible to students when published'
    )

    publish_date = fields.Datetime(
        string='Publication Date',
        readonly=True,
        copy=False,
        help='When course was published'
    )

    # ========== CONTENT STRUCTURE (Phase 3) ==========
    chapter_ids = fields.One2many(
        'lms.chapter',
        'course_id',
        string='Chapters',
        copy=True,  # Copy chapters when duplicating course
        help='Course chapters/modules'
    )

    chapter_count = fields.Integer(
        string='Chapters',
        compute='_compute_chapter_count',
        store=True
    )

    lesson_count = fields.Integer(
        string='Total Lessons',
        compute='_compute_lesson_count',
        store=True
    )

    # ========== ENROLLMENT & STUDENTS (Phase 6) ==========
    # TODO: Uncomment when lms.enrollment model is created in Phase 6
    # enrollment_ids = fields.One2many(
    #     'lms.enrollment',
    #     'course_id',
    #     string='Enrollments'
    # )
    #
    # enrollment_count = fields.Integer(
    #     string='Enrollments',
    #     compute='_compute_enrollment_count',
    #     store=True
    # )
    #
    # student_count = fields.Integer(
    #     string='Active Students',
    #     compute='_compute_student_count',
    #     store=True,
    #     help='Students currently enrolled'
    # )

    # ========== PRICING ==========
    price = fields.Monetary(
        string='Price',
        currency_field='currency_id',
        tracking=True,
        help='Course price (0 = free course)'
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )

    is_free = fields.Boolean(
        string='Free Course',
        compute='_compute_is_free',
        store=True
    )

    # ========== RATINGS & REVIEWS (Phase 5+) ==========
    # TODO: Uncomment when lms.review model is created in Phase 5+
    # review_ids = fields.One2many(
    #     'lms.review',
    #     'course_id',
    #     string='Reviews'
    # )
    #
    # rating_average = fields.Float(
    #     string='Average Rating',
    #     compute='_compute_rating',
    #     store=True,
    #     digits=(3, 2),  # e.g., 4.75
    #     help='Average student rating'
    # )
    #
    # rating_count = fields.Integer(
    #     string='Number of Ratings',
    #     compute='_compute_rating',
    #     store=True
    # )

    # ========== CERTIFICATES (Phase 9) ==========
    has_certificate = fields.Boolean(
        string='Issues Certificate',
        default=True,
        help='Students receive certificate upon completion'
    )

    # TODO: Uncomment when lms.certificate.template model is created in Phase 9
    # certificate_template_id = fields.Many2one(
    #     'lms.certificate.template',
    #     string='Certificate Template',
    #     help='Template used for certificate generation'
    # )

    # ========== PREREQUISITES ==========
    prerequisite_ids = fields.Many2many(
        'lms.course',
        'lms_course_prerequisite_rel',
        'course_id',
        'prerequisite_id',
        string='Prerequisites',
        help='Courses required before enrolling'
    )

    prerequisite_count = fields.Integer(
        string='Prerequisites',
        compute='_compute_prerequisite_count'
    )

    # ========== MEDIA ==========
    cover_image = fields.Binary(
        string='Cover Image',
        attachment=True,
        help='Course thumbnail (recommended: 1280x720)'
    )

    cover_image_filename = fields.Char(string='Cover Image Filename')

    # ========== METADATA ==========
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)
    color = fields.Integer(string='Color Index', default=0, help='Color for Kanban view')

    # ========== COMPUTED METHODS ==========

    @api.depends('chapter_ids')
    def _compute_chapter_count(self):
        for course in self:
            course.chapter_count = len(course.chapter_ids)

    @api.depends('chapter_ids.lesson_ids')
    def _compute_lesson_count(self):
        for course in self:
            course.lesson_count = len(course.mapped('chapter_ids.lesson_ids'))

    # TODO: Uncomment when enrollment and review models are created
    # @api.depends('enrollment_ids')
    # def _compute_enrollment_count(self):
    #     for course in self:
    #         course.enrollment_count = len(course.enrollment_ids)
    #
    # @api.depends('enrollment_ids.state')
    # def _compute_student_count(self):
    #     for course in self:
    #         course.student_count = len(course.enrollment_ids.filtered(
    #             lambda e: e.state in ['enrolled', 'in_progress']
    #         ))
    #
    # @api.depends('review_ids.rating')
    # def _compute_rating(self):
    #     for course in self:
    #         if course.review_ids:
    #             ratings = course.review_ids.mapped('rating')
    #             course.rating_average = sum(ratings) / len(ratings)
    #             course.rating_count = len(ratings)
    #         else:
    #             course.rating_average = 0.0
    #             course.rating_count = 0

    @api.depends('price')
    def _compute_is_free(self):
        for course in self:
            course.is_free = course.price == 0

    @api.depends('prerequisite_ids')
    def _compute_prerequisite_count(self):
        for course in self:
            course.prerequisite_count = len(course.prerequisite_ids)

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Course code must be unique!'),
        ('price_positive', 'check(price >= 0)', 'Price cannot be negative!'),
        ('duration_positive', 'check(duration_hours >= 0)', 'Duration cannot be negative!'),
    ]

    @api.constrains('prerequisite_ids')
    def _check_prerequisite_recursion(self):
        """Prevent course from being its own prerequisite."""
        for course in self:
            if course in course.prerequisite_ids:
                raise ValidationError(_('A course cannot be its own prerequisite!'))

    # ========== CRUD METHODS ==========

    @api.model
    def create(self, vals):
        """Override create to generate course code and set instructor."""
        if vals.get('code', 'New') == 'New':
            vals['code'] = self.env['ir.sequence'].next_by_code('lms.course') or 'New'
        # Set current user as instructor if not specified
        if not vals.get('instructor_id'):
            vals['instructor_id'] = self.env.user.id
        return super(LmsCourse, self).create(vals)

    def write(self, vals):
        """Restrict editing published courses by non-owners."""
        if not self.env.user.has_group('cloud_lms.group_lms_manager'):
            for course in self:
                if course.instructor_id != self.env.user:
                    raise ValidationError(_(
                        'You can only edit your own courses!'
                    ))
        return super(LmsCourse, self).write(vals)

    def unlink(self):
        """Prevent deletion if course has enrollments."""
        for course in self:
            if course.enrollment_count > 0:
                raise ValidationError(_(
                    'Cannot delete course with enrollments! Archive it instead.'
                ))
        return super(LmsCourse, self).unlink()

    # ========== ACTION METHODS ==========

    def action_publish(self):
        """Publish course and make visible to students."""
        for course in self:
            if course.state == 'draft':
                course.write({
                    'state': 'published',
                    'is_published': True,
                    'publish_date': fields.Datetime.now()
                })
                course.message_post(body=_('Course published!'))

    def action_unpublish(self):
        """Unpublish course (hide from students)."""
        for course in self:
            if course.state == 'published':
                course.write({
                    'state': 'draft',
                    'is_published': False
                })
                course.message_post(body=_('Course unpublished!'))

    def action_archive_course(self):
        """Archive course (keep data but mark inactive)."""
        for course in self:
            course.write({'state': 'archived', 'active': False})
            course.message_post(body=_('Course archived!'))

    # ========== SMART BUTTON ACTIONS (Phase 5) ==========

    def action_view_chapters(self):
        """Smart button action to view course chapters."""
        self.ensure_one()
        return {
            'name': _('Chapters'),
            'type': 'ir.actions.act_window',
            'res_model': 'lms.chapter',
            'view_mode': 'tree,form',
            'domain': [('course_id', '=', self.id)],
            'context': {'default_course_id': self.id},
            'target': 'current',
        }

    def action_view_lessons(self):
        """Smart button action to view all lessons in course."""
        self.ensure_one()
        # Get all lessons from all chapters
        lesson_ids = self.mapped('chapter_ids.lesson_ids').ids
        return {
            'name': _('Lessons'),
            'type': 'ir.actions.act_window',
            'res_model': 'lms.lesson',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', lesson_ids)],
            'context': {'default_course_id': self.id},
            'target': 'current',
        }

    # TODO: Uncomment when lms.enrollment model is created in Phase 6
    # def action_view_enrollments(self):
    #     """Smart button action to view course enrollments."""
    #     self.ensure_one()
    #     return {
    #         'name': _('Enrollments'),
    #         'type': 'ir.actions.act_window',
    #         'res_model': 'lms.enrollment',
    #         'view_mode': 'tree,form,kanban',
    #         'domain': [('course_id', '=', self.id)],
    #         'context': {'default_course_id': self.id},
    #         'target': 'current',
    #     }

