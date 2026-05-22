## Question
![](/assets/q_idempotency.png)
## Response Section

Idempotency is a property of something where an action being done on it, if doing that action multiple times, it should produce the exact same result.

In the context of an API, in HTTP RESTful setup, an API endpoint can be considered idempotent if calling it once and calling it millions of times have the same effect on the server's data.
Here is the break down of the HTTP methods

- GET
  - Idempotency: Yes
  - GET methods are usually used for data retrieval, and should only be used for such. Nothing changes on the server, so it's always going to be idempotent.

- PUT
  - Idempotency: Yes
  - PUT methods replace a data entirely, so doing it again would just replacing it again with literally the same data.

- DELETE
  - Idempotency: Yes
  - Deleting something that's already deleted is still "deleted"

- POST
  - Idempotency: No
  - POST methods usually have "side effects", and these side effects often changes the state of the server's data. The most common uses of POST is for data creations. The new data we create will keep adding up with multiple calls.

- PATCH
  - Idempotency: Sort of, but not gauranteed.
  - Depends on the implementation. If you just set an absolute value to a data, it sort of is an idempotent action similar to PUT, but if we were to perform incremental or relative change, e.g., increment some sort of amount value, we will lose idempotency.

Imagine a real world API service about payment system, if the user were to click "Pay" twice because they thought the first click didn't go through, without idempotency, two charges would appears in their card. With idempotency, the server should be able to tell that's the same request and process it only once.