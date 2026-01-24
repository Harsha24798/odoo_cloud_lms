# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LmsCourseCategory(models.Model):
    """
    Course categories for organizing courses into subjects/topics.
    Supports hierarchical structure (parent-child categories).
    """
    _name = 'lms.course.category'
    _description = 'LMS Course Category'
    _order = 'sequence, name'  # Default sorting
    _parent_name = 'parent_id'  # For hierarchy
    _parent_store = True  # Optimizes hierarchical queries

    # Basic Information
    name = fields.Char(
        string='Category Name',
        required=True,
        translate=True,  # Multi-language support
        help='Category display name (e.g., Programming, Business)'
    )

    code = fields.Char(
        string='Category Code',
        size=20,
        help='Short code for category (e.g., PROG, BUS)'
    )

    description = fields.Text(
        string='Description',
        translate=True,
        help='Detailed category description'
    )

    # Hierarchy (Parent-Child Structure)
    parent_id = fields.Many2one(
        'lms.course.category',
        string='Parent Category',
        ondelete='restrict',  # Cannot delete if has children
        index=True,
        help='Parent category for creating hierarchy'
    )

    parent_path = fields.Char(
        index=True,
        help='Internal field for hierarchy optimization'
    )

    child_ids = fields.One2many(
        'lms.course.category',
        'parent_id',
        string='Subcategories',
        help='Child categories under this category'
    )

    # Relationships
    course_ids = fields.One2many(
        'lms.course',
        'category_id',
        string='Courses',
        help='All courses in this category'
    )

    # Computed Fields
    course_count = fields.Integer(
        string='Number of Courses',
        compute='_compute_course_count',
        store=True,
        help='Total courses in this category'
    )

    # UI Customization
    icon = fields.Char(
        string='Icon Class',
        default='fa-folder',
        help='FontAwesome icon class (e.g., fa-laptop, fa-book)'
    )

    color = fields.Integer(
        string='Color Index',
        default=0,
        help='Color for UI display (0-11)'
    )

    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Display order (lower = higher priority)'
    )

    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive category'
    )

    # Computed Methods
    @api.depends('course_ids')
    def _compute_course_count(self):
        """Calculate number of courses in category."""
        for category in self:
            category.course_count = len(category.course_ids)

    # Constraints
    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Category name must be unique!'),
        ('code_unique', 'unique(code)', 'Category code must be unique!'),
    ]

    @api.constrains('parent_id')
    def _check_parent_recursion(self):
        """Prevent circular parent-child relationships."""
        if not self._check_recursion():
            raise ValidationError('Error! You cannot create recursive categories.')

    # Display Name
    def name_get(self):
        """
        Customize how category name appears in dropdowns/forms.
        Shows full path for subcategories.
        """
        result = []
        for category in self:
            if category.parent_id:
                name = f"{category.parent_id.name} / {category.name}"
            else:
                name = category.name
            result.append((category.id, name))
        return result
