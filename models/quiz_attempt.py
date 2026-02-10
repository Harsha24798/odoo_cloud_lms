# -*- coding: utf-8 -*-

import logging
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class LMSQuizAttempt(models.Model):
    _name = 'lms.quiz.attempt'
    _description = 'Quiz Attempt'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'start_time desc, id desc'

    # Basic Information
    quiz_id = fields.Many2one(
        'lms.quiz',
        string='Quiz',
        required=True,
        ondelete='cascade',
        readonly=True
    )
    
    student_id = fields.Many2one(
        'res.users',
        string='Student',
        required=True,
        default=lambda self: self.env.user,
        ondelete='cascade',
        readonly=True
    )
    
    enrollment_id = fields.Many2one(
        'lms.enrollment',
        string='Enrollment',
        compute='_compute_enrollment',
        store=True
    )
    
    # Timing
    start_time = fields.Datetime(
        string='Started At',
        readonly=True,
        tracking=True
    )
    
    end_time = fields.Datetime(
        string='Completed At',
        readonly=True,
        tracking=True
    )
    
    time_limit_end = fields.Datetime(
        string='Time Limit Ends At',
        compute='_compute_time_limit_end',
        store=True
    )
    
    duration = fields.Integer(
        string='Duration (minutes)',
        compute='_compute_duration',
        store=True,
        help='Time taken to complete the quiz'
    )
    
    time_remaining = fields.Integer(
        string='Time Remaining (minutes)',
        compute='_compute_time_remaining',
        help='Remaining time if quiz has time limit'
    )
    
    # Scoring
    answer_ids = fields.One2many(
        'lms.quiz.answer',
        'attempt_id',
        string='Answers'
    )
    
    total_points = fields.Float(
        string='Total Points',
        related='quiz_id.total_points',
        readonly=True
    )
    
    score = fields.Float(
        string='Score (Points)',
        compute='_compute_score',
        store=True,
        tracking=True
    )
    
    score_percentage = fields.Float(
        string='Score (%)',
        compute='_compute_score',
        store=True,
        digits=(5, 2),
        tracking=True
    )
    
    passed = fields.Boolean(
        string='Passed',
        compute='_compute_passed',
        store=True,
        tracking=True
    )
    
    # Progress
    answered_count = fields.Integer(
        string='Answered',
        compute='_compute_progress'
    )
    
    total_questions = fields.Integer(
        string='Total Questions',
        compute='_compute_progress'
    )
    
    progress_percentage = fields.Float(
        string='Progress (%)',
        compute='_compute_progress',
        digits=(5, 2)
    )
    
    # State
    state = fields.Selection([
        ('draft', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('expired', 'Time Expired')
    ], string='Status', default='draft', required=True, tracking=True, readonly=True)
    
    # Grading (for essay questions)
    requires_grading = fields.Boolean(
        string='Requires Manual Grading',
        compute='_compute_requires_grading',
        store=True
    )
    
    graded_by = fields.Many2one(
        'res.users',
        string='Graded By',
        readonly=True
    )
    
    grading_date = fields.Datetime(
        string='Graded On',
        readonly=True
    )
    
    instructor_notes = fields.Text(
        string='Instructor Notes'
    )
    
    @api.depends('quiz_id', 'student_id')
    def _compute_enrollment(self):
        for attempt in self:
            if attempt.quiz_id and attempt.quiz_id.course_id and attempt.student_id:
                enrollment = self.env['lms.enrollment'].search([
                    ('course_id', '=', attempt.quiz_id.course_id.id),
                    ('student_id', '=', attempt.student_id.id)
                ], limit=1)
                attempt.enrollment_id = enrollment
            else:
                attempt.enrollment_id = False
    
    @api.depends('start_time', 'quiz_id.time_limit')
    def _compute_time_limit_end(self):
        for attempt in self:
            if attempt.start_time and attempt.quiz_id.time_limit > 0:
                attempt.time_limit_end = attempt.start_time + timedelta(minutes=attempt.quiz_id.time_limit)
            else:
                attempt.time_limit_end = False
    
    @api.depends('start_time', 'end_time')
    def _compute_duration(self):
        for attempt in self:
            if attempt.start_time and attempt.end_time:
                delta = attempt.end_time - attempt.start_time
                attempt.duration = int(delta.total_seconds() / 60)
            else:
                attempt.duration = 0
    
    def _compute_time_remaining(self):
        for attempt in self:
            if attempt.state == 'in_progress' and attempt.time_limit_end:
                delta = attempt.time_limit_end - datetime.now()
                if delta.total_seconds() > 0:
                    attempt.time_remaining = int(delta.total_seconds() / 60)
                else:
                    attempt.time_remaining = 0
                    # Auto-submit if time expired
                    if attempt.state == 'in_progress':
                        attempt.action_submit()
            else:
                attempt.time_remaining = 0
    
    @api.depends('answer_ids.points_earned', 'quiz_id.total_points')
    def _compute_score(self):
        for attempt in self:
            # Only count graded answers (is_correct is not None)
            graded_answers = attempt.answer_ids.filtered(lambda a: a.is_correct is not None)
            attempt.score = sum(graded_answers.mapped('points_earned'))
            
            if attempt.total_points > 0:
                attempt.score_percentage = (attempt.score / attempt.total_points) * 100
            else:
                attempt.score_percentage = 0.0
    
    @api.depends('score_percentage', 'quiz_id.passing_score')
    def _compute_passed(self):
        for attempt in self:
            if attempt.state == 'completed':
                attempt.passed = attempt.score_percentage >= attempt.quiz_id.passing_score
            else:
                attempt.passed = False
    
    @api.depends('answer_ids', 'quiz_id.question_ids')
    def _compute_progress(self):
        for attempt in self:
            attempt.total_questions = len(attempt.quiz_id.question_ids)
            attempt.answered_count = len(attempt.answer_ids)
            
            if attempt.total_questions > 0:
                attempt.progress_percentage = (attempt.answered_count / attempt.total_questions) * 100
            else:
                attempt.progress_percentage = 0.0
    
    @api.depends('answer_ids.requires_grading')
    def _compute_requires_grading(self):
        for attempt in self:
            attempt.requires_grading = any(attempt.answer_ids.mapped('requires_grading'))
    
    def action_start(self):
        """Start the quiz attempt"""
        for attempt in self:
            if attempt.state != 'draft':
                raise UserError(_('This attempt has already been started'))
            
            # Create answer records for all questions
            for question in attempt.quiz_id.question_ids:
                self.env['lms.quiz.answer'].create({
                    'attempt_id': attempt.id,
                    'question_id': question.id,
                })
            
            attempt.write({
                'state': 'in_progress',
                'start_time': fields.Datetime.now()
            })
            attempt.message_post(body=_('Quiz attempt started'))
    
    def action_submit(self):
        """Submit the quiz attempt"""
        for attempt in self:
            if attempt.state != 'in_progress':
                raise UserError(_('Only in-progress attempts can be submitted'))
            
            # Auto-grade all answers
            for answer in attempt.answer_ids:
                if not answer.is_graded:
                    answer.action_auto_grade()
            
            # Check if time expired
            if attempt.time_limit_end and datetime.now() > attempt.time_limit_end:
                state = 'expired'
            else:
                state = 'completed'
            
            attempt.write({
                'state': state,
                'end_time': fields.Datetime.now()
            })
            
            # Mark lesson progress as completed if passed
            if attempt.passed and attempt.enrollment_id and attempt.quiz_id.lesson_id:
                progress = self.env['lms.lesson.progress'].search([
                    ('enrollment_id', '=', attempt.enrollment_id.id),
                    ('lesson_id', '=', attempt.quiz_id.lesson_id.id)
                ], limit=1)
                if progress and not progress.is_completed:
                    progress.action_mark_complete()
            
            attempt.message_post(body=_('Quiz submitted - Score: %.2f%%') % attempt.score_percentage)
    
    def action_grade(self):
        """Manual grading for essay questions"""
        self.ensure_one()
        return {
            'name': _('Grade Quiz Attempt'),
            'type': 'ir.actions.act_window',
            'res_model': 'lms.quiz.attempt',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_complete_grading(self):
        """Mark grading as complete"""
        for attempt in self:
            attempt.write({
                'graded_by': self.env.user.id,
                'grading_date': fields.Datetime.now()
            })
            attempt.message_post(body=_('Grading completed by %s') % self.env.user.name)
    
    @api.model
    def _cron_expire_quiz_attempts(self):
        """Scheduled action to auto-expire quiz attempts that exceed time limit"""
        now = datetime.now()
        expired_attempts = self.search([
            ('state', '=', 'in_progress'),
            ('time_limit_end', '!=', False),
            ('time_limit_end', '<', now)
        ])
        
        for attempt in expired_attempts:
            try:
                attempt.action_submit()
                attempt.message_post(body=_('Quiz auto-submitted due to time expiration'))
            except Exception as e:
                # Log error but continue processing other attempts
                _logger.warning(f"Failed to auto-expire quiz attempt {attempt.id}: {str(e)}")
        
        return len(expired_attempts)
    
    def action_review(self):
        """Open attempt in review mode (read-only)"""
        self.ensure_one()
        
        if not self.quiz_id.allow_review and self.student_id != self.env.user:
            raise UserError(_('Review is not allowed for this quiz'))
        
        return {
            'name': _('Review Quiz: %s') % self.quiz_id.name,
            'type': 'ir.actions.act_window',
            'res_model': 'lms.quiz.attempt',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
            'flags': {'mode': 'readonly'},
            'context': {
                'review_mode': True,
                'show_correct_answers': self.quiz_id.show_correct_answers
            }
        }
    
    def name_get(self):
        result = []
        for attempt in self:
            name = f"{attempt.student_id.name} - {attempt.quiz_id.name}"
            if attempt.state == 'completed':
                name += f" ({attempt.score_percentage:.1f}%)"
            result.append((attempt.id, name))
        return result
