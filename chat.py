import os
from openai import OpenAI
from embeddings import search_knowledge_base
import datetime

# LM Studio sirf local machine pe chalta hai, deployed server pe access nahi hoga.
# Isliye Groq (free, OpenAI-compatible API) use kar rahe hain. Key .env se aayegi.
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ.get("GROQ_API_KEY")
)

# Ye keywords detect karenge ke customer human agent chahta hai
ESCALATION_KEYWORDS = [
    "human", "agent", "representative", "real person",
    "talk to someone", "speak to someone", "manager",
    "supervisor", "complaint", "not helpful", "useless",
    "frustrated", "angry", "this is wrong"
]

def needs_escalation(question, answer):
    """Check karo ke escalation chahiye ya nahi"""

    # Check 1: Customer ne khud human maanga?
    question_lower = question.lower()
    for keyword in ESCALATION_KEYWORDS:
        if keyword in question_lower:
            return True

    # Check 2: AI ka answer uncertain hai?
    uncertainty_phrases = [
        "i don't have that information",
        "i don't know",
        "i'm not sure",
        "cannot find",
        "no information",
        "not available"
    ]
    answer_lower = answer.lower()
    for phrase in uncertainty_phrases:
        if phrase in answer_lower:
            return True

    return False

def log_escalation(question, answer):
    """Escalation ko file mein log karo"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("escalation_log.txt", "a", encoding="utf-8") as f:
        f.write(f"\n{'='*50}\n")
        f.write(f"Time: {timestamp}\n")
        f.write(f"Customer Question: {question}\n")
        f.write(f"Bot Answer: {answer}\n")
        f.write(f"Status: Escalated to human agent\n")

def get_answer(customer_question):
    # Step 1: Relevant chunks dhoondo
    relevant_chunks = search_knowledge_base(customer_question, top_k=3)
    context = "\n\n".join(relevant_chunks)

    # Step 2: LM Studio ke local model ko context + sawal bhejo
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a friendly customer support assistant. "
                    "For greetings like 'hi', 'hello', 'how are you' — respond warmly and naturally. "
                    "For customer questions, answer using the information provided below. "
                    "If the answer is not in the provided information, politely say you don't have that detail "
                    "and offer to connect them with a human agent. Keep answers short and friendly."
                )
            },
            {
                "role": "user",
                "content": f"Information:\n{context}\n\nCustomer question: {customer_question}"
            }
        ],
        temperature=0.7
    )

    answer = response.choices[0].message.content

    # Step 3: Escalation check karo
    if needs_escalation(customer_question, answer):
        log_escalation(customer_question, answer)
        escalation_message = (
            "\n\n🔁 Connecting you to a human agent who can better assist you. "
            "Please hold on — someone will be with you shortly."
        )
        return answer + escalation_message

    return answer

if __name__ == "__main__":
    while True:
        question = input("\nCustomer: ")
        if question.lower() in ["quit", "exit"]:
            break
        answer = get_answer(question)
        print(f"Bot: {answer}")