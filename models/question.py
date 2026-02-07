# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LMSQuizQuestion(models.Model):
    _name = 'lms.quiz.question'
    _description = 'Quiz Question'
    _order = 'sequence, id'

    # Basic Information
    quiz_id = fields.Many2one(
        'lms.quiz',
        string='Quiz',
        required=True,
        ondelete='cascade'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Question order in the quiz'
    )
    
    question_type = fields.Selection([
        ('multiple_choice', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('essay', 'Essay'),
        ('fill_blank', 'Fill in the Blank')
    ], string='Question Type', required=True, default='multiple_choice')
    
    question = fields.Html(
        string='Question',
        required=True,
        help='The question text'
    )
    
    explanation = fields.Html(
        string='Explanation',
        help='Explanation shown after answering (optional)'
    )
    
    points = fields.Float(
        string='Points',
        default=1.0,
        required=True,
        help='Points awarded for correct answer'
    )
    
    # For Multiple Choice Questions
    option_ids = fields.One2many(
        'lms.quiz.question.option',
        'question_id',
        string='Answer Options',
        copy=True
    )
    
    # For True/False Questions
    correct_answer_bool = fields.Boolean(
        string='Correct Answer (True/False)',
        help='For True/False questions'
    )
    
    # For Fill in the Blank / Essay Questions
    correct_answer_text = fields.Text(
        string='Correct Answer (Text)',
        help='For fill-in-the-blank questions. For essay, this is the model answer.'
    )
    
    case_sensitive = fields.Boolean(
        string='Case Sensitive',
        default=False,
        help='For fill-in-the-blank: whether answer matching is case-sensitive'
    )
    
    # Answer tracking
    answer_ids = fields.One2many(
        'lms.quiz.answer',
        'question_id',
        string='Student Answers'
    )
    
    # Computed Fields
    option_count = fields.Integer(
        string='Options',
        compute='_compute_option_count'
    )
    
    answer_count = fields.Integer(
        string='Answers',
        compute='_compute_answer_count'
    )
    
    correct_answer_display = fields.Char(
        string='Correct Answer',
        compute='_compute_correct_answer_display',
        help='Display of correct answer based on question type'
    )
    
    # Constraints
    _sql_constraints = [
        ('points_check', 'CHECK(points > 0)',
         'Points must be greater than 0'),
    ]
    
    def _compute_option_count(self):
        for question in self:
            question.option_count = len(question.option_ids)
    
    def _compute_answer_count(self):
        for question in self:
            question.answer_count = len(question.answer_ids)
    
    @api.depends('question_type', 'option_ids', 'correct_answer_bool', 'correct_answer_text')
    def _compute_correct_answer_display(self):
        for question in self:
            if question.question_type == 'multiple_choice':
                correct = question.option_ids.filtered('is_correct')
                question.correct_answer_display = ', '.join(correct.mapped('option_text')) if correct else 'Not Set'
            elif question.question_type == 'true_false':
                question.correct_answer_display = 'True' if question.correct_answer_bool else 'False'
            elif question.question_type == 'fill_blank':
                question.correct_answer_display = question.correct_answer_text or 'Not Set'
            elif question.question_type == 'essay':
                question.correct_answer_display = 'Manual Grading Required'
            else:
                question.correct_answer_display = ''
    
    @api.constrains('question_type', 'option_ids')
    def _check_options(self):
        for question in self:
            # Only enforce for published quizzes to allow demo data loading
            if question.quiz_id.state == 'published' and question.question_type == 'multiple_choice':
                if len(question.option_ids) < 2:
                    raise ValidationError(_('Multiple choice questions must have at least 2 options'))
                correct_options = question.option_ids.filtered('is_correct')
                if not correct_options:
                    raise ValidationError(_('Multiple choice questions must have at least one correct answer'))
    
    @api.constrains('points')
    def _check_points(self):
        for question in self:
            if question.points <= 0:
                raise ValidationError(_('Points must be greater than 0'))
    
    @api.onchange('question_type')
    def _onchange_question_type(self):
        """Clear irrelevant fields when question type changes"""
        if self.question_type != 'multiple_choice':
            self.option_ids = [(5, 0, 0)]  # Delete all options
        if self.question_type != 'true_false':
            self.correct_answer_bool = False
        if self.question_type not in ['fill_blank', 'essay']:
            self.correct_answer_text = False
    
    def check_answer(self, answer_value):
        """
        Check if the provided answer is correct
        Returns: (is_correct: bool, points_earned: float)
        """
        self.ensure_one()
        
        if self.question_type == 'multiple_choice':
            # answer_value should be option_id or list of option_ids
            if isinstance(answer_value, (list, tuple)):
                selected_ids = set(answer_value)
            else:
                selected_ids = {answer_value}
            
            correct_ids = set(self.option_ids.filtered('is_correct').ids)
            is_correct = selected_ids == correct_ids
            
        elif self.question_type == 'true_false':
            # answer_value should be boolean
            is_correct = bool(answer_value) == self.correct_answer_bool
            
        elif self.question_type == 'fill_blank':
            # answer_value should be string
            student_answer = str(answer_value).strip()
            correct_answer = (self.correct_answer_text or '').strip()
            
            if self.case_sensitive:
                is_correct = student_answer == correct_answer
            else:
                is_correct = student_answer.lower() == correct_answer.lower()
                
        elif self.question_type == 'essay':
            # Essay questions require manual grading
            return (None, 0.0)  # None means needs manual grading
        
        else:
            is_correct = False
        
        points_earned = self.points if is_correct else 0.0
        return (is_correct, points_earned)
    
    def name_get(self):
        result = []
        for question in self:
            # Strip HTML tags for display
            import re
            clean_text = re.sub('<.*?>', '', question.question or '')
            # Limit length
            name = clean_text[:60] + '...' if len(clean_text) > 60 else clean_text
            name = f"Q{question.sequence}: {name}"
            result.append((question.id, name))
        return result
