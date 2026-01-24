# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsChapter(models.Model):
    """
    Course chapters/modules that contain lessons.
    Provides organization structure for course content.
    """
    _name = 'lms.chapter'
    _description = 'LMS Chapter'
    _order = 'course_id, sequence, id'
    _inherit = ['mail.thread']

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Chapter Title',
        required=True,
        tracking=True,
        translate=True,
        help='Chapter/module title'
    )

    description = fields.Html(
        string='Chapter Overview',
        sanitize=True,
        help='Brief description of chapter content'
    )

    # ========== RELATIONSHIPS ==========
    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        required=True,
        ondelete='cascade',
        tracking=True,
        help='Parent course'
    )

    lesson_ids = fields.One2many(
        'lms.lesson',
        'chapter_id',
        string='Lessons',
        help='Lessons in this chapter'
    )

    # ========== COMPUTED FIELDS ==========
    lesson_count = fields.Integer(
        string='Number of Lessons',
        compute='_compute_lesson_count',
        store=True,
        help='Total lessons in chapter'
    )

    duration_minutes = fields.Float(
        string='Total Duration (Minutes)',
        compute='_compute_duration',
        store=True,
        help='Sum of all lesson durations'
    )

    # ========== SETTINGS ==========
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Display order within course'
    )

    is_locked = fields.Boolean(
        string='Locked',
        default=False,
        help='Requires completion of previous chapter'
    )

    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive'
    )

    # ========== COMPUTED METHODS ==========

    @api.depends('lesson_ids')
    def _compute_lesson_count(self):
        """Count lessons in chapter."""
        for chapter in self:
            chapter.lesson_count = len(chapter.lesson_ids)

    @api.depends('lesson_ids.duration_minutes')
    def _compute_duration(self):
        """Calculate total duration of all lessons."""
        for chapter in self:
            chapter.duration_minutes = sum(chapter.lesson_ids.mapped('duration_minutes'))

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('check_duration', 'check(duration_minutes >= 0)', 'Duration cannot be negative!'),
    ]

    # ========== DISPLAY ==========

    def name_get(self):
        """Display chapter with sequence number."""
        result = []
        for chapter in self:
            name = f"Chapter {chapter.sequence}: {chapter.name}"
            result.append((chapter.id, name))
        return result
