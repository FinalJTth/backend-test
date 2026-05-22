## Question
![](/assets/q_acid.png)
## Response Section

The ACID is properties we can apply to databases to ensure the reliability and data integration.
There are 4 properties that make up into the word "ACID"

- Atomicity
  Any kind of transaction done on the database should be "all or nothing".
  If we do something to the database and if something failed, the transaction should all be rolled back.

- Consistency
  A transaction should only ever transform a data inside the database from a consistent state to another consistent state.
  e.g., If I were to transfer $10 to another person, my account should have a data saying it was deducted $10. Another person's account should have $10 added up.

- Isolation
  All transactions that happen at the same time or roughly near each other must be independent from each other.

- Durability
  After the transaction is completed successfully, the changes made to the database should be permanent.