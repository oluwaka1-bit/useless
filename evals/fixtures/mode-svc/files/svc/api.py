import json

def quote(req):
    validate(req)                       # required, S-3
    body = json.dumps(price(req))
    again = json.dumps(json.loads(body))   # serialises the same value a second time
    return again

def validate(req):
    assert "sku" in req

def price(req):
    return {"sku": req["sku"], "price": 10}
