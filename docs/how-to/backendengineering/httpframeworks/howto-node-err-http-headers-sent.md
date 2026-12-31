---
title: Fix Node ERR_HTTP_HEADERS_SENT Double Responses
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/try_relia/cannot-set-headers-after-they-are-sent-to-the-client-fix-31nc
date: 2026-12-31
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# Fix Node `ERR_HTTP_HEADERS_SENT` Double Responses

This error means code attempted to change headers or send a body after the response had already started. The stack trace often points to the second response, while the root cause is an earlier branch that did not stop execution.

## Common fixes

### Return immediately after a response

```javascript
app.get('/users/:id', async (req, res) => {
  const user = await db.user.findUnique({ where: { id: req.params.id } });

  if (!user) {
    return res.status(404).json({ error: 'Not found' });
  }
  return res.json(user);
});
```

Without the `return`, execution continues and `res.json(user)` attempts a second response when `user` is null.

### Do not respond twice in a catch block

Move side effects that can throw out of the `try`, or send the success response only after those side effects succeed:

```javascript
app.post('/orders', async (req, res) => {
  try {
    const order = await createOrder(req.body);
    await sendConfirmationEmail(order);
    return res.status(201).json(order);
  } catch (err) {
    return res.status(500).json({ error: 'Order failed' });
  }
});
```

If confirmation email must not block or fail the order, run it as a background job with its own error handling.

### Stop middleware from continuing after a response

```javascript
function requireAuth(req, res, next) {
  if (!req.headers.authorization) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  next();
}
```

The same rule applies to callbacks: return after an error response so the success path cannot also run.

### Make the error handler safe

```javascript
app.use((err, req, res, next) => {
  console.error({ err, path: req.path });

  if (res.headersSent) {
    return next(err);
  }

  res.status(err.status || 500).json({ error: 'Internal Server Error' });
});
```

Keep this four-argument handler last, after the routes. When headers are already sent, delegate to Node's default error handling rather than trying to send another response.

## Verification

Alert on `ERR_HTTP_HEADERS_SENT`, group by route, and confirm that the count falls to zero after deployment. Also check for paths that resolve without sending any response. Node.js documentation recommends identifying errors by `error.code` because `error.message` can change between versions; the source article also recommends logging the route and request ID so the failing path can be reproduced.

## References

- [DEV.to article — ERR_HTTP_HEADERS_SENT fixes](https://dev.to/try_relia/cannot-set-headers-after-they-are-sent-to-the-client-fix-31nc)
- [Original Relia article](https://tryrelia.com/blog/cannot-set-headers-after-they-are-sent-to-the-client)
- [Node.js error-code documentation](https://nodejs.org/api/errors.html#err_http_headers_sent)
