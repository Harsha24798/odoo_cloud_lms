# Phase 6: Enrollment System

**Duration**: 4 days  
**Complexity**: ⭐⭐⭐⭐ Advanced  
**Prerequisites**: Phase 1-5 completed

---

## 🎯 Learning Objectives

- ✅ Create enrollment model with workflow states
- ✅ Implement enrollment wizard
- ✅ Build student dashboard
- ✅ Handle enrollment validations
- ✅ Understand state management

---

## 🛠️ Implementation

### Step 1: Enrollment Model

**File**: `cloud_lms/models/enrollment.py`

```python
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import timedelta

class LmsEnrollment(models.Model):
    _name = 'lms.enrollment'
    _description = 'Course Enrollment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'enrollment_date desc'

    # Basic Info
    name = fields.Char(string='Enrollment Reference', required=True, copy=False,
                       readonly=True, default='New')
    student_id = fields.Many2one('res.partner', string='Student', required=True,
                                  tracking=True, domain=[('is_company', '=', False)])
    course_id = fields.Many2one('lms.course', string='Course', required=True,
                                 tracking=True)

    # Workflow
    state = fields.Selection([
        ('draft', 'Draft'),
        ('enrolled', 'Enrolled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', string='Status', tracking=True)

    # Dates
    enrollment_date = fields.Datetime(string='Enrollment Date',
                                       default=fields.Datetime.now)
    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date')
    completion_date = fields.Datetime(string='Completion Date', readonly=True)

    # Progress
    progress_percentage = fields.Float(string='Progress %', compute='_compute_progress',
                                        store=True)
    completed_lessons = fields.Integer(string='Completed Lessons',
                                         compute='_compute_progress', store=True)
    total_lessons = fields.Integer(related='course_id.lesson_count', string='Total Lessons')

    # Payment (optional)
    amount_paid = fields.Monetary(string='Amount Paid')
    currency_id = fields.Many2one('res.currency', string='Currency',
                                   default=lambda self: self.env.company.currency_id)

    # Certificate
    certificate_id = fields.Many2one('lms.certificate', string='Certificate',
                                      readonly=True)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('lms.enrollment') or 'New'
        return super(LmsEnrollment, self).create(vals)

    @api.depends('course_id', 'student_id')
    def _compute_progress(self):
        for enrollment in self:
            if enrollment.course_id and enrollment.student_id:
                # This will be implemented in Phase 7
                enrollment.progress_percentage = 0.0
                enrollment.completed_lessons = 0
            else:
                enrollment.progress_percentage = 0.0
                enrollment.completed_lessons = 0

    # Workflow Actions
    def action_enroll(self):
        """Confirm enrollment."""
        for enrollment in self:
            if enrollment.state != 'draft':
                raise ValidationError(_('Only draft enrollments can be confirmed.'))
            enrollment.write({
                'state': 'enrolled',
                'start_date': fields.Date.today()
            })

    def action_start(self):
        """Start the course."""
        for enrollment in self:
            if enrollment.state != 'enrolled':
                raise ValidationError(_('Only enrolled courses can be started.'))
            enrollment.write({'state': 'in_progress'})

    def action_complete(self):
        """Mark as completed."""
        for enrollment in self:
            if enrollment.progress_percentage < 100:
                raise ValidationError(_('Course must be 100% complete.'))
            enrollment.write({
                'state': 'completed',
                'completion_date': fields.Datetime.now()
            })
            # Generate certificate (Phase 9)

    def action_cancel(self):
        """Cancel enrollment."""
        self.write({'state': 'cancelled'})

    @api.constrains('student_id', 'course_id', 'state')
    def _check_duplicate_enrollment(self):
        """Prevent duplicate active enrollments."""
        for enrollment in self:
            if enrollment.state in ['enrolled', 'in_progress']:
                duplicates = self.search([
                    ('student_id', '=', enrollment.student_id.id),
                    ('course_id', '=', enrollment.course_id.id),
                    ('state', 'in', ['enrolled', 'in_progress']),
                    ('id', '!=', enrollment.id)
                ])
                if duplicates:
                    raise ValidationError(_(
                        'Student is already enrolled in this course!'
                    ))
```

