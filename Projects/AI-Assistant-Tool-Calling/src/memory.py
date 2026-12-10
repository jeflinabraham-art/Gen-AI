from langchain_core.messages import AIMessage, HumanMessage

def create_memory():
    return []

def add_user_message(memory, text):
    memory.append(HumanMessage(content=text))

def add_ai_message(memory, text):
    memory.append(AIMessage(content=text))

def get_messages(memory):
    return memory