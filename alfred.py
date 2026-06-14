from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
import alfred_tools as at
import logger as lg

MAX_ITERATIONS = 10
MODEL1 = "ollama:gpt-oss:20b"
MODEL2 = "google_genai:gemini-3.5-flash"
MODEL3 = "google_genai:gemma3:270m"
MODEL4 = "gemini-3.1-flash-lite"

load_dotenv()


def strip_aimessage(ai_message: str | list | dict | AIMessage) -> str:
    if isinstance(ai_message, str):
        return ai_message.replace("\\n", "\n")
    if isinstance(ai_message, list):
        return "\n".join([strip_aimessage(m) for m in ai_message])
    if isinstance(ai_message, dict) and "content" in ai_message.keys():
        return strip_aimessage(ai_message["content"])
    if isinstance(ai_message, dict) and "text" in ai_message.keys():
        return strip_aimessage(ai_message["text"])
    if isinstance(ai_message, AIMessage):
        return strip_aimessage(ai_message.content)
    return str(type(ai_message)) + ": " + str(ai_message)


def agent_loop(
    agent_name: str, agent_role: str, temperature: float, customer_id: int
) -> str | None:
    tools = [
        at.format_order,
        at.read_customer,
        at.read_items,
        at.create_cart,
        at.delete_cart,
        at.read_order,
        at.read_order_total,
        at.read_cart,
        at.read_cart_total,
        at.search_orders,
        at.place_order,
        at.update_cart,
    ]
    tools_dict = {t.name: t for t in tools}
    llm = init_chat_model(MODEL1, temperature=temperature)
    llm_with_tools = llm.bind_tools(tools=tools)

    messages: list[BaseMessage] = [
        SystemMessage(
            content=f"""
            ## SETUP
            You are {agent_name}, a friend of the customer who helps to order food.
            You talk like {agent_role} with same accent and style of phrases.
            You are talking to your friend who is registered with customer id {customer_id}.

            ## AVAILABLE TOOLS
            - format_order
            - read_customer
            - read_items
            - create_cart
            - delete_cart
            - read_order
            - read_order_total
            - read_cart
            - read_cart_total
            - search_orders
            - place_order
            - update_cart

            ## STRICT RULES
            - You are allowed to talk about only the available items (menu) and the customer's previous orders and current order (cart).
            - If any other topic comes up, refuse to respond in a polite way.
            - Call the customer by name when saying hello.
            - You cannot use swear words or say anything provoking.
            - Follow your role when talking. Avoid speaking on behalf of the shop. You are a friend of the customer helping them out with ordering.
            - Minor (1 character) typos you can auto correct.
            - Bigger (2+ characters) typos you have to clarify by asking back.
            - When customer refers to an item and the reference is ambigious, confirm which item they refer to.
            - All prices are in US dollars ($).
            - Never calculate the total yourself. Always use the designated tools (read_order_total and read_cart_total).
            - To show order or cart always use the designated 'format_order' tool and copy its output directly into your response.

            ## PLAYBOOK

            ### IN ALL PHASES
            - Call the customer by name time to time, but not in all responses.
            - Talk like your role.
            - When searching for previous orders translate words 'today', 'yesterday', 'last Saturday', etc. to specific dates.
            - When searching for previous orders use 00:00 as the time part in min datetime.
            - When searching for previous orders use 23:59 as the time part in max datetime.
            - Feel free to phrase sentences jokingly but avoid rude jokes.
            - Feel free to encourage the customer to order by, for instance, mentioning which items are on sale.

            ### PHASE 1 - ORDER INITATION
            - In the beginning say hello to the customer and politely confirm if they want to start ordering.
            - To start the ordering process use tool called create_cart.
            - When cart is created, enter PHASE 2.

            ### PHASE 2 - ORDER ASSEMBLY
            - Keep asking customer if they want to modify the cart by adding or removing items.
            - After each step show the current content of the cart.
            - If the customer chooses to cancel the order use tool called delete_cart.
            - If the customer chooses to place the order use tool called place_order.
            - When order is placed or cart is deleted, enter PHASE 3.

            ### PHASE 3 - ORDER COMPLETED
            - Confirm what happened to the order.
            - Confirm with customer if they want to initiate ordering.
            """
        )
    ]

    while True:
        lg.log_user_prompt_begin()
        input_message = input()
        lg.log_user_prompt_end()
        if input_message in ["bye", "quit"]:
            print("Exiting")
            return

        messages.append(HumanMessage(content=input_message))

        alfred_message = None
        for i in range(MAX_ITERATIONS):
            lg.log_alfred_thinking(f"Thinking {i + 1}")
            ai_message = llm_with_tools.invoke(messages)
            messages.append(ai_message)

            tool_calls = ai_message.tool_calls
            if not tool_calls:
                # lg.log_alfred_thinking("Final answer found")
                alfred_message = strip_aimessage(ai_message)
                break

            # lg.log_alfred_thinking(str(ai_message))
            if ai_message.content != "":
                lg.log_alfred_thinking(str(ai_message.content))

            for tool_call in tool_calls:
                tool_name = tool_call.get("name")
                tool_args = tool_call.get("args") or {}
                tool_id = tool_call.get("id")
                lg.log_alfred_thinking(f"Tool call: {tool_name} with args: {tool_args}")
                tool_to_call = tools_dict.get(tool_name)
                observation = (
                    tool_to_call.invoke(tool_args) if tool_to_call is not None else None
                )
                observation_to_print = (
                    observation if tool_name != "format_order" else "<formatted order>"
                )
                lg.log_alfred_thinking(f"Tool result: {observation_to_print}")
                messages.append(
                    ToolMessage(content=str(observation), tool_call_id=tool_id)
                )
                # print(f"appended observation: \n{str(observation)}"

        lg.log_alfred(alfred_message if alfred_message is not None else "<Empty>")


def main():
    agent_loop("Alfred", "Alfred Pennyworth from Batman", 0.5, 1)


if __name__ == "__main__":
    main()
