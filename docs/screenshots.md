# API screenshots

Capture the following pages after starting the project and populating it with sample railway data.

| Suggested file | Page | What to show |
| --- | --- | --- |
| `journeys.png` | `/api/station/journeys/` | Journey list and available ticket counts |
| `journey-detail.png` | `/api/station/journeys/{id}/` | Route, train, crew and taken places |
| `swagger.png` | `/api/docs/` | Swagger UI with the Journeys section expanded |
| `orders.png` | `/api/station/orders/` | A sample order with ticket details |

Use Swagger UI with a test account to explore authenticated endpoints. The DRF Browsable API requires authentication for railway resources. Use fictional sample data and avoid including passwords or tokens in the captured images.

Save the captures in `docs/images/`. Replace the screenshot section in the root README with links to the images, for example

```markdown
## API screenshots

### Journey list

![Journey list](docs/images/journeys.png)

### Journey details

![Journey details](docs/images/journey-detail.png)

### Swagger UI

![Swagger UI](docs/images/swagger.png)
```
