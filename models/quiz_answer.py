# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LMSQuizAnswer(models.Model):
    _name = 'lms.quiz.answer'
    _description = 'Quiz Answer'
    _order = 'question_id'

    # Relations
    attempt_id = fields.Many2one(
        'lms.quiz.attempt',
        string='Attempt',
        required=True,
        ondelete='cascade',
        readonly=True
    )
    
    question_id = fields.Many2one(
        'lms.quiz.question',
        string='Question',
        required=True,
        ondelete='cascade',
        readonly=True
    )
    
    student_id = fields.Many2one(
        'res.users',
        string='Student',
        related='attempt_id.student_id',
        store=True,
        readonly=True
    )
    
    # Question details (for easy access)
    question_type = fields.Selection(
        related='question_id.question_type',
        readonly=True,
        store=True
    )
    
    question_text = fields.Html(
        related='question_id.question',
        readonly=True
    )
    
    max_points = fields.Float(
        related='question_id.points',
        readonly=True,
        store=True
    )
    
    # Student's Answer - Different fields for different question types
    
    # For Multiple Choice
    selected_option_id = fields.Many2one(
        'lms.quiz.question.option',
        string='Selected Option',
        ondelete='set null',
        help='For single-choice questions'
    )
    
    selected_option_ids = fields.Many2many(
        'lms.quiz.question.option',
        string='Selected Options',
        help='For multiple-choice questions'
    )
    
    # For True/False
    answer_bool = fields.Boolean(
        string='Answer (True/False)'
    )
    
    # For Fill in the Blank / Essay
    answer_text = fields.Text(
        string='Answer (Text)'
    )
    
    # Grading
    is_correct = fields.Boolean(
        string='Correct',
        help='Automatically computed for MCQ/True-False, manually set for essay'
    )
    
    points_earned = fields.Float(
        string='Points Earned',
        default=0.0,
        help='Points awarded for this answer'
    )
    
    is_graded = fields.Boolean(
        string='Graded',
        default=False,
        help='Whether this answer has been graded'
    )
    
    requires_grading = fields.Boolean(
        string='Requires Manual Grading',
        compute='_compute_requires_grading',
        store=True
    )
    
    grader_feedback = fields.Text(
        string='Grader Feedback',
        help='Feedback from instructor for essay questions'
    )
    
    answered_at = fields.Datetime(
        string='Answered At',
        help='When the student submitted this answer'
    )
    
    @api.depends('question_type', 'is_graded')
    def _compute_requires_grading(self):
        for answer in self:
            # Essay questions always require manual grading
            answer.requires_grading = (
                answer.question_type == 'essay' and 
                not answer.is_graded
            )
    
    def action_auto_grade(self):
        """Automatically grade the answer if possible"""
        for answer in self:
            # Skip if already graded
            if answer.is_graded:
                continue
            
            # Get the answer value based on question type
            if answer.question_type == 'multiple_choice':
                # Single option
                if answer.selected_option_id:
                    answer_value = answer.selected_option_id.id
                # Multiple options
                elif answer.selected_option_ids:
                    answer_value = answer.selected_option_ids.ids
                else:
                    answer_value = None
                    
            elif answer.question_type == 'true_false':
                answer_value = answer.answer_bool
                
            elif answer.question_type == 'fill_blank':
                answer_value = answer.answer_text or ''
                
            elif answer.question_type == 'essay':
                # Essay questions require manual grading
                continue
            
            else:
                continue
            
            # Check answer using question's check_answer method
            if answer_value is not None:
                is_correct, points_earned = answer.question_id.check_answer(answer_value)
                
                if is_correct is not None:  # None means manual grading required
                    answer.write({
                        'is_correct': is_correct,
                        'points_earned': points_earned,
                        'is_graded': True
                    })
    
    def action_manual_grade(self, points, feedback=''):
        """Manually grade an answer (for essay questions)"""
        self.ensure_one()
        
        if points < 0 or points > self.max_points:
            raise ValidationError(
                _('Points must be between 0 and %s') % self.max_points
            )
        
        self.write({
            'points_earned': points,
            'is_correct': points >= (self.max_points * 0.7),  # 70% threshold
            'is_graded': True,
            'grader_feedback': feedback
        })
    
    @api.constrains('selected_option_id', 'question_id')
    def _check_option_belongs_to_question(self):
        for answer in self:
            if answer.selected_option_id:
                if answer.selected_option_id.question_id != answer.question_id:
                    raise ValidationError(_('Selected option does not belong to this question'))
    
    @api.constrains('selected_option_ids', 'question_id')
    def _check_options_belong_to_question(self):
        for answer in self:
            if answer.selected_option_ids:
                for option in answer.selected_option_ids:
                    if option.question_id != answer.question_id:
                        raise ValidationError(_('Selected options must belong to this question'))
    
    def name_get(self):
        result = []
        for answer in self:
            name = f"{answer.student_id.name} - Q{answer.question_id.sequence}"
            if answer.is_graded:
                name += f" ({answer.points_earned}/{answer.max_points}pts)"
            result.append((answer.id, name))
        return result
