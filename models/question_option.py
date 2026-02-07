# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LMSQuizQuestionOption(models.Model):
    _name = 'lms.quiz.question.option'
    _description = 'Quiz Question Option'
    _order = 'sequence, id'

    question_id = fields.Many2one(
        'lms.quiz.question',
        string='Question',
        required=True,
        ondelete='cascade'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Option order'
    )
    
    option_text = fields.Char(
        string='Option',
        required=True,
        help='The answer option text'
    )
    
    is_correct = fields.Boolean(
        string='Correct Answer',
        default=False,
        help='Check if this is a correct answer'
    )
    
    explanation = fields.Text(
        string='Explanation',
        help='Optional explanation for this option'
    )
    
    # For tracking which option students selected
    answer_ids = fields.One2many(
        'lms.quiz.answer',
        'selected_option_id',
        string='Selected By'
    )
    
    selection_count = fields.Integer(
        string='Times Selected',
        compute='_compute_selection_count'
    )
    
    def _compute_selection_count(self):
        for option in self:
            option.selection_count = len(option.answer_ids)
    
    def name_get(self):
        result = []
        for option in self:
            name = option.option_text[:50] + '...' if len(option.option_text) > 50 else option.option_text
            if option.is_correct:
                name = f"✓ {name}"
            result.append((option.id, name))
        return result
