---
name: json-schema-infer
description: Infer a JSON Schema (draft 2020-12) from one or more sample JSON documents or API responses, then tighten it by hand. Use when the user wants a schema, validation, types or an OpenAPI component from example JSON.
license: MIT
compatibility: Requires Python 3.9+ (standard library only).
---

# JSON Schema from samples

## Run

```bash
python3 scripts/infer_schema.py sample1.json sample2.json > schema.json
curl -s https://api.example.com/items | python3 scripts/infer_schema.py -   # stdin
python3 scripts/infer_schema.py samples/*.json --title Order --no-required
```

The script merges all samples: a property is `required` only if it appears in every sample object; types seen in different samples become a `type` list (e.g. `["string", "null"]`); arrays merge the schemas of all their items. Strings that look like `date-time`, `date`, `email`, `uri` or `uuid` get a `format`.

## Then improve it by reasoning

The script only knows what the samples show. Review and adjust:

1. **Required fields:** few samples make everything look required. Ask the user or check the API docs.
2. **Enums:** if a string field has a small fixed set of values (status, currency), propose an `enum`.
3. **Numbers:** `integer` vs `number`, and sensible `minimum` values for counts and prices.
4. **additionalProperties:** set to `false` for request bodies you control; leave open for third-party responses.
5. **Nullable:** distinguish "can be null" from "can be missing".

Say clearly which constraints came from data and which you added.
