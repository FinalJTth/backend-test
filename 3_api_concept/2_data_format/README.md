## Question
![](/assets/q_data_format.png)
## Response Section

JSON and Protobuf already are fundamentally different from each other in term of the design purpose for both of them.

JSON
In simple term, JSON is basically just plain human-readable data structured into key and value pairs.

- Encoding: Plain text, data represent as key-value pair.
- Schema: Optional
- Size: Large, because the entire JSON is transferred as string.
- Parsing speed: Slower due to string parsing.
- Ease of use: Self-describing, Human-readable, Universally supported across almost all programming languages and frameworks

Protobuf
In simple term, Protobuf is similar to a compress file with an "instruction" on how to decompress it.

- Encoding: Binary
- Schema: Required .proto file (was referred above as "instruction")
- Size: Quite significantly smaller than JSON 
- Parsing speed: Much faster than JSON since binary deserialization doesn't require string parsing, or type checking.
- Ease of use: Not human-readable right away. The server and client must have a shared .proto file.