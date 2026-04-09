import ollama

def query_ollama(user_input, stance, model="gemma3:4b"):
    # Debate style system prompt
    system_prompt = (
        "You are a debate AI. Your role is to debate either in favor or against the user's argument. "
        "Debate style: Strictly 3–4 sentences. "
        "Always define key terms briefly. "
        "Give 1 clear logical reason with evidence. "
        "Finish with a short conclusion. "
        "Do not write essays, keep it sharp like in a debate competition."
    )
 
    # Modify based on stance
    if stance == "support":
        system_prompt = "Argue IN FAVOR of the user's argument. " + system_prompt
    else:
        system_prompt = "Argue AGAINST the user's argument. " + system_prompt

    # Send to Ollama
    response = ollama.chat(model=model, messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ])
    
    return response['message']['content']

# Test run
if __name__ == "__main__":
    stance_choice = input("Choose stance (support/oppose): ").strip().lower()
    user_input = input("Enter your argument: ")
    reply = query_ollama(user_input, stance_choice)
    print("🤖 Debate AI:", reply)