### Step 2: Enrollment Views

**File**: `cloud_lms/views/enrollment_view.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>

        <!-- Form View -->
        <record id="view_lms_enrollment_form" model="ir.ui.view">
            <field name="name">lms.enrollment.form</field>
            <field name="model">lms.enrollment</field>
            <field name="arch" type="xml">
                <form string="Enrollment">
                    <header>
                        <button name="action_enroll" string="Enroll" type="object"
                                states="draft" class="oe_highlight"/>
                        <button name="action_start" string="Start Course" type="object"
                                states="enrolled" class="oe_highlight"/>
                        <button name="action_complete" string="Complete" type="object"
                                states="in_progress" class="oe_highlight"/>
                        <button name="action_cancel" string="Cancel" type="object"
                                states="draft,enrolled,in_progress"
                                confirm="Are you sure you want to cancel this enrollment?"/>
                        <field name="state" widget="statusbar"
                               statusbar_visible="draft,enrolled,in_progress,completed"/>
                    </header>
                    <sheet>
                        <div class="oe_title">
                            <h1>
                                <field name="name" readonly="1"/>
                            </h1>
                        </div>
                        <group>
                            <group>
                                <field name="student_id"/>
                                <field name="course_id"/>
                                <field name="enrollment_date"/>
                            </group>
                            <group>
                                <field name="start_date"/>
                                <field name="end_date"/>
                                <field name="completion_date"/>
                            </group>
                        </group>
                        <group string="Progress">
                            <field name="progress_percentage" widget="percentpie"/>
                            <field name="completed_lessons"/>
                            <field name="total_lessons"/>
                        </group>
                    </sheet>
                    <div class="oe_chatter">
                        <field name="message_follower_ids"/>
                        <field name="activity_ids"/>
                        <field name="message_ids"/>
                    </div>
                </form>
            </field>
        </record>

        <!-- Tree View -->
        <record id="view_lms_enrollment_tree" model="ir.ui.view">
            <field name="name">lms.enrollment.tree</field>
            <field name="model">lms.enrollment</field>
            <field name="arch" type="xml">
                <tree string="Enrollments" decoration-success="state=='completed'"
                      decoration-info="state=='in_progress'">
                    <field name="name"/>
                    <field name="student_id"/>
                    <field name="course_id"/>
                    <field name="enrollment_date"/>
                    <field name="progress_percentage" widget="progressbar"/>
                    <field name="state" widget="badge"
                           decoration-success="state=='completed'"
                           decoration-info="state=='in_progress'"
                           decoration-warning="state=='enrolled'"/>
                </tree>
            </field>
        </record>

        <!-- Action -->
        <record id="action_lms_enrollment" model="ir.actions.act_window">
            <field name="name">Enrollments</field>
            <field name="res_model">lms.enrollment</field>
            <field name="view_mode">tree,form,kanban</field>
        </record>

        <!-- Menu -->
        <menuitem id="menu_lms_enrollment"
                  name="Enrollments"
                  parent="menu_lms_root"
                  action="action_lms_enrollment"
                  sequence="30"/>

    </data>
</odoo>
```

### Step 3: Enrollment Sequence

**File**: `cloud_lms/data/enrollment_sequence.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">

        <record id="seq_lms_enrollment" model="ir.sequence">
            <field name="name">LMS Enrollment</field>
            <field name="code">lms.enrollment</field>
            <field name="prefix">ENR</field>
            <field name="padding">5</field>
            <field name="number_next">1</field>
            <field name="number_increment">1</field>
        </record>

    </data>
</odoo>
```

---

## ✅ Validation

- [ ] Create enrollment
- [ ] Test workflow transitions
- [ ] Verify duplicate prevention
- [ ] Check progress calculations

---

**Next**: Phase 7 - Progress Tracking
