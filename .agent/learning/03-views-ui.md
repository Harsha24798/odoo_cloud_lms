# 03: Views & UI

## View Types

### Tree View (List)

```xml
<tree string="Records">
    <field name="name"/>
    <field name="date"/>
    <field name="state" widget="badge"/>
</tree>
```

### Form View

```xml
<form string="Record">
    <sheet>
        <group>
            <field name="name"/>
            <field name="description"/>
        </group>
    </sheet>
</form>
```

### Kanban View

```xml
<kanban>
    <templates>
        <t t-name="kanban-box">
            <div class="oe_kanban_card">
                <field name="name"/>
            </div>
        </t>
    </templates>
</kanban>
```

### Search View

```xml
<search>
    <field name="name"/>
    <filter name="active" string="Active" domain="[('active', '=', True)]"/>
    <group expand="0" string="Group By">
        <filter name="group_state" string="Status" context="{'group_by': 'state'}"/>
    </group>
</search>
```

## Widgets

- `badge` - Colored badge
- `statusbar` - Workflow statusbar
- `progressbar` - Progress bar
- `percentpie` - Percentage pie chart
- `many2many_tags` - Colorful tags
- `image` - Image preview
- `html` - Rich text editor
- `monetary` - Currency formatting
- `priority` - Star rating

## View Inheritance

```xml
<record id="view_inherit_id" model="ir.ui.view">
    <field name="name">model.form.inherit</field>
    <field name="model">model.name</field>
    <field name="inherit_id" ref="module.original_view_id"/>
    <field name="arch" type="xml">
        <xpath expr="//field[@name='existing_field']" position="after">
            <field name="new_field"/>
        </xpath>
    </field>
</record>
```

---

**See**: Phase 5 for advanced view examples
