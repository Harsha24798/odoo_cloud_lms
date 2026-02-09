# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsLesson(models.Model):
    """
    Individual lessons containing various types of content.
    Can be video, document, text, or quiz.
    """
    _name = 'lms.lesson'
    _description = 'LMS Lesson'
    _order = 'chapter_id, sequence, id'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Lesson Title',
        required=True,
        tracking=True,
        translate=True,
        help='Lesson name visible to students'
    )

    description = fields.Html(
        string='Lesson Description',
        sanitize=True,
        help='Detailed lesson content and instructions'
    )

    # ========== RELATIONSHIPS ==========
    chapter_id = fields.Many2one(
        'lms.chapter',
        string='Chapter',
        required=True,
        ondelete='cascade',
        tracking=True,
        help='Parent chapter'
    )

    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        related='chapter_id.course_id',
        store=True,
        readonly=True,
        help='Course (from chapter)'
    )

    # ========== LESSON TYPE ==========
    lesson_type = fields.Selection([
        ('video', 'Video'),
        ('document', 'Document/PDF'),
        ('text', 'Text Content'),
        ('quiz', 'Quiz'),
        ('scorm', 'SCORM Package')
    ], string='Lesson Type', required=True, default='text', tracking=True,
       help='Type of content for this lesson')

    # ========== VIDEO CONTENT ==========
    video_url = fields.Char(
        string='Video URL',
        help='YouTube, Vimeo, or direct video URL'
    )

    video_type = fields.Selection([
        ('youtube', 'YouTube'),
        ('vimeo', 'Vimeo'),
        ('upload', 'Uploaded Video')
    ], string='Video Source', help='Video platform')

    video_file = fields.Binary(
        string='Video File',
        attachment=True,
        help='Upload video file (max 500MB recommended)'
    )

    video_filename = fields.Char(string='Video Filename')

    # ========== DOCUMENT CONTENT ==========
    document_file = fields.Binary(
        string='Document',
        attachment=True,
        help='Upload PDF, DOC, or other document'
    )

    document_filename = fields.Char(string='Document Filename')

    # ========== TEXT CONTENT ==========
    content_html = fields.Html(
        string='Text Content',
        sanitize=True,
        help='Rich text content for text-based lessons'
    )

    # ========== QUIZ REFERENCE (Phase 8) ==========
    quiz_id = fields.Many2one(
        'lms.quiz',
        string='Quiz',
        ondelete='set null',
        help='Linked quiz for assessment'
    )
    
    quiz_count = fields.Integer(
        string='Quizzes',
        compute='_compute_quiz_count'
    )

    # ========== SETTINGS ==========
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Order within chapter'
    )

    duration_minutes = fields.Float(
        string='Duration (Minutes)',
        digits=(5, 2),
        help='Expected time to complete'
    )

    is_preview = fields.Boolean(
        string='Free Preview',
        default=False,
        help='Available to non-enrolled users'
    )

    is_mandatory = fields.Boolean(
        string='Mandatory',
        default=True,
        help='Required for course completion'
    )

    allow_download = fields.Boolean(
        string='Allow Download',
        default=False,
        help='Students can download content'
    )

    # ========== SCHEDULING (Phase 5) ==========
    scheduled_date = fields.Datetime(
        string='Scheduled Date',
        tracking=True,
        help='When this lesson is scheduled to be available'
    )

    scheduled_end_date = fields.Datetime(
        string='Scheduled End',
        compute='_compute_scheduled_end_date',
        store=True,
        help='Automatically calculated based on scheduled date and duration'
    )

    # ========== PROGRESS TRACKING (Phase 6) ==========
    progress_ids = fields.One2many(
        'lms.lesson.progress',
        'lesson_id',
        string='Progress Records'
    )

    completion_count = fields.Integer(
        string='Completions',
        compute='_compute_completion_count',
        store=True,
        help='Number of students who completed'
    )

    # ========== METADATA ==========
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive'
    )

    # ========== COMPUTED METHODS ==========
    
    def _compute_quiz_count(self):
        for lesson in self:
            lesson.quiz_count = self.env['lms.quiz'].search_count([
                ('lesson_id', '=', lesson.id)
            ])

    @api.depends('progress_ids.is_completed')
    def _compute_completion_count(self):
        """Count students who completed this lesson."""
        for lesson in self:
            lesson.completion_count = len(lesson.progress_ids.filtered('is_completed'))

    @api.depends('scheduled_date', 'duration_minutes')
    def _compute_scheduled_end_date(self):
        """Calculate scheduled end date based on scheduled date and duration."""
        from datetime import timedelta
        for lesson in self:
            if lesson.scheduled_date and lesson.duration_minutes:
                lesson.scheduled_end_date = lesson.scheduled_date + timedelta(minutes=lesson.duration_minutes)
            elif lesson.scheduled_date:
                # Default to 1 hour if no duration specified
                lesson.scheduled_end_date = lesson.scheduled_date + timedelta(hours=1)
            else:
                lesson.scheduled_end_date = False

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('check_duration', 'check(duration_minutes >= 0)',
         'Duration cannot be negative!'),
    ]

    @api.constrains('lesson_type', 'video_url', 'video_file', 'document_file', 'content_html')
    def _check_content_requirements(self):
        """Ensure lesson has appropriate content for its type."""
        for lesson in self:
            if lesson.lesson_type == 'video':
                if not lesson.video_url and not lesson.video_file:
                    raise ValidationError(_(
                        'Video lessons must have either a video URL or uploaded video file!'
                    ))
            elif lesson.lesson_type == 'document':
                if not lesson.document_file:
                    raise ValidationError(_(
                        'Document lessons must have a document file uploaded!'
                    ))
            elif lesson.lesson_type == 'text':
                if not lesson.content_html:
                    raise ValidationError(_(
                        'Text lessons must have content!'
                    ))
            elif lesson.lesson_type == 'quiz':
                if not lesson.quiz_id:
                    raise ValidationError(_(
                        'Quiz lessons must be linked to a quiz!'
                    ))

    # ========== ONCHANGE METHODS ==========

    @api.onchange('lesson_type')
    def _onchange_lesson_type(self):
        """Clear content when changing lesson type."""
        if self.lesson_type == 'video':
            self.document_file = False
            self.content_html = False
            self.quiz_id = False
        elif self.lesson_type == 'document':
            self.video_url = False
            self.video_file = False
            self.content_html = False
            self.quiz_id = False
        elif self.lesson_type == 'text':
            self.video_url = False
            self.video_file = False
            self.document_file = False
            self.quiz_id = False
        elif self.lesson_type == 'quiz':
            self.video_url = False
            self.video_file = False
            self.document_file = False
            self.content_html = False

    # ========== DISPLAY ==========

    def name_get(self):
        """Display lesson with chapter context."""
        result = []
        for lesson in self:
            name = f"{lesson.chapter_id.name} - {lesson.name}"
            result.append((lesson.id, name))
        return result
