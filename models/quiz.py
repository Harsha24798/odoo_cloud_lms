# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LMSQuiz(models.Model):
    _name = 'lms.quiz'
    _description = 'LMS Quiz'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, id'

    # Basic Information
    name = fields.Char(
        string='Quiz Title',
        required=True,
        tracking=True,
        help='The title of the quiz'
    )
    
    description = fields.Html(
        string='Description',
        help='Quiz instructions and description'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Order of quiz in the lesson'
    )
    
    # Quiz Configuration
    passing_score = fields.Float(
        string='Passing Score (%)',
        default=70.0,
        required=True,
        tracking=True,
        help='Minimum percentage required to pass the quiz'
    )
    
    time_limit = fields.Integer(
        string='Time Limit (minutes)',
        default=0,
        help='Time limit in minutes. 0 = No limit'
    )
    
    max_attempts = fields.Integer(
        string='Maximum Attempts',
        default=0,
        help='Maximum number of attempts allowed. 0 = Unlimited'
    )
    
    shuffle_questions = fields.Boolean(
        string='Shuffle Questions',
        default=False,
        help='Randomize question order for each attempt'
    )
    
    shuffle_options = fields.Boolean(
        string='Shuffle Options',
        default=False,
        help='Randomize answer options for MCQ questions'
    )
    
    show_correct_answers = fields.Boolean(
        string='Show Correct Answers',
        default=True,
        help='Show correct answers after completion'
    )
    
    allow_review = fields.Boolean(
        string='Allow Review',
        default=True,
        help='Allow students to review their attempts'
    )
    
    # Relations
    lesson_id = fields.Many2one(
        'lms.lesson',
        string='Lesson',
        ondelete='cascade',
        help='The lesson this quiz belongs to'
    )
    
    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        related='lesson_id.course_id',
        store=True,
        readonly=True
    )
    
    question_ids = fields.One2many(
        'lms.quiz.question',
        'quiz_id',
        string='Questions',
        copy=True
    )
    
    attempt_ids = fields.One2many(
        'lms.quiz.attempt',
        'quiz_id',
        string='Attempts'
    )
    
    # Computed Fields
    question_count = fields.Integer(
        string='Questions',
        compute='_compute_question_count',
        store=True
    )
    
    total_points = fields.Float(
        string='Total Points',
        compute='_compute_total_points',
        store=True
    )
    
    attempt_count = fields.Integer(
        string='Attempts',
        compute='_compute_attempt_count'
    )
    
    avg_score = fields.Float(
        string='Average Score (%)',
        compute='_compute_avg_score',
        digits=(5, 2)
    )
    
    pass_rate = fields.Float(
        string='Pass Rate (%)',
        compute='_compute_pass_rate',
        digits=(5, 2)
    )
    
    # State Management
    state = fields.Selection([
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived')
    ], string='Status', default='draft', required=True, tracking=True)
    
    active = fields.Boolean(default=True)
    
    # Metadata
    create_date = fields.Datetime(readonly=True)
    write_date = fields.Datetime(readonly=True)
    
    # Constraints
    _sql_constraints = [
        ('passing_score_check', 'CHECK(passing_score >= 0 AND passing_score <= 100)',
         'Passing score must be between 0 and 100'),
        ('time_limit_check', 'CHECK(time_limit >= 0)',
         'Time limit cannot be negative'),
        ('max_attempts_check', 'CHECK(max_attempts >= 0)',
         'Maximum attempts cannot be negative'),
    ]
    
    @api.depends('question_ids')
    def _compute_question_count(self):
        for quiz in self:
            quiz.question_count = len(quiz.question_ids)
    
    @api.depends('question_ids.points')
    def _compute_total_points(self):
        for quiz in self:
            quiz.total_points = sum(quiz.question_ids.mapped('points'))
    
    def _compute_attempt_count(self):
        for quiz in self:
            quiz.attempt_count = len(quiz.attempt_ids)
    
    def _compute_avg_score(self):
        for quiz in self:
            completed_attempts = quiz.attempt_ids.filtered(lambda a: a.state == 'completed')
            if completed_attempts:
                quiz.avg_score = sum(completed_attempts.mapped('score_percentage')) / len(completed_attempts)
            else:
                quiz.avg_score = 0.0
    
    def _compute_pass_rate(self):
        for quiz in self:
            completed_attempts = quiz.attempt_ids.filtered(lambda a: a.state == 'completed')
            if completed_attempts:
                passed = completed_attempts.filtered(lambda a: a.passed)
                quiz.pass_rate = (len(passed) / len(completed_attempts)) * 100
            else:
                quiz.pass_rate = 0.0
    
    @api.constrains('passing_score')
    def _check_passing_score(self):
        for quiz in self:
            if quiz.passing_score < 0 or quiz.passing_score > 100:
                raise ValidationError(_('Passing score must be between 0 and 100'))
    
    @api.constrains('question_ids')
    def _check_questions(self):
        for quiz in self:
            if quiz.state == 'published' and not quiz.question_ids:
                raise ValidationError(_('A published quiz must have at least one question'))
    
    def action_publish(self):
        """Publish the quiz"""
        for quiz in self:
            if not quiz.question_ids:
                raise ValidationError(_('Cannot publish a quiz without questions'))
            quiz.write({'state': 'published'})
            quiz.message_post(body=_('Quiz published'))
    
    def action_draft(self):
        """Set quiz to draft"""
        self.write({'state': 'draft'})
        self.message_post(body=_('Quiz set to draft'))
    
    def action_archive_quiz(self):
        """Archive the quiz"""
        self.write({'state': 'archived', 'active': False})
        self.message_post(body=_('Quiz archived'))
    
    def action_view_attempts(self):
        """View all attempts for this quiz"""
        self.ensure_one()
        return {
            'name': _('Quiz Attempts'),
            'type': 'ir.actions.act_window',
            'res_model': 'lms.quiz.attempt',
            'view_mode': 'tree,form',
            'domain': [('quiz_id', '=', self.id)],
            'context': {'default_quiz_id': self.id},
        }
    
    def action_start_attempt(self):
        """Start a new quiz attempt (for students)"""
        self.ensure_one()
        
        # Check if quiz is published
        if self.state != 'published':
            raise ValidationError(_('This quiz is not available'))
        
        # Check attempt limit
        if self.max_attempts > 0:
            user_attempts = self.attempt_ids.filtered(
                lambda a: a.student_id == self.env.user and a.state == 'completed'
            )
            if len(user_attempts) >= self.max_attempts:
                raise ValidationError(
                    _('You have reached the maximum number of attempts (%s)') % self.max_attempts
                )
        
        # Check if there's an in-progress attempt
        in_progress = self.attempt_ids.filtered(
            lambda a: a.student_id == self.env.user and a.state == 'in_progress'
        )
        if in_progress:
            attempt = in_progress[0]
        else:
            # Create new attempt
            attempt = self.env['lms.quiz.attempt'].create({
                'quiz_id': self.id,
                'student_id': self.env.user.id,
            })
            attempt.action_start()
        
        return {
            'name': _('Take Quiz: %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'lms.quiz.attempt',
            'res_id': attempt.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def name_get(self):
        result = []
        for quiz in self:
            name = quiz.name
            if quiz.lesson_id:
                name = f"{quiz.lesson_id.name} - {name}"
            result.append((quiz.id, name))
        return result
