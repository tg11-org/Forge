# Forge Route and API Reference

Forge is a Django web app. Most endpoints are server-rendered page routes, with one local provisioning bridge endpoint that calls Core.

## Local Base URL

- `http://localhost:8000`

## Main Routes

- `GET /admin/`
  - Django admin
- `GET /`
  - Home page
- `GET /about/`
- `GET /contact/`

## Accounts

- `GET /accounts/profile/`
- `GET /accounts/payment-methods/`
- `POST /accounts/payment-methods/add/`
- `POST /accounts/payment-methods/{payment_method_id}/delete/`
- `POST /accounts/payment-methods/{payment_method_id}/set-default/`
- `* /accounts/payments/`
  - Delegated to django-payments URLs

## Hosting

- `GET /hosting/`
  - Hosting list
- `GET /hosting/{hosting_id}/`
  - Hosting detail
- `POST /hosting/provision-test/`
  - Local integration endpoint that forwards a provision request to Core `/instances`

## Other Site Sections

- `GET /services/`
- `GET /services/{service_id}/`
- `GET /pricing/`
- `GET /portfolio/`
- `GET /portfolio/{portfolio_id}/`
- `GET /blog/`
- `GET /blog/{note_id}/`

## Notes

- Forge is not currently a formal REST API service.
- If you want OpenAPI-style docs for Forge later, consider adding Django REST Framework plus drf-spectacular.
