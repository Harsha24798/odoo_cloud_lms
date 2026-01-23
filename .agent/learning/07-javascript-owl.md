# 07: JavaScript & OWL

## Basic Widget

```javascript
/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";

class MyWidget extends Component {
  static template = "module.MyWidgetTemplate";

  setup() {
    // Component initialization
  }

  onClick() {
    // Handle click
  }
}

registry.category("actions").add("my_widget", MyWidget);
```

## QWeb Template

```xml
<templates>
    <t t-name="module.MyWidgetTemplate">
        <div class="my-widget">
            <button t-on-click="onClick">Click Me</button>
        </div>
    </t>
</templates>
```

## RPC Calls

```javascript
import { rpc } from "@web/core/network/rpc";

async loadData() {
    const result = await rpc("/my/route", {
        method: "POST",
        params: {}
    });
    return result;
}
```

---

**Note**: Advanced topic - Focus on backend first
