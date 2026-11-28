QUESTIONS = {
    "dsa": [
        (
            "Explain how you would find the first occurrence of a target in a sorted array containing duplicates.",
            ["binary", "bound", "log", "duplicate"],
            "What invariant guarantees that an earlier matching index has not been discarded?",
        ),
        (
            "Compare BFS and DFS. When does BFS give shortest-path distances?",
            ["queue", "stack", "unweighted", "visited"],
            "What can go wrong if you mark a vertex visited only after dequeuing it?",
        ),
    ],
    "fundamentals": [
        (
            "Compare passing a value with passing a reference. Explain mutation using a concrete example in your preferred language.",
            ["value", "reference", "mutat", "copy"],
            "How does your language treat a reference to a mutable collection passed as an argument?",
        )
    ],
    "oop": [
        (
            "Explain encapsulation using a bank account. Which operations and invariants would you expose?",
            ["invariant", "private", "valid", "withdraw"],
            "Can a class with private fields still violate encapsulation? Explain why.",
        )
    ],
    "dbms": [
        (
            "Explain how you would transfer money between accounts without committing only half the transfer.",
            ["transaction", "atomic", "rollback", "commit"],
            "What anomalies could concurrent transfers introduce, and how would you address them?",
        )
    ],
    "os": [
        (
            "Describe a race condition between two threads incrementing a shared counter and a way to prevent it.",
            ["read", "write", "lock", "atomic"],
            "What tradeoff appears when you hold the lock for a much larger critical section?",
        )
    ],
    "networks": [
        (
            "A TCP sender writes two messages. Can the receiver assume two reads will reconstruct those messages?",
            ["stream", "fram", "length", "delimiter"],
            "Design a framing scheme and describe how it handles a partial read.",
        )
    ],
    "project": [
        (
            "Describe a project you built, the problem it solved, your contribution, and one significant technical tradeoff.",
            ["problem", "built", "tradeoff", "result"],
            "What evidence would show that your design decision improved the intended behavior?",
        )
    ],
    "hr": [
        (
            "Tell me about yourself and explain how your learning and project experience relate to the role you want.",
            ["learn", "project", "role", "experience"],
            "Which concrete project decision best illustrates the strength you just described?",
        )
    ],
    "behavioral": [
        (
            "Describe a time you disagreed with a teammate. Explain the situation, your actions, and what happened.",
            ["situation", "task", "action", "result"],
            "What would you do differently if the same disagreement happened again?",
        )
    ],
}
