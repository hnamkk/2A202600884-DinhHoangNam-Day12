"""
Mock LLM — shared across all examples.
No real API key needed. Returns simulated responses to focus on deployment concepts.
"""
import time
import random


MOCK_RESPONSES = {
    "default": [
        "This is a response from the AI agent (mock). In production, this would come from OpenAI/Anthropic.",
        "Agent is running well! (mock response) Ask me more questions.",
        "I am an AI agent deployed to the cloud. Your question has been received.",
    ],
    "docker": ["A container packages your app so it runs anywhere. Build once, run anywhere!"],
    "deploy": ["Deployment is the process of moving code from your machine to a server so others can use it."],
    "health": ["Agent is operating normally. All systems operational."],
    "jwt": ["JWT (JSON Web Token) is a stateless authentication mechanism. Token contains: user_id, role, expiry."],
    "rate": ["Rate limiting controls how many requests a user can make per minute to prevent abuse."],
    "microservice": ["Microservices break a large application into small independent services that communicate via APIs."],
    "stateless": ["Stateless design means the server does not store session state in memory. State is stored in Redis or a database."],
    "scale": ["Scaling means running multiple instances of your app behind a load balancer to handle more traffic."],
}


def ask(question: str, delay: float = 0.1) -> str:
    """
    Mock LLM call with simulated latency.
    """
    time.sleep(delay + random.uniform(0, 0.05))  # simulate API latency

    question_lower = question.lower()
    for keyword, responses in MOCK_RESPONSES.items():
        if keyword in question_lower:
            return random.choice(responses)

    return random.choice(MOCK_RESPONSES["default"])


def ask_stream(question: str):
    """
    Mock streaming response — yield each token.
    ```
    """
    response = ask(question)
    words = response.split()
    for word in words:
        time.sleep(0.05)
        yield word + " "
