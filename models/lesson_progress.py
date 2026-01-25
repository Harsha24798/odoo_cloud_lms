# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsLessonProgress(models.Model):
    """
    Track individual lesson completion progress for each student enrollment.
    Records completion status, time spent, and learning analytics.
    """
    _name = 'lms.lesson.progress'
    _description = 'Lesson Progress Tracking'
    _order = 'last_accessed desc, id desc'
    _rec_name = 'display_name'

    # ========== BASIC INFORMATION ==========
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True
    )

    enrollment_id = fields.Many2one(
        'lms.enrollment',
        string='Enrollment',
        required=True,
        ondelete='cascade',
        index=True,
        help='Related enrollment'
    )

    lesson_id = fields.Many2one(
        'lms.lesson',
        string='Lesson',
        required=True,
        ondelete='cascade',
        index=True,
        help='Lesson being tracked'
    )

    # ========== RELATED FIELDS ==========
    student_id = fields.Many2one(
        'res.users',
        string='Student',
        related='enrollment_id.student_id',
        store=True,
        readonly=True,
        index=True
    )

    student_name = fields.Char(
        string='Student Name',
        related='enrollment_id.student_name',
        store=True,
        readonly=True
    )

    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        related='lesson_id.course_id',
        store=True,
        readonly=True,
        index=True
    )

    lesson_name = fields.Char(
        string='Lesson Name',
        related='lesson_id.name',
        store=True,
        readonly=True
    )

    chapter_id = fields.Many2one(
        'lms.chapter',
        string='Chapter',
        related='lesson_id.chapter_id',
        store=True,
        readonly=True
    )

    # ========== COMPLETION TRACKING ==========
    is_completed = fields.Boolean(
        string='Completed',
        default=False,
        tracking=True,
        help='Whether the lesson is completed'
    )

    completion_date = fields.Datetime(
        string='Completion Date',
        readonly=True,
        help='Date when lesson was marked complete'
    )

    completion_percentage = fields.Float(
        string='Completion %',
        default=0.0,
        help='Completion percentage for partial progress'
    )

    # ========== TIME TRACKING ==========
    time_spent = fields.Float(
        string='Time Spent (Hours)',
        default=0.0,
        help='Total time spent on this lesson in hours'
    )

    last_accessed = fields.Datetime(
        string='Last Accessed',
        default=fields.Datetime.now,
        help='Last time student accessed this lesson'
    )

    first_accessed = fields.Datetime(
        string='First Accessed',
        readonly=True,
        help='First time student accessed this lesson'
    )

    access_count = fields.Integer(
        string='Access Count',
        default=0,
        help='Number of times student accessed this lesson'
    )

    # ========== VIDEO TRACKING ==========
    video_position = fields.Float(
        string='Video Position (seconds)',
        default=0.0,
        help='Resume position for video lessons'
    )

    video_watched_percentage = fields.Float(
        string='Video Watched %',
        default=0.0,
        help='Percentage of video watched'
    )

    # ========== QUIZ TRACKING (Phase 8) ==========
    quiz_score = fields.Float(
        string='Quiz Score',
        help='Score achieved in lesson quiz'
    )

    quiz_passed = fields.Boolean(
        string='Quiz Passed',
        default=False,
        help='Whether student passed the quiz'
    )

    quiz_attempts = fields.Integer(
        string='Quiz Attempts',
        default=0,
        help='Number of quiz attempts'
    )

    # ========== NOTES & BOOKMARKS ==========
    student_notes = fields.Text(
        string='Student Notes',
        help='Personal notes taken by student'
    )

    is_bookmarked = fields.Boolean(
        string='Bookmarked',
        default=False,
        help='Student bookmarked this lesson'
    )

    # ========== METADATA ==========
    active = fields.Boolean(string='Active', default=True)

    # ========== COMPUTED METHODS ==========

    @api.depends('lesson_name', 'student_name')
    def _compute_display_name(self):
        for progress in self:
            progress.display_name = f"{progress.lesson_name} - {progress.student_name}"

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('enrollment_lesson_unique',
         'unique(enrollment_id, lesson_id)',
         'Progress tracking already exists for this lesson and enrollment!'),
        ('completion_valid',
         'check(completion_percentage >= 0 AND completion_percentage <= 100)',
         'Completion percentage must be between 0 and 100!'),
        ('time_positive',
         'check(time_spent >= 0)',
         'Time spent cannot be negative!'),
    ]

    # ========== CRUD METHODS ==========

    @api.model
    def create(self, vals):
        """Override create to set first_accessed."""
        if 'first_accessed' not in vals:
            vals['first_accessed'] = fields.Datetime.now()
        
        progress = super(LmsLessonProgress, self).create(vals)
        
        # Trigger enrollment progress recalculation
        if progress.enrollment_id:
            progress.enrollment_id._compute_progress()
        
        return progress

    def write(self, vals):
        """Track changes and update enrollment progress."""
        result = super(LmsLessonProgress, self).write(vals)
        
        # If completion status changed, update enrollment
        if 'is_completed' in vals:
            for progress in self:
                if progress.enrollment_id:
                    progress.enrollment_id._compute_progress()
        
        return result

    def unlink(self):
        """Update enrollment progress after deletion."""
        enrollments = self.mapped('enrollment_id')
        result = super(LmsLessonProgress, self).unlink()
        
        # Recalculate progress for affected enrollments
        for enrollment in enrollments:
            enrollment._compute_progress()
        
        return result

    # ========== ACTION METHODS ==========

    def action_mark_complete(self):
        """Mark lesson as completed."""
        for progress in self:
            if not progress.is_completed:
                progress.write({
                    'is_completed': True,
                    'completion_date': fields.Datetime.now(),
                    'completion_percentage': 100.0
                })
                
                # Post message to enrollment
                if progress.enrollment_id:
                    progress.enrollment_id.message_post(
                        body=_('Lesson completed: %s', progress.lesson_name)
                    )

    def action_mark_incomplete(self):
        """Mark lesson as incomplete."""
        for progress in self:
            if progress.is_completed:
                progress.write({
                    'is_completed': False,
                    'completion_date': False,
                    'completion_percentage': 0.0
                })

    def action_toggle_bookmark(self):
        """Toggle bookmark status."""
        for progress in self:
            progress.is_bookmarked = not progress.is_bookmarked

    # ========== TRACKING METHODS ==========

    @api.model
    def track_lesson_access(self, lesson_id, enrollment_id):
        """
        Track when a student accesses a lesson.
        Creates progress record if doesn't exist.
        """
        progress = self.search([
            ('lesson_id', '=', lesson_id),
            ('enrollment_id', '=', enrollment_id)
        ], limit=1)

        if not progress:
            # Create new progress record
            progress = self.create({
                'lesson_id': lesson_id,
                'enrollment_id': enrollment_id,
                'last_accessed': fields.Datetime.now(),
                'access_count': 1
            })
        else:
            # Update existing record
            progress.write({
                'last_accessed': fields.Datetime.now(),
                'access_count': progress.access_count + 1
            })

        return progress

    def update_video_position(self, position, watched_percentage=None):
        """Update video watching position and progress."""
        self.ensure_one()
        
        vals = {'video_position': position}
        
        if watched_percentage is not None:
            vals['video_watched_percentage'] = watched_percentage
            
            # Auto-complete if watched > 90%
            if watched_percentage >= 90 and not self.is_completed:
                vals.update({
                    'is_completed': True,
                    'completion_date': fields.Datetime.now(),
                    'completion_percentage': 100.0
                })
        
        self.write(vals)

    def add_time_spent(self, minutes):
        """Add time spent on lesson."""
        self.ensure_one()
        self.time_spent += (minutes / 60.0)  # Convert to hours

    # ========== REPORTING METHODS ==========

    @api.model
    def get_student_progress_summary(self, enrollment_id):
        """Get progress summary for a student enrollment."""
        progress_records = self.search([('enrollment_id', '=', enrollment_id)])
        
        total_lessons = len(progress_records)
        completed_lessons = len(progress_records.filtered('is_completed'))
        total_time = sum(progress_records.mapped('time_spent'))
        
        return {
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'pending_lessons': total_lessons - completed_lessons,
            'completion_percentage': (completed_lessons / total_lessons * 100) if total_lessons else 0,
            'total_time_spent': total_time,
            'last_activity': max(progress_records.mapped('last_accessed')) if progress_records else False
        }

    @api.model
    def get_next_lesson(self, enrollment_id):
        """Get next uncompleted lesson for student."""
        progress_records = self.search([
            ('enrollment_id', '=', enrollment_id),
            ('is_completed', '=', False)
        ], order='chapter_id, lesson_id', limit=1)
        
        return progress_records.lesson_id if progress_records else False
