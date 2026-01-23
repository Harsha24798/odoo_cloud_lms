# Phase 5: Advanced Views - Kanban, Calendar & Analytics

**Duration**: 5 days  
**Complexity**: ⭐⭐⭐ Advanced  
**Prerequisites**: Phase 1-4 completed

---

## 🎯 Learning Objectives

By the end of this phase, you will:

- ✅ Create beautiful kanban views with QWeb templates
- ✅ Implement calendar view for scheduled lessons
- ✅ Build pivot/graph views for analytics
- ✅ Add smart buttons and stat buttons
- ✅ Create custom dashboard widgets
- ✅ Understand view inheritance

---

## 🛠️ Step-by-Step Implementation

### Step 1: Kanban View for Courses

**File**: `cloud_lms/views/course_kanban_view.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>

        <!-- Kanban View -->
        <record id="view_lms_course_kanban" model="ir.ui.view">
            <field name="name">lms.course.kanban</field>
            <field name="model">lms.course</field>
            <field name="arch" type="xml">
                <kanban default_group_by="category_id" class="o_kanban_mobile">

                    <!-- Card Template -->
                    <field name="id"/>
                    <field name="name"/>
                    <field name="cover_image"/>
                    <field name="instructor_id"/>
                    <field name="level"/>
                    <field name="rating"/>
                    <field name="enrollment_count"/>
                    <field name="is_published"/>
                    <field name="price"/>

                    <templates>
                        <t t-name="kanban-box">
                            <div class="oe_kanban_global_click o_kanban_record_has_image_fill">

                                <!-- Cover Image -->
                                <div class="o_kanban_image_fill_left d-none d-md-block"
                                     t-attf-style="background-image:url('#{kanban_image('lms.course', 'cover_image', record.id.raw_value)}')">
                                    <!-- Status Badge -->
                                    <div class="ribbon ribbon-top-right"
                                         t-if="record.is_published.raw_value">
                                        <span class="bg-success">Published</span>
                                    </div>
                                    <div class="ribbon ribbon-top-right" t-else="">
                                        <span class="bg-warning">Draft</span>
                                    </div>
                                </div>

                                <div class="oe_kanban_details">

                                    <!-- Course Title -->
                                    <div class="o_kanban_record_top">
                                        <div class="o_kanban_record_headings">
                                            <strong class="o_kanban_record_title">
                                                <field name="name"/>
                                            </strong>
                                            <div class="text-muted">
                                                <field name="code"/>
                                            </div>
                                        </div>

                                        <!-- Price -->
                                        <span class="badge badge-pill badge-info"
                                              t-if="record.price.raw_value > 0">
                                            <i class="fa fa-dollar"/>
                                            <field name="price"/>
                                        </span>
                                        <span class="badge badge-pill badge-success" t-else="">
                                            Free
                                        </span>
                                    </div>

                                    <!-- Instructor -->
                                    <div class="o_kanban_record_body">
                                        <field name="tag_ids" widget="many2many_tags"
                                               options="{'color_field': 'color'}"/>
                                        <div class="mt-2">
                                            <i class="fa fa-user-circle"/>
                                            <field name="instructor_id"/>
                                        </div>
                                    </div>

                                    <!-- Footer Stats -->
                                    <div class="o_kanban_record_bottom">
                                        <div class="oe_kanban_bottom_left">
                                            <span class="badge badge-light">
                                                <i class="fa fa-graduation-cap"/>
                                                <field name="enrollment_count"/> Students
                                            </span>
                                            <span class="badge badge-light ml-2"
                                                  t-if="record.level.raw_value">
                                                <field name="level"/>
                                            </span>
                                        </div>
                                        <div class="oe_kanban_bottom_right">
                                            <field name="rating" widget="priority"/>
                                        </div>
                                    </div>

                                </div>
                            </div>
                        </t>
                    </templates>
                </kanban>
            </field>
        </record>

        <!-- Update action to include kanban -->
        <record id="action_lms_course" model="ir.actions.act_window">
            <field name="name">Courses</field>
            <field name="res_model">lms.course</field>
            <field name="view_mode">kanban,tree,form,calendar,pivot,graph</field>
        </record>

    </data>
</odoo>
```

### Step 2: Calendar View

**File**: `cloud_lms/views/lesson_calendar_view.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>

        <record id="view_lms_lesson_calendar" model="ir.ui.view">
            <field name="name">lms.lesson.calendar</field>
            <field name="model">lms.lesson</field>
            <field name="arch" type="xml">
                <calendar string="Lesson Schedule"
                          date_start="scheduled_date"
                          color="course_id"
                          event_open_popup="true"
                          quick_add="false"
                          mode="month">

                    <field name="name"/>
                    <field name="course_id"/>
                    <field name="chapter_id"/>
                    <field name="lesson_type"/>
                    <field name="duration_minutes"/>

                </calendar>
            </field>
        </record>

    </data>
</odoo>
```

