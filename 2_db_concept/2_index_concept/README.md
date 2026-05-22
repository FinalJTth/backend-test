## Question
![](/assets/q_indexing.png)
## Response Section

Indexing in database is a technique we can do to speedup read operation on the databases.
There are many types of index, but the core simple concept of it is basically a shortcut that points to where the data actually is.

Think of the database like a very huge book. If you want to find a word "Hello", you can go through thousand of pages, which is very tedious.
The concept of indexing is, be have pages at the end of the book that lists important words like "Hello' and tell exactly which pages they actually appear in the book, so you can just jump to them.

In a real database, it's usually a separate data that stores a copy of one or more columns along with a "pointers" to the actual row in the table.
The tradeoff is, indexing speedup read operation for sure, but it also make our database slower to write to since every new data we add, we must also edit our index data.