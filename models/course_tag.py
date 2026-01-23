# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields


class LmsCourseTag(models.Model):
    """Tags for categorizing and filtering courses."""
    _name = 'lms.course.tag'
    _description = 'Course Tag'
    _order = 'name'

    name = fields.Char(string='Tag Name', required=True, translate=True)
    color = fields.Integer(string='Color Index', default=0)

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Tag name must be unique!')
    ]
