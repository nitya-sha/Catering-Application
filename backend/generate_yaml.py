import yaml
import requests

openapi_schema = yaml.dump(requests.get(
    'http://127.0.0.1:8000/openapi.json').json(), sort_keys=False)

with open('openapi.yaml', 'w') as f:
    f.write(openapi_schema)

print("OpenAPI schema has been generated and saved as openapi.yaml")
