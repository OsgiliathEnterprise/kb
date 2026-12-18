---
title: 'The Result Pattern in .NET: Expected Errors as Values from Domain to RFC 7807
  HTTP'
diataxis: How-to Guide
domain: programming
topic: dotnet-csharp
source: DEV.to Tech News
source_url: https://dev.to/vulthil/stop-throwing-exceptions-for-errors-you-expect-the-result-pattern-in-net-from-domain-to-http-la4
date: 2026-12-18
keywords:
- knowledge-base
- dotnet-csharp
- programming
- how-to
---
# The Result Pattern in .NET: Expected Errors as Values from Domain to RFC 7807 HTTP

## Why Exceptions Are the Wrong Tool for Expected Errors

"Order not found" is not exceptional — clients send wrong IDs every day. Using `throw new NotFoundException(...)` for expected failures has four concrete costs:

1. **The signature lies.** `Task ChangeDescriptionAsync(...)` says nothing about the three ways it can fail; the caller learns at run time.
2. **The mapping lives far away.** Exception-type → status-code lives in middleware (often another project); add a new exception type, forget the middleware, and clients get a 500.
3. **OpenAPI does not know.** The generated document shows only the success response — client developers discover the 404/409 from their logs.
4. **A throw is not free.** Exceptions capture a stack trace and unwind; fair for a real fault, waste for input clients get wrong all day.

Half-measures fail too: `null` doesn't say *what* failed (404 vs 400?), `bool` + `out` doesn't compose and is illegal in async methods, and `/// <exception cref>` XML docs are unchecked comments that go stale. The fix: **make the failure part of the return type**.

## The Pattern in One Minute

A failing method returns `Result` / `Result<T>`. A failed result holds an `Error` with three parts: a machine-matchable `Code` (`Order.NotFound`), a human `Description`, and an `ErrorType` that drives HTTP mapping in **one place**:

| ErrorType | HTTP | Use when |
|---|---|---|
| `Validation` | 400 | Invalid input; carries one inner error per field |
| `Problem` | 400 | Valid input, business rule refuses |
| `NotFound` | 404 | Resource does not exist |
| `Conflict` | 409 | Conflicts with current state |
| `Unauthorized` / `Forbidden` | 401 / 403 | AuthN / AuthZ |
| `Failure` | 500 | Anything else |

The domain stays HTTP-agnostic but knows *kind* of failure; reading `.Value` from a failure throws, forcing the caller to check first.

## Layer-by-Layer Walkthrough (Vulthil.SharedKernel)

