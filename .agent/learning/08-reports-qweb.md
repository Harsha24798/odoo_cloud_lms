# 08: Reports & QWeb

## QWeb Report Definition

```xml
<record id="action_report_certificate" model="ir.actions.report">
    <field name="name">Certificate</field>
    <field name="model">lms.certificate</field>
    <field name="report_type">qweb-pdf</field>
    <field name="report_name">cloud_lms.report_certificate_template</field>
    <field name="report_file">cloud_lms.report_certificate_template</field>
    <field name="binding_model_id" ref="model_lms_certificate"/>
    <field name="binding_type">report</field>
</record>
```

## QWeb Template

```xml
<template id="report_certificate_template">
    <t t-call="web.html_container">
        <t t-foreach="docs" t-as="o">
            <t t-call="web.external_layout">
                <div class="page">
                    <h1>Certificate of Completion</h1>
                    <p>This certifies that <strong t-field="o.student_id.name"/></p>
                    <p>has successfully completed</p>
                    <p><strong t-field="o.course_id.name"/></p>
                </div>
            </t>
        </t>
    </t>
</template>
```

## Print Report

```python
def action_print_certificate(self):
    return self.env.ref('cloud_lms.action_report_certificate').report_action(self)
```

---

**See**: Phase 9 for certificate implementation