### Step 3: Pivot & Graph Views

**File**: `cloud_lms/views/course_analytics_view.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>

        <!-- Pivot View -->
        <record id="view_lms_course_pivot" model="ir.ui.view">
            <field name="name">lms.course.pivot</field>
            <field name="model">lms.course</field>
            <field name="arch" type="xml">
                <pivot string="Course Analytics">
                    <field name="category_id" type="row"/>
                    <field name="level" type="col"/>
                    <field name="enrollment_count" type="measure"/>
                    <field name="total_duration" type="measure"/>
                    <field name="price" type="measure"/>
                </pivot>
            </field>
        </record>

        <!-- Graph View - Bar -->
        <record id="view_lms_course_graph_bar" model="ir.ui.view">
            <field name="name">lms.course.graph.bar</field>
            <field name="model">lms.course</field>
            <field name="arch" type="xml">
                <graph string="Enrollment Statistics" type="bar">
                    <field name="category_id"/>
                    <field name="enrollment_count" type="measure"/>
                </graph>
            </field>
        </record>

        <!-- Graph View - Line -->
        <record id="view_lms_course_graph_line" model="ir.ui.view">
            <field name="name">lms.course.graph.line</field>
            <field name="model">lms.course</field>
            <field name="arch" type="xml">
                <graph string="Course Trends" type="line">
                    <field name="create_date" interval="month"/>
                    <field name="enrollment_count" type="measure"/>
                </graph>
            </field>
        </record>

        <!-- Analytics Action -->
        <record id="action_lms_course_analytics" model="ir.actions.act_window">
            <field name="name">Course Analytics</field>
            <field name="res_model">lms.course</field>
            <field name="view_mode">pivot,graph</field>
            <field name="context">{}</field>
        </record>

        <menuitem id="menu_lms_analytics"
                  name="Analytics"
                  parent="menu_lms_root"
                  sequence="60"/>

        <menuitem id="menu_lms_course_analytics"
                  name="Course Analytics"
                  parent="menu_lms_analytics"
                  action="action_lms_course_analytics"
                  sequence="10"/>

    </data>
</odoo>
```

### Step 4: Enhanced Form View with Smart Buttons

**File**: Update `cloud_lms/models/course.py`

```python
    # Add button action methods

    def action_view_enrollments(self):
        """View course enrollments."""
        self.ensure_one()
        return {
            'name': 'Enrollments',
            'type': 'ir.actions.act_window',
            'res_model': 'lms.enrollment',
            'view_mode': 'tree,form',
            'domain': [('course_id', '=', self.id)],
            'context': {'default_course_id': self.id}
        }

    def action_view_chapters(self):
        """View course chapters."""
        self.ensure_one()
        return {
            'name': 'Chapters',
            'type': 'ir.actions.act_window',
            'res_model': 'lms.chapter',
            'view_mode': 'tree,form',
            'domain': [('course_id', '=', self.id)],
            'context': {'default_course_id': self.id}
        }
```

**File**: Update `cloud_lms/views/course_view.xml`

Add inside `<form>` tag after `<header>`:

```xml
                <!-- Smart Buttons -->
                <div class="oe_button_box" name="button_box">

                    <button name="action_view_enrollments"
                            type="object"
                            class="oe_stat_button"
                            icon="fa-users"
                            groups="cloud_lms.group_lms_instructor">
                        <field name="enrollment_count" widget="statinfo"
                               string="Students"/>
                    </button>

                    <button name="action_view_chapters"
                            type="object"
                            class="oe_stat_button"
                            icon="fa-book">
                        <field name="chapter_count" widget="statinfo"
                               string="Chapters"/>
                    </button>

                    <button name="%(action_lms_lesson)d"
                            type="action"
                            class="oe_stat_button"
                            icon="fa-list-ul"
                            context="{'search_default_course_id': active_id}">
                        <field name="lesson_count" widget="statinfo"
                               string="Lessons"/>
                    </button>

                </div>
```

### Step 5: Update Manifest

```python
    'data': [
        # ... existing files ...
        'views/course_kanban_view.xml',
        'views/lesson_calendar_view.xml',
        'views/course_analytics_view.xml',
    ],
```

---

## ✅ Validation Checklist

- [ ] Kanban view displays with cover images
- [ ] Cards show correct information
- [ ] Calendar view shows scheduled lessons
- [ ] Pivot view works and can be customized
- [ ] Graph views render correctly
- [ ] Smart buttons open related records
- [ ] Stat buttons show correct counts

---

## 📖 What You Learned

- ✅ QWeb templating for kanban cards
- ✅ Calendar view configuration
- ✅ Analytics with pivot/graph views
- ✅ Smart buttons and stat buttons
- ✅ View inheritance techniques
- ✅ Widget usage in views

---

**Next**: Phase 6 - Enrollment System → `phase-06-enrollment.md`
