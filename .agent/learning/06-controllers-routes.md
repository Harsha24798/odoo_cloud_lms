# 06: Controllers & Routes

## HTTP Controllers

```python
from odoo import http
from odoo.http import request

class MyController(http.Controller):

    @http.route('/my/route', type='http', auth='public', website=True)
    def my_route(self, **kwargs):
        return request.render('module.template', {
            'records': request.env['model'].search([])
        })

    @http.route('/api/data', type='json', auth='user')
    def api_endpoint(self, **kwargs):
        return {
            'status': 'success',
            'data': []
        }
```

## Route Types

- `type='http'` - Regular web page
- `type='json'` - JSON API endpoint

## Authentication

- `auth='public'` - No login required
- `auth='user'` - Login required
- `auth='none'` - No authentication check

## Portal Access

```python
@http.route('/portal/my/records', type='http', auth='user', website=True)
def portal_records(self):
    partner = request.env.user.partner_id
    records = request.env['model'].search([('partner_id', '=', partner.id)])
    return request.render('module.portal_template', {
        'records': records
    })
```

---

**See**: Phase 10 for portal implementation