Reference implementation: [Vulthil.SharedKernel](https://github.com/Vulthil/Vulthil.SharedKernel) (MIT), heavily inspired by Milan Jovanović's [Functional Error Handling in .NET With the Result Pattern](https://milanjovanovic.tech/blog/functional-error-handling-in-dotnet-with-the-result-pattern).

**1. Errors are named values** — searchable constants per aggregate:

```csharp
public static class OrderErrors {
    public static readonly Error DescriptionRequired =
        Error.Validation("Order.DescriptionRequired", "An order needs a description.");
    public static readonly Error DescriptionUnchanged =
        Error.Conflict("Order.DescriptionUnchanged", "The order already has that description.");
    public static Error NotFound(Guid id) =>
        Error.NotFound("Order.NotFound", $"Order {id} was not found.");
}
```

**2. The aggregate returns a Result** — a two-track railway: each step runs only on success, `Ensure` switches tracks on a failed check, `Bind` chains fallible steps, first error wins. No `if`, no `throw`, and the signature says it can fail:

```csharp
public Result ChangeDescription(string description) =>
    ValidateDescription(description)
        .Ensure(d => d != Description, OrderErrors.DescriptionUnchanged)
        .Bind(d => { Description = d; Raise(new OrderDescriptionChangedDomainEvent(Id, d)); return Result.Success(); });
```

**3. The handler chains async steps** — `ToResultAsync` turns `null` into `NotFound`, `TapAsync` saves only on success, `ITransactionalCommand` rolls back the transaction on a failed `Result` (no exception needed):

```csharp
return await dbContext.Orders.FirstOrDefaultAsync(o => o.Id == id, ct)
    .ToResultAsync(OrderErrors.NotFound(command.OrderId))
    .BindAsync(order => order.ChangeDescription(command.Description))
    .TapAsync(() => dbContext.SaveChangesAsync(ct));
```

**4. Validation returns a result too** — FluentValidation with `.WithError(OrderErrors.DescriptionRequired)` reuses the domain error code, so validator and aggregate agree. The pipeline behavior returns a failed `Result` holding a `ValidationError` (one inner error per field) and the handler never runs — a bad request never opens a transaction.

**5. One line to HTTP** — `ToIResult` maps success to `204` (or `200` + value for `Result<T>`) and every failure to an RFC 7807 problem+json response with the status from the table; `ProducesErrors(...)` documents the failure surface in OpenAPI:

```csharp
app.MapPut("api/orders/{id:guid}", async (Guid id, Request r, ISender s, CancellationToken ct) =>
    (await s.SendAsync(new ChangeOrderDescriptionCommand(id, r.Description), ct)).ToIResult())
    .ProducesErrors(ErrorType.Validation, ErrorType.NotFound, ErrorType.Conflict);
```

Combinators round it out: `OrElse` turns one specific error (e.g. a downstream timeout) into a fallback success; `Zip` joins two results (`order.Zip(fulfillments, OrderDto.FromModel)`) so a missing order yields a single 404 — no `try`/`catch` anywhere in the path.

## Sharp Edges to Know Before Production

| Topic | Behavior | Mitigation |
|---|---|---|
| Null values | Implicit `T → Result<T>` conversion throws on `null` | Call `ToResult(error)` for nullable values |
| Equality | No value equality on `Result`/`Result<T>` | Compare `IsSuccess`, `Error`, `Value` |
| Many failures | 2+ combined failures collapse into one `ValidationError` → 400, even if each alone would be 404/409 | Expect it in `Combine`/`Zip` paths |
| Validation scope | Pipeline runs for commands only, not queries | Check query input in handler/domain |
| Declared errors | `ProducesErrors` is a declaration; compiler does not check it | Update when handlers gain error types |

## Install

```bash
dotnet add package Vulthil.Results                 # zero deps — domain-safe
dotnet add package Vulthil.SharedKernel.Application # command pipeline + validation
dotnet add package Vulthil.SharedKernel.Api         # HTTP mapping + OpenAPI
```

Requires `Vulthil.Results` ≥ 2.0 and SharedKernel ≥ 2.1.6; targets .NET 10/11. Runnable samples: the Orders service in the repo's `samples/` (started via a .NET Aspire AppHost).

## References

- Original article: [Stop throwing exceptions for errors you expect (DEV.to)](https://dev.to/vulthil/stop-throwing-exceptions-for-errors-you-expect-the-result-pattern-in-net-from-domain-to-http-la4)
- Repository: [Vulthil.SharedKernel on GitHub](https://github.com/Vulthil/Vulthil.SharedKernel) — [Result pattern docs](https://github.com/Vulthil/Vulthil.SharedKernel/blob/main/docs/articles/result-pattern.md), [CQRS pipeline](https://github.com/Vulthil/Vulthil.SharedKernel/blob/main/docs/articles/cqrs-pipeline.md)
- Milan Jovanović: [Functional Error Handling in .NET With the Result Pattern](https://milanjovanovic.tech/blog/functional-error-handling-in-dotnet-with-the-result-pattern)
- RFC 7807 (the problem+json format `ToIResult` emits): [RFC 7807 — Problem Details for HTTP APIs](https://datatracker.ietf.org/doc/html/rfc7807); ASP.NET Core's built-in equivalent: [ProblemDetails / ValidationProblemDetails](https://learn.microsoft.com/en-us/aspnet/core/web-api/handle-errors)
- Related in this topic: [tutorial-linq-groupby-vs-sql-group-by](../../../tutorials/programming/dotnetcsharp/tutorial-linq-groupby-vs-sql-group-by.md)